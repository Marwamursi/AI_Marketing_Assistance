
from pathlib import Path
import json
import random

import pandas as pd


# ==========================================
# CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

OUTPUT_DIR = PROJECT_ROOT / "outputs"
AUDIENCE_DIR = OUTPUT_DIR / "target_audiences"

CAMPAIGN_PLAN_FILE = OUTPUT_DIR / "campaign_plan.json"

RESULTS_FILE = OUTPUT_DIR / "campaign_simulation_results.csv"


# ==========================================
# LOAD CAMPAIGNS
# ==========================================

def load_campaigns():

    with open(CAMPAIGN_PLAN_FILE, "r", encoding="utf-8") as file:
        campaigns = json.load(file)

    return campaigns


# ==========================================
# LOAD TARGET AUDIENCE
# ==========================================

def load_audience(campaign_id):

    matching_files = list(
        AUDIENCE_DIR.glob(f"{campaign_id}*.csv")
    )

    if not matching_files:
        return pd.DataFrame()

    return pd.read_csv(matching_files[0])


# ==========================================
# ESTIMATE AVERAGE ORDER VALUE
# ==========================================

def estimate_average_order_value(audience):

    if audience.empty:
        return 0.0

    if not {"Monetary", "Frequency"}.issubset(audience.columns):
        return 0.0

    valid = audience[
        (audience["Frequency"] > 0)
        & (audience["Monetary"] > 0)
    ]

    if valid.empty:
        return 0.0

    # Historical average spending per invoice,
    # estimated from customer-level RFM data.
    return float(
        (valid["Monetary"] / valid["Frequency"]).mean()
    )


# ==========================================
# SIMULATION ASSUMPTIONS
# ==========================================

def get_channel_rates(channel):

    channel = str(channel).lower()

    if "sms" in channel:
        return {
            "reach": (0.90, 0.98),
            "open": (0.75, 0.90),
            "click": (0.10, 0.22),
            "conversion": (0.02, 0.07),
        }

    if "social" in channel or "ads" in channel:
        return {
            "reach": (0.70, 0.90),
            "open": (0.0, 0.0),
            "click": (0.04, 0.12),
            "conversion": (0.01, 0.04),
        }

    return {
        "reach": (0.85, 0.97),
        "open": (0.20, 0.40),
        "click": (0.08, 0.18),
        "conversion": (0.02, 0.08),
    }


# ==========================================
# SIMULATE ONE CAMPAIGN
# ==========================================

def simulate_campaign(campaign):

    campaign_id = campaign.get("campaign_id", "Unknown")
    title = campaign.get("title", campaign_id)
    channel = campaign.get("channel", "Email")

    audience = load_audience(campaign_id)

    if audience.empty:
        print(f"Skipping {campaign_id}: No audience found.")
        return None

    audience_size = len(audience)

    rates = get_channel_rates(channel)

    # Fixed seed makes the simulation reproducible.
    rng = random.Random(campaign_id)

    reach_rate = rng.uniform(*rates["reach"])
    open_rate = rng.uniform(*rates["open"])
    click_rate = rng.uniform(*rates["click"])
    conversion_rate = rng.uniform(*rates["conversion"])

    reached = round(audience_size * reach_rate)

    if rates["open"] == (0.0, 0.0):
        opened = 0
        clicks = round(reached * click_rate)
    else:
        opened = round(reached * open_rate)
        clicks = round(opened * click_rate)

    conversions = round(clicks * conversion_rate)

    average_order_value = estimate_average_order_value(audience)

    estimated_revenue = conversions * average_order_value

    actual_reach_rate = reached / audience_size if audience_size else 0
    actual_open_rate = (
        opened / reached if reached and opened else 0
    )
    actual_ctr = clicks / reached if reached else 0
    actual_conversion_rate = (
        conversions / clicks if clicks else 0
    )

    return {
        "Campaign_ID": campaign_id,
        "Campaign_Name": title,
        "Target_Segment": campaign.get("segment", "Unknown"),
        "Channel": channel,
        "Targeted_Customers": audience_size,
        "Reached_Customers": reached,
        "Opened_Messages": opened,
        "Clicks": clicks,
        "Conversions": conversions,
        "Reach_Rate": round(actual_reach_rate * 100, 2),
        "Open_Rate": round(actual_open_rate * 100, 2),
        "Click_Through_Rate": round(actual_ctr * 100, 2),
        "Conversion_Rate": round(actual_conversion_rate * 100, 2),
        "Estimated_Average_Order_Value": round(
            average_order_value, 2
        ),
        "Estimated_Revenue": round(estimated_revenue, 2),
        "Result_Type": "Simulated",
    }


# ==========================================
# RUN ALL CAMPAIGNS
# ==========================================

def run_simulation():

    campaigns = load_campaigns()

    results = []

    print("\nStarting Campaign Simulation...\n")

    for campaign in campaigns:

        result = simulate_campaign(campaign)

        if result is not None:
            results.append(result)

            print(
                f"{result['Campaign_ID']} | "
                f"Reached: {result['Reached_Customers']} | "
                f"Clicks: {result['Clicks']} | "
                f"Conversions: {result['Conversions']} | "
                f"Estimated Revenue: ${result['Estimated_Revenue']:,.2f}"
            )

    if not results:
        print("No campaign results were generated.")
        return

    results_df = pd.DataFrame(results)

    results_df.to_csv(RESULTS_FILE, index=False)

    print("\n===================================")
    print("CAMPAIGN SIMULATION COMPLETED")
    print("===================================")

    print(f"Campaigns simulated: {len(results_df)}")
    print(f"Total targeted customers: {results_df['Targeted_Customers'].sum():,}")
    print(f"Total simulated conversions: {results_df['Conversions'].sum():,}")
    print(
        f"Total estimated revenue: "
        f"${results_df['Estimated_Revenue'].sum():,.2f}"
    )

    print(f"\nResults saved to: {RESULTS_FILE}")


if __name__ == "__main__":
    run_simulation()
