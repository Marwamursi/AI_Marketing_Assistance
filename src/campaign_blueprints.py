"""Campaign blueprints for the AI Marketing Assistant.

Design principle
----------------
Python decides WHAT each campaign is (segment, concept, channel, mechanic, success metric).
The LLM will later only write the creative text for a blueprint it is given.
This keeps the 10 campaigns genuinely different and keeps every number traceable
to outputs/segment_summary.csv.

This file is rule-based logic. It contains no machine learning and no LLM calls.

Run from the project root:
    python src\\campaign_blueprints.py
"""
from __future__ import annotations

import re
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SEGMENT_SUMMARY_PATH = PROJECT_ROOT / "outputs" / "segment_summary.csv"

# Manual interpretation of the K-Means clusters (not supervised labels).
SEGMENT_NAMES = {
    0: "High Value Customers",
    1: "At-Risk Customers",
    2: "Recent Customers",
    3: "Regular Customers",
}

REQUIRED_COLUMNS = ["Cluster", "Recency", "Frequency", "Monetary", "Customer_Count"]
MIN_PER_SEGMENT = 2
MAX_PER_SEGMENT = 3
EXPECTED_TOTAL = 10


@dataclass(frozen=True)
class CampaignBlueprint:
    campaign_id: str
    segment: str
    concept: str          # campaign category - must be unique across all blueprints
    title: str
    objective: str
    channel: str
    mechanic: str         # what the customer actually receives or does
    success_metric: str   # what we would MEASURE (no promised numbers)
    creative_brief: str   # the only thing the LLM will be asked to write about


BLUEPRINTS: list[CampaignBlueprint] = [
    # ---- High Value Customers (3) ----
    CampaignBlueprint(
        "C01", "High Value Customers", "early_access", "VIP Early Access",
        "Reward top customers and increase repeat purchases of new products.",
        "Email", "Access to new arrivals before the public launch",
        "Share of targeted customers who purchase during the early-access window",
        "Write an exclusive invitation that makes our best customers feel like insiders.",
    ),
    CampaignBlueprint(
        "C02", "High Value Customers", "loyalty_tiers", "Loyalty Tier Program",
        "Build long-term loyalty by recognising cumulative spending.",
        "Email and account page", "Status tiers with perks that unlock as spending grows",
        "Number of customers who move up a tier",
        "Explain a simple tier system and motivate customers to reach the next level.",
    ),
    CampaignBlueprint(
    "C03", "High Value Customers", "referral", "Refer-a-Business Program",
    "Turn loyal customers into acquisition channels.",
    "Email and social media",
    "Invite loyal customers to recommend the store to others. "
    "Any referral reward must be defined and approved by the business.",
    "Number of new customers acquired through referral codes",
    "Write a friendly message that encourages customers to recommend "
    "the store without promising an unspecified reward or benefit.",
),
    # ---- At-Risk Customers (3) ----
    CampaignBlueprint(
        "C04", "At-Risk Customers", "winback_offer", "We Miss You Offer",
        "Bring inactive customers back for one more purchase.",
        "Email", "Time-limited comeback incentive on the next order",
        "Reactivation rate: inactive customers who place an order during the campaign",
        "Write a warm, non-pushy message that acknowledges the customer has been away.",
    ),
    CampaignBlueprint(
        "C05", "At-Risk Customers", "feedback_survey", "Tell Us What Went Wrong",
        "Learn why customers stopped buying and show that we listen.",
        "Email", "Short survey, with a small thank-you for completing it",
        "Survey response rate and the most common reasons given",
        "Write a humble, short request for honest feedback.",
    ),
    CampaignBlueprint(
        "C06", "At-Risk Customers", "retargeting_ads", "Reminder Ads",
        "Re-engage lapsed customers outside their inbox.",
        "Paid social media ads", "Ads featuring products the customer bought before",
        "Click-through rate and returning-visitor rate from the ads",
        "Write short ad copy that reminds customers of products they liked.",
    ),
    # ---- Recent Customers (2) ----
    CampaignBlueprint(
        "C07", "Recent Customers", "second_purchase", "Second Purchase Journey",
        "Move new buyers from one order to a repeat order.",
        "Automated email series", "Three-message welcome sequence after the first order",
        "Share of recent customers who place a second order",
        "Write a welcoming sequence that thanks the customer and suggests a next step.",
    ),
    CampaignBlueprint(
        "C08", "Recent Customers", "product_education", "Gift Ideas & Inspiration Guide",
        "Increase product discovery for customers who just joined.",
        "Email and website content", "Curated guide of popular and seasonal products",
        "Guide click-through rate and number of distinct products viewed",
        "Write an inspiring guide introduction that helps customers discover products.",
    ),
    # ---- Regular Customers (2) ----
    CampaignBlueprint(
        "C09", "Regular Customers", "bundle_cross_sell", "Smart Bundles",
        "Increase basket size by combining products that fit together.",
        "Email and product pages", "Pre-built product bundles with a bundle price",
        "Average order value for orders containing a bundle",
        "Write a persuasive message that shows the benefit of buying products together.",
    ),
    CampaignBlueprint(
        "C10", "Regular Customers", "seasonal_push", "Seasonal Stock-Up Reminder",
        "Bring regular customers back at the right moment of the year.",
        "Email and website banner", "Deadline-based reminder to order before the peak season",
        "Orders placed during the campaign window compared with the same customers' normal pace",
        "Write a timely message that creates helpful urgency without pressure.",
    ),
]


def validate_blueprints(blueprints: list[CampaignBlueprint]) -> list[str]:
    """Return a list of problems. An empty list means the plan is valid."""
    problems: list[str] = []

    if len(blueprints) != EXPECTED_TOTAL:
        problems.append(f"Expected {EXPECTED_TOTAL} campaigns, found {len(blueprints)}.")

    for field in ("campaign_id", "concept", "title", "mechanic"):
        counts = Counter(getattr(b, field) for b in blueprints)
        repeated = [value for value, n in counts.items() if n > 1]
        if repeated:
            problems.append(f"Repeated {field}: {repeated}")

    combos = Counter((b.channel, b.mechanic) for b in blueprints)
    if any(n > 1 for n in combos.values()):
        problems.append("Two campaigns share the same channel and mechanic.")

    known_segments = set(SEGMENT_NAMES.values())
    per_segment = Counter(b.segment for b in blueprints)
    for segment in known_segments:
        n = per_segment.get(segment, 0)
        if not MIN_PER_SEGMENT <= n <= MAX_PER_SEGMENT:
            problems.append(
                f"{segment}: {n} campaigns (allowed {MIN_PER_SEGMENT}-{MAX_PER_SEGMENT})."
            )
    for segment in per_segment:
        if segment not in known_segments:
            problems.append(f"Unknown segment name: {segment}")

    # No invented performance claims: blueprints must not contain percentages.
    percent = re.compile(r"\d\s*%|percent", re.IGNORECASE)
    for b in blueprints:
        for field in ("objective", "mechanic", "success_metric", "creative_brief"):
            if percent.search(getattr(b, field)):
                problems.append(f"{b.campaign_id}.{field} contains a percentage claim.")

    return problems


def load_segment_stats(path: Path = SEGMENT_SUMMARY_PATH) -> pd.DataFrame:
    """Load the verified segment statistics and attach the segment names."""
    if not path.exists():
        raise FileNotFoundError(
            f"Missing {path}. Run src\\customer_segmentation.py first."
        )
    stats = pd.read_csv(path)
    missing = [c for c in REQUIRED_COLUMNS if c not in stats.columns]
    if missing:
        raise ValueError(f"{path.name} is missing columns {missing}. Found: {list(stats.columns)}")
    stats = stats[REQUIRED_COLUMNS].copy()
    stats["Segment"] = stats["Cluster"].map(SEGMENT_NAMES)
    if stats["Segment"].isna().any():
        raise ValueError("segment_summary.csv contains a Cluster id not listed in SEGMENT_NAMES.")
    return stats


def main() -> int:
    problems = validate_blueprints(BLUEPRINTS)
    print("=== Blueprint validation ===")
    if problems:
        for p in problems:
            print(f"  FAIL: {p}")
        return 1
    print(f"  OK: {len(BLUEPRINTS)} campaigns, all concepts and mechanics are unique.")

    stats = load_segment_stats()
    print("\n=== Campaign plan by segment (statistics read from segment_summary.csv) ===")
    for _, row in stats.sort_values("Cluster").iterrows():
        print(
            f"\n[{row['Segment']}]  customers={int(row['Customer_Count'])}  "
            f"recency={row['Recency']:.1f}d  frequency={row['Frequency']:.2f}  "
            f"monetary={row['Monetary']:.2f}"
        )
        for b in BLUEPRINTS:
            if b.segment == row["Segment"]:
                print(f"  {b.campaign_id}  {b.title:<32} concept={b.concept:<18} channel={b.channel}")
    return 0


if __name__ == "__main__":
    sys.exit(main())