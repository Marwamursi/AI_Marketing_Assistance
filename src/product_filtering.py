
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_PATH = PROJECT_ROOT / "outputs" / "product_performance.csv"
OUTPUT_PATH = PROJECT_ROOT / "outputs" / "marketable_products.csv"

MIN_CUSTOMERS = 10
MIN_ORDERS = 10

EXCLUDED_CODES = {"POST", "M"}


def main():
    products = pd.read_csv(INPUT_PATH)

    products["StockCode"] = products["StockCode"].astype(str)

    filtered = products[
        (~products["StockCode"].isin(EXCLUDED_CODES))
        & (products["Unique_Customers"] >= MIN_CUSTOMERS)
        & (products["Orders"] >= MIN_ORDERS)
    ].copy()

    # Normalize metrics to comparable 0-1 scales.
    for column in ["Revenue", "Orders", "Unique_Customers"]:
        maximum = filtered[column].max()
        filtered[f"{column}_Score"] = (
            filtered[column] / maximum if maximum > 0 else 0
        )

    filtered["Marketing_Score"] = (
        filtered["Revenue_Score"] * 0.4
        + filtered["Orders_Score"] * 0.3
        + filtered["Unique_Customers_Score"] * 0.3
    )

    filtered = filtered.sort_values(
        "Marketing_Score",
        ascending=False
    )

    filtered.to_csv(OUTPUT_PATH, index=False)

    print("PRODUCT FILTERING COMPLETED")
    print("-" * 40)
    print(f"Original products: {len(products)}")
    print(f"Marketable products: {len(filtered)}")
    print(f"Excluded products: {len(products) - len(filtered)}")

    print("\nTop 15 products for marketing:")
    print(
        filtered.head(15)[
            [
                "StockCode",
                "Description",
                "Unique_Customers",
                "Orders",
                "Revenue",
                "Marketing_Score",
            ]
        ].to_string(index=False)
    )

    print(f"\nSaved: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
