
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = PROJECT_ROOT / "outputs" / "cleaned_retail.csv"
SEGMENTS_PATH = PROJECT_ROOT / "outputs" / "customer_segments.csv"

OUTPUT_DIR = PROJECT_ROOT / "outputs"


def load_data():
    transactions = pd.read_csv(DATA_PATH)
    segments = pd.read_csv(SEGMENTS_PATH)

    transactions["CustomerID"] = transactions["CustomerID"].astype(str)
    segments["CustomerID"] = segments["CustomerID"].astype(str)

    return transactions, segments


def analyze_products(transactions):
    products = (
        transactions.groupby(["StockCode", "Description"], as_index=False)
        .agg(
            Units_Sold=("Quantity", "sum"),
            Revenue=("TotalPrice", "sum"),
            Orders=("InvoiceNo", "nunique"),
            Unique_Customers=("CustomerID", "nunique"),
        )
        .sort_values("Revenue", ascending=False)
    )

    return products


def analyze_products_by_segment(transactions, segments):
    data = transactions.merge(
        segments[["CustomerID", "Cluster"]],
        on="CustomerID",
        how="inner"
    )

    result = (
        data.groupby(["Cluster", "StockCode", "Description"], as_index=False)
        .agg(
            Units_Sold=("Quantity", "sum"),
            Revenue=("TotalPrice", "sum"),
            Orders=("InvoiceNo", "nunique"),
            Unique_Customers=("CustomerID", "nunique"),
        )
        .sort_values(["Cluster", "Revenue"], ascending=[True, False])
    )

    return result


def main():
    OUTPUT_DIR.mkdir(exist_ok=True)

    transactions, segments = load_data()

    products = analyze_products(transactions)
    segment_products = analyze_products_by_segment(
        transactions, segments
    )

    products.to_csv(
        OUTPUT_DIR / "product_performance.csv",
        index=False
    )

    segment_products.to_csv(
        OUTPUT_DIR / "products_by_segment.csv",
        index=False
    )

    print("PRODUCT ANALYSIS COMPLETED")
    print("-" * 40)

    print(f"Total unique products: {len(products)}")
    print(f"Total customer segments: {segments['Cluster'].nunique()}")

    print("\nTop 10 products by revenue:")
    print(
        products.head(10)[
            ["Description", "Units_Sold", "Revenue", "Orders"]
        ].to_string(index=False)
    )

    print("\nTop 5 products in each customer segment:")

    for cluster in sorted(segment_products["Cluster"].unique()):
        print(f"\nCluster {cluster}")

        top_products = (
            segment_products[
                segment_products["Cluster"] == cluster
            ].head(5)
        )

        print(
            top_products[
                ["Description", "Units_Sold", "Revenue"]
            ].to_string(index=False)
        )

    print("\nSaved:")
    print("outputs/product_performance.csv")
    print("outputs/products_by_segment.csv")


if __name__ == "__main__":
    main()
