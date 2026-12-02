
import pandas as pd

# Load cleaned dataset
df = pd.read_csv(
    "outputs/cleaned_retail.csv",
    parse_dates=["InvoiceDate"]
)

print("========== CUSTOMER RFM ANALYSIS ==========")

# Set reference date
reference_date = df["InvoiceDate"].max() + pd.Timedelta(days=1)

# Calculate RFM metrics
rfm = df.groupby("CustomerID").agg({

    "InvoiceDate": lambda x: (reference_date - x.max()).days,

    "InvoiceNo": "nunique",

    "TotalPrice": "sum"

})

# Rename columns
rfm.rename(columns={

    "InvoiceDate": "Recency",

    "InvoiceNo": "Frequency",

    "TotalPrice": "Monetary"

}, inplace=True)

# Round monetary values
rfm["Monetary"] = rfm["Monetary"].round(2)

# Save customer analysis
rfm.to_csv("outputs/customer_rfm.csv")

# Display results
print("\nTotal Customers:", len(rfm))

print("\nRFM Sample:")
print(rfm.head(10))

print("\nRFM Statistics:")
print(rfm.describe())

print("\nRFM analysis saved successfully!")

print("\n========== COMPLETED ==========")
