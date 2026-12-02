
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent

TRANSACTIONS_PATH = PROJECT_ROOT / "outputs" / "cleaned_retail.csv"
SEGMENTS_PATH = PROJECT_ROOT / "outputs" / "customer_segments.csv"
FILTERED_PRODUCTS_PATH = PROJECT_ROOT / "outputs" / "marketable_products.csv"

OUTPUT_PATH = PROJECT_ROOT / "outputs" / "segment_product_recommendations.csv"

TOP_N = 10

SEGMENT_NAMES = {
    0: "High Value Customers",
    1: "At-Risk Customers",
    2: "Recent Customers",
    3: "Regular Customers",
}


def load_data():
    transactions = pd.read_csv(TRANSACTIONS_PATH)
    segments = pd.read_csv(SEGMENTS_PATH)
    marketable_products = pd.read_csv(FILTERED_PRODUCTS_PATH)

    transactions["CustomerID"] = transactions["CustomerID"].astype(str)
    segments["CustomerID"] = segments["CustomerID"].astype(str)

    marketable_products["StockCode"] = (
        marketable_products["StockCode"].astype(str)
    )

    return transactions, segments, marketable_products


def calculate_segment_product_performance(
    transactions,
    segments,
    marketable_products
):
    data = transactions.merge(
        segments[["CustomerID", "Cluster"]],
        on="CustomerID",
        how="inner"
    )

    data["StockCode"] = data["StockCode"].astype(str)

    # Keep only products that passed the product filtering stage.
    data = data.merge(
        marketable_products[["StockCode"]].drop_duplicates(),
        on="StockCode",
        how="inner"
    )

    performance = (
        data.groupby(
            ["Cluster", "StockCode", "Description"],
            as_index=False
        )
        .agg(
            Units_Sold=("Quantity", "sum"),
            Revenue=("TotalPrice", "sum"),
            Orders=("InvoiceNo", "nunique"),
            Unique_Customers=("CustomerID", "nunique"),
        )
    )

    return performance


def calculate_marketing_score(performance):
    performance["Marketing_Score"] = 0.0

    for cluster in performance["Cluster"].unique():
        mask = performance["Cluster"] == cluster
        group = performance.loc[mask].copy()

        for column in ["Revenue", "Orders", "Unique_Customers"]:
            maximum = group[column].max()

            if maximum > 0:
                performance.loc[mask, f"{column}_Score"] = (
                    group[column] / maximum
                )
            else:
                performance.loc[mask, f"{column}_Score"] = 0.0

        performance.loc[mask, "Marketing_Score"] = (
            performance.loc[mask, "Revenue_Score"] * 0.4
            + performance.loc[mask, "Orders_Score"] * 0.3
            + performance.loc[mask, "Unique_Customers_Score"] * 0.3
        )

    return performance


def main():
    transactions, segments, marketable_products = load_data()

    performance = calculate_segment_product_performance(
        transactions,
        segments,
        marketable_products
    )

    performance = calculate_marketing_score(performance)

    performance["Segment"] = performance["Cluster"].map(SEGMENT_NAMES)

    performance = performance.sort_values(
        ["Cluster", "Marketing_Score"],
        ascending=[True, False]
    )

    recommendations = (
        performance.groupby("Cluster", group_keys=False)
        .head(TOP_N)
        .copy()
    )

    recommendations.to_csv(OUTPUT_PATH, index=False)

    print("SEGMENT PRODUCT RECOMMENDATIONS COMPLETED")
    print("-" * 50)

    for cluster in sorted(recommendations["Cluster"].unique()):
        group = recommendations[
            recommendations["Cluster"] == cluster
        ]

        print(f"\n{SEGMENT_NAMES.get(cluster, cluster)}")
        print(
            group[
                [
                    "Description",
                    "Unique_Customers",
                    "Orders",
                    "Revenue",
                    "Marketing_Score",
                ]
            ].to_string(index=False)
        )

    print("\nSaved:")
    print(OUTPUT_PATH)


if __name__ == "__main__":
    main()
