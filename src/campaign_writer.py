
"""Write creative copy for ONE campaign blueprint using a local Ollama model."""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request

import pandas as pd

from campaign_blueprints import (
    BLUEPRINTS,
    CampaignBlueprint,
    load_segment_stats,
)


# ============================================================
# Configuration
# ============================================================

OLLAMA_URL = "http://localhost:11434/api/generate"

DEFAULT_MODEL = "llama3.2:3b"
MAX_ATTEMPTS = 3
REQUEST_TIMEOUT_SECONDS = 180

REQUIRED_KEYS = (
    "subject_line",
    "headline",
    "body",
    "call_to_action",
)

MAX_WORDS = {
    "subject_line": 12,
    "headline": 14,
    "body": 110,
    "call_to_action": 8,
}

MIN_BODY_WORDS_BY_CAMPAIGN = {
    "C06": 15,
}

DEFAULT_MIN_BODY_WORDS = 30

FORBIDDEN_PATTERN = re.compile(
    r"%|\bpercent\b|[$\u00a3\u20ac]|\bguarantee",
    re.IGNORECASE,
)

PLACEHOLDER_PATTERN = re.compile(
    r"\[[^\]]*\]|\{[^}]*\}"
)

# Detect common accidentally joined words.
# This is a limited check, not a complete English spell checker.
JOINED_WORD_PATTERN = re.compile(
    r"\b(?:"
    r"canmake|willmake|shouldmake|couldmake|wouldmake|"
    r"andthe|ofthe|inthe|tothe|foryou|withthe|fromthe|"
    r"intheir|onthe|forthe|bythe|atthe|isthe|arethe"
    r")\b",
    re.IGNORECASE,
)

# Detect claims that require business information not supplied
# by the campaign plan or verified dataset.
UNSUPPORTED_CLAIM_PATTERNS = [
    re.compile(
        r"\b(?:free gift|thank-you gift|cashback)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:discount|save money|special offer|exclusive deal)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:free shipping|personalized support|24/7 support)\b",
        re.IGNORECASE,
    ),
]


# ============================================================
# Campaign settings
# ============================================================

def get_min_body_words(bp: CampaignBlueprint) -> int:
    """Return the minimum body length for the campaign."""

    return MIN_BODY_WORDS_BY_CAMPAIGN.get(
        bp.campaign_id,
        DEFAULT_MIN_BODY_WORDS,
    )


# ============================================================
# Prompt generation
# ============================================================

def build_prompt(
    bp: CampaignBlueprint,
    stats: pd.Series,
) -> str:
    """Build a grounded prompt using verified campaign information."""

    min_words = get_min_body_words(bp)

    return f"""You are a professional marketing copywriter
for a general online retail business.

Write creative marketing copy for ONE campaign.

Use the verified campaign information below.

VERIFIED CUSTOMER SEGMENT:
- Segment: {bp.segment}
- Customers in segment: {int(stats['Customer_Count'])}
- Average days since last purchase: {stats['Recency']:.0f}
- Average number of purchases: {stats['Frequency']:.1f}

CAMPAIGN PLAN:
- Title: {bp.title}
- Objective: {bp.objective}
- Channel: {bp.channel}
- Customer mechanic: {bp.mechanic}
- Creative brief: {bp.creative_brief}

STRICT FACTUAL RULES:
- The business is a general online retail business.
- The product category is unknown.
- Do not assume the store sells fashion, food, electronics,
  home products, garden products, or any specific category.
- Do not invent product names, brands, services, or product features.
- Do not invent discounts, prices, gifts, rewards, or free shipping.
- Do not promise loyalty benefits that are not explicitly verified.
- Do not invent seasons, weather, holidays, dates, or deadlines.
- Do not claim that a product is popular, best-selling, or trending
  unless this information is explicitly supplied.
- Treat campaign mechanics as proposed ideas, not proof that
  the business already provides these features.
- If a mechanic requires an unconfirmed benefit, describe the
  campaign concept without promising that benefit to customers.
- Do not invent performance results or statistics.

WRITING RULES:
- Write in English.
- Use a warm, professional, natural, persuasive tone.
- Keep the message relevant to the specified customer segment.
- Follow the campaign objective and mechanic.
- Do not mention customer counts or segment statistics.
- Never use placeholders such as [Brand Name] or {{product name}}.
- Avoid these phrases:
  "special offer", "valued customer", "excited to invite".
- Avoid repetitive marketing clichés.
- Use clear and complete sentences.
- Do not join separate words together.
- Check spelling and spacing before returning the response.
- If the channel is paid social media ads, write concise ad copy.
- If the campaign describes a sequence, write only the first message.
- Make the body informative and complete.

CAMPAIGN-SPECIFIC INSTRUCTIONS:
- For referral campaigns, clearly ask customers to recommend
  the store to another person.
- Do not promise referral rewards unless they are verified.
- Make the call to action directly related to the campaign objective.

OUTPUT LENGTH:
- subject_line: maximum 12 words.
- headline: maximum 14 words.
- body: between {min_words} and 90 words.
- call_to_action: maximum 8 words.

IMPORTANT:
The body must contain at least {min_words} complete words.
Do not ignore this requirement.

Return ONLY a valid JSON object with exactly these keys:
"subject_line", "headline", "body", "call_to_action".
"""


# ============================================================
# Ollama API
# ============================================================

def call_ollama(
    prompt: str,
    model: str,
    temperature: float,
) -> str:
    """Send one request to the local Ollama server."""

    payload = json.dumps({
        "model": model,
        "prompt": prompt,
        "stream": False,
        "format": "json",
        "options": {
            "temperature": temperature,
            "num_predict": 500,
        },
    }).encode("utf-8")

    request = urllib.request.Request(
        OLLAMA_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
    )

    try:
        with urllib.request.urlopen(
            request,
            timeout=REQUEST_TIMEOUT_SECONDS,
        ) as response:
            result = json.loads(
                response.read().decode("utf-8")
            )
            return result["response"]

    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            raise RuntimeError(
                f"Model '{model}' was not found. "
                "Check the model name using: ollama list"
            ) from exc

        raise RuntimeError(
            f"Ollama returned HTTP {exc.code}."
        ) from exc

    except urllib.error.URLError as exc:
        raise RuntimeError(
            "Cannot connect to Ollama at "
            "http://localhost:11434. "
            "Make sure Ollama is running."
        ) from exc

    except TimeoutError as exc:
        raise RuntimeError(
            f"Ollama did not respond within "
            f"{REQUEST_TIMEOUT_SECONDS} seconds."
        ) from exc


# ============================================================
# Output validation
# ============================================================

def parse_and_validate(
    raw: str,
    customer_count: int,
    min_body_words: int,
) -> tuple[dict | None, list[str]]:
    """Parse and validate generated marketing copy."""

    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return None, ["Output is not valid JSON."]

    if not isinstance(data, dict):
        return None, ["Output JSON is not an object."]

    problems = []
    copy = {}

    if set(data.keys()) != set(REQUIRED_KEYS):
        problems.append(
            "Output must contain exactly the four required keys."
        )

    for key in REQUIRED_KEYS:
        value = data.get(key)

        if not isinstance(value, str) or not value.strip():
            problems.append(f"Missing or empty '{key}'.")
            continue

        value = value.strip()
        copy[key] = value

        word_count = len(value.split())

        if word_count > MAX_WORDS[key]:
            problems.append(
                f"'{key}' has {word_count} words "
                f"(maximum {MAX_WORDS[key]})."
            )

        if FORBIDDEN_PATTERN.search(value):
            problems.append(
                f"'{key}' contains a forbidden percentage, "
                "currency amount, or guarantee."
            )

        if PLACEHOLDER_PATTERN.search(value):
            problems.append(
                f"'{key}' contains an unfilled placeholder."
            )

        if JOINED_WORD_PATTERN.search(value):
            problems.append(
                f"'{key}' may contain joined words."
            )

        if str(customer_count) in value:
            problems.append(
                f"'{key}' mentions the segment customer count."
            )

        for pattern in UNSUPPORTED_CLAIM_PATTERNS:
            if pattern.search(value):
                problems.append(
                    f"'{key}' may contain an unverified "
                    "business benefit or promotional claim."
                )
                break

    if "body" in copy:
        body_words = len(copy["body"].split())

        if body_words < min_body_words:
            problems.append(
                f"'body' is too short "
                f"({body_words} words; minimum {min_body_words})."
            )

    if problems:
        return None, problems

    return copy, []


# ============================================================
# Generate copy with intelligent retries
# ============================================================

def write_copy(
    bp: CampaignBlueprint,
    stats: pd.Series,
    model: str,
) -> dict:
    """Generate copy and use validation feedback when retrying."""

    base_prompt = build_prompt(bp, stats)
    min_words = get_min_body_words(bp)

    feedback = ""

    for attempt in range(1, MAX_ATTEMPTS + 1):
        if attempt == 1:
            prompt = base_prompt
        else:
            prompt = (
                base_prompt
                + "\n\nIMPORTANT: Your previous response "
                "was rejected by the validation system.\n"
                + f"Validation feedback: {feedback}\n"
                + f"Rewrite the complete body using at least "
                f"{min_words + 10} words and no more than 90 words.\n"
                + "Remove every unsupported claim and placeholder.\n"
                + "Correct every validation problem, including "
                "joined words and spelling errors.\n"
                + "Keep the same campaign concept and objective.\n"
                + "Return only the required JSON object."
            )

        temperature = 0.6 + 0.1 * attempt

        raw = call_ollama(
            prompt,
            model,
            temperature,
        )

        copy, problems = parse_and_validate(
            raw,
            int(stats["Customer_Count"]),
            min_words,
        )

        if copy is not None:
            return {
                "attempts": attempt,
                "model": model,
                **copy,
            }

        feedback = "; ".join(problems)

        print(
            f"  attempt {attempt} rejected: {feedback}"
        )

    raise RuntimeError(
        f"No valid copy after {MAX_ATTEMPTS} attempts "
        f"for {bp.campaign_id}."
    )


# ============================================================
# Main
# ============================================================

def main() -> int:
    parser = argparse.ArgumentParser(
        description="Write copy for one campaign blueprint."
    )

    parser.add_argument(
        "--id",
        default="C01",
        help="Campaign ID, for example C06",
    )

    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        help="Ollama model name",
    )

    args = parser.parse_args()

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    matches = [
        bp for bp in BLUEPRINTS
        if bp.campaign_id == args.id.upper()
    ]

    if not matches:
        valid_ids = [
            bp.campaign_id for bp in BLUEPRINTS
        ]

        print(
            f"Unknown campaign ID '{args.id}'. "
            f"Valid IDs: {valid_ids}"
        )
        return 1

    blueprint = matches[0]

    stats_table = load_segment_stats()

    matching_stats = stats_table[
        stats_table["Segment"] == blueprint.segment
    ]

    if matching_stats.empty:
        print(
            f"Could not find statistics for "
            f"{blueprint.segment}."
        )
        return 1

    stats = matching_stats.iloc[0]
    min_words = get_min_body_words(blueprint)

    print(
        f"Campaign {blueprint.campaign_id}: "
        f"{blueprint.title} [{blueprint.segment}]"
    )
    print(f"Model: {args.model}")
    print(f"Minimum body length: {min_words} words\n")

    try:
        result = write_copy(
            blueprint,
            stats,
            args.model,
        )
    except RuntimeError as exc:
        print(f"ERROR: {exc}")
        return 1

    print(
        f"Accepted after {result['attempts']} attempt(s).\n"
    )
    print(f"Subject : {result['subject_line']}")
    print(f"Headline: {result['headline']}")
    print(f"Body    : {result['body']}")
    print(f"CTA     : {result['call_to_action']}")

    print(
        "\n[LLM-generated text. Validated by Python rules.]"
    )

    return 0


if __name__ == "__main__":
    sys.exit(main())
