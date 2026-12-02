"""Generate copy for all 10 campaign blueprints and enforce diversity with Python.

Pipeline
--------
1. Rule-based : the 10 blueprints (src/campaign_blueprints.py) are validated.
2. LLM        : the local Ollama model writes the copy for each blueprint
                (src/campaign_writer.py handles one campaign and its validation).
3. Rule-based : Python measures how similar the texts are to each other. Any campaign that is
                too similar to an earlier one is regenerated (up to --max-rounds times).
4. Output     : outputs/campaign_plan.json and outputs/campaign_plan.txt

Run from the project root:
    python src\\campaign_batch.py
    python src\\campaign_batch.py --model qwen2.5vl:3b
"""
from __future__ import annotations

import argparse
import itertools
import json
import re
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

from campaign_blueprints import BLUEPRINTS, PROJECT_ROOT, load_segment_stats, validate_blueprints
from campaign_writer import DEFAULT_MODEL, write_copy

OUTPUT_DIR = PROJECT_ROOT / "outputs"
JSON_PATH = OUTPUT_DIR / "campaign_plan.json"
TXT_PATH = OUTPUT_DIR / "campaign_plan.txt"

DEFAULT_THRESHOLD = 0.35   # Jaccard similarity at or above this means "too similar"
DEFAULT_MAX_ROUNDS = 2

STOPWORDS = {
    "the", "and", "for", "you", "your", "our", "with", "that", "this", "are", "was", "will",
    "from", "have", "has", "can", "all", "but", "not", "who", "its", "out", "get", "now",
    "more", "just", "also", "when", "what", "they", "them", "their", "than", "then", "into",
    "yet", "one", "any", "each", "make", "made", "way", "every", "first", "before", "most",
}


def content_words(copy: dict) -> set[str]:
    """Meaningful words of the headline and body (lowercase, no stopwords)."""
    text = f"{copy['headline']} {copy['body']}".lower()
    return {w for w in re.findall(r"[a-z']+", text) if w not in STOPWORDS and len(w) > 2}


def jaccard(a: set[str], b: set[str]) -> float:
    union = a | b
    return len(a & b) / len(union) if union else 0.0


def normalise(text: str) -> str:
    return re.sub(r"[^a-z0-9 ]", "", text.lower()).strip()


def find_similar_pairs(results: dict[str, dict], threshold: float) -> list[tuple[str, str, float]]:
    """Return (earlier_id, later_id, score) for every pair that is too similar."""
    words = {cid: content_words(copy) for cid, copy in results.items()}
    pairs = []
    for a, b in itertools.combinations(sorted(results), 2):
        score = jaccard(words[a], words[b])
        same_text = (
            normalise(results[a]["headline"]) == normalise(results[b]["headline"])
            or normalise(results[a]["subject_line"]) == normalise(results[b]["subject_line"])
        )
        if same_text:
            score = 1.0
        if score >= threshold:
            pairs.append((a, b, round(score, 2)))
    return pairs


def max_similarity(results: dict[str, dict]) -> float:
    words = {cid: content_words(copy) for cid, copy in results.items()}
    scores = [jaccard(words[a], words[b]) for a, b in itertools.combinations(sorted(results), 2)]
    return round(max(scores), 2) if scores else 0.0


def repeated_ctas(results: dict[str, dict]) -> list[str]:
    seen: dict[str, list[str]] = {}
    for cid, copy in sorted(results.items()):
        seen.setdefault(normalise(copy["call_to_action"]), []).append(cid)
    return [f"{', '.join(ids)}: '{key}'" for key, ids in seen.items() if len(ids) > 1]


def generate_all(model: str, threshold: float, max_rounds: int):
    problems = validate_blueprints(BLUEPRINTS)
    if problems:
        raise RuntimeError("Blueprints are invalid: " + "; ".join(problems))
    stats_table = load_segment_stats()

    def stats_for(bp):
        return stats_table[stats_table["Segment"] == bp.segment].iloc[0]

    results: dict[str, dict] = {}
    for i, bp in enumerate(BLUEPRINTS, start=1):
        print(f"[{i}/{len(BLUEPRINTS)}] {bp.campaign_id} {bp.title} ...")
        results[bp.campaign_id] = write_copy(bp, stats_for(bp), model)

    by_id = {bp.campaign_id: bp for bp in BLUEPRINTS}
    pairs = find_similar_pairs(results, threshold)
    rounds_used = 0
    while pairs and rounds_used < max_rounds:
        rounds_used += 1
        to_redo = sorted({later for _, later, _ in pairs})
        print(f"\nDiversity round {rounds_used}: too similar -> {pairs}")
        print(f"Regenerating: {to_redo}")
        for cid in to_redo:
            results[cid] = write_copy(by_id[cid], stats_for(by_id[cid]), model)
        pairs = find_similar_pairs(results, threshold)
    return results, pairs, rounds_used, stats_table


def save_outputs(results: dict[str, dict], stats_table: pd.DataFrame, model: str) -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")

    records = []
    for bp in BLUEPRINTS:
        copy = results[bp.campaign_id]
        records.append({
            "campaign_id": bp.campaign_id, "segment": bp.segment, "concept": bp.concept,
            "title": bp.title, "objective": bp.objective, "channel": bp.channel,
            "mechanic": bp.mechanic, "success_metric_to_measure": bp.success_metric,
            "subject_line": copy["subject_line"], "headline": copy["headline"],
            "body": copy["body"], "call_to_action": copy["call_to_action"],
            "llm_model": model, "generation_attempts": copy["attempts"],
            "generated_at": stamp,
            "plan_source": "rule-based blueprint", "text_source": "LLM-generated, needs human review",
        })
    JSON_PATH.write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")

    lines = [
        "AI MARKETING ASSISTANT - CAMPAIGN PLAN",
        f"Generated: {stamp}   Model: {model}",
        "Campaign structure is rule-based. The text was written by an LLM and must be reviewed by a human.",
        "No performance figures are claimed. Success metrics describe what to MEASURE, not expected results.",
        "",
    ]
    for _, row in stats_table.sort_values("Cluster").iterrows():
        lines.append(f"=== {row['Segment']} ({int(row['Customer_Count'])} customers) ===")
        for rec in records:
            if rec["segment"] != row["Segment"]:
                continue
            lines += [
                "",
                f"{rec['campaign_id']} - {rec['title']}",
                f"Objective     : {rec['objective']}",
                f"Channel       : {rec['channel']}",
                f"Mechanic      : {rec['mechanic']}",
                f"Metric to track: {rec['success_metric_to_measure']}",
                f"Subject       : {rec['subject_line']}",
                f"Headline      : {rec['headline']}",
                f"Body          : {rec['body']}",
                f"Call to action: {rec['call_to_action']}",
            ]
        lines.append("")
    TXT_PATH.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate copy for all campaign blueprints.")
    parser.add_argument("--model", default=DEFAULT_MODEL, help="Ollama model name")
    parser.add_argument("--threshold", type=float, default=DEFAULT_THRESHOLD,
                        help="similarity at or above which two campaigns count as too similar")
    parser.add_argument("--max-rounds", type=int, default=DEFAULT_MAX_ROUNDS,
                        help="how many times to regenerate too-similar campaigns")
    args = parser.parse_args()

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    print(f"Model: {args.model}   similarity threshold: {args.threshold}\n")
    try:
        results, pairs, rounds_used, stats_table = generate_all(args.model, args.threshold, args.max_rounds)
    except RuntimeError as exc:
        print(f"ERROR: {exc}")
        return 1

    save_outputs(results, stats_table, args.model)

    print("\n=== Summary ===")
    print(f"Campaigns generated      : {len(results)}")
    print("Attempts per campaign    : " + ", ".join(f"{cid}={r['attempts']}" for cid, r in sorted(results.items())))
    print(f"Diversity rounds used    : {rounds_used}")
    print(f"Highest text similarity  : {max_similarity(results)} (threshold {args.threshold})")
    if pairs:
        print(f"WARNING - still too similar after {rounds_used} round(s): {pairs}")
    else:
        print("Diversity check          : PASSED (no pair of campaigns is too similar)")
    for item in repeated_ctas(results):
        print(f"Note - repeated call to action -> {item}")
    print(f"\nSaved: {JSON_PATH}\nSaved: {TXT_PATH}")
    print("Reminder: read the texts yourself - rules cannot catch typos such as glued words.")
    return 0


if __name__ == "__main__":
    sys.exit(main())