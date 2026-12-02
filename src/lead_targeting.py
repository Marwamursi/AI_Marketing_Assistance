
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent

CUSTOMERS_PATH = PROJECT_ROOT / "outputs" / "customer_segments.csv"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "target_audiences"

SEGMENT_NAMES = {
    0: "High Value Customers",
    1: "At-Risk Customers",
    2: "Recent Customers",
    3: "Regular Customers",
}

CAMPAIGNS = {
    "C01_VIP_Early_Access": 0,
    "C02_Loyalty_Tier_Program": 0,
    "C03_Refer_a_Friend": 0,
    "C04_We_Miss_You": 1,
    "C05_Feedback_Survey": 1,
    "C06_Reminder_Ads": 1,
    "C07_Second_Purchase": 2,
    "C08_Product_Discovery": 2,
    "C09_Smart_Bundles": 3,
    "C10_Seasonal_Stock_Up": 3,
}


def load_customers():
    customers = pd.read_csv(CUSTOMERS_PATH)
    customers["Cluster"] = customers["Cluster"].astype(int)
    return customers


def select_audience(customers, target_cluster):
    audience = customers[
        customers["Cluster"] == target_cluster
    ].copy()

    return audience.sort_values(
        ["Monetary", "Frequency"],
        ascending=False
    )


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    customers = load_customers()

    print("LEAD TARGETING COMPLETED")
    print("=" * 50)

    for campaign_name, cluster in CAMPAIGNS.items():
        audience = select_audience(customers, cluster)

        output_path = OUTPUT_DIR / f"{campaign_name}.csv"
        audience.to_csv(output_path, index=False)

        print(f"\nCampaign: {campaign_name}")
        print(f"Target segment: {SEGMENT_NAMES[cluster]}")
        print(f"Audience size: {len(audience)}")
        print(f"Saved: {output_path.name}")

    print("\nAll campaign audiences generated successfully.")


if __name__ == "__main__":
    main()
