
import pandas as pd
import os

# Load original dataset
file_path = "data/Online Retail.xlsx"
df = pd.read_excel(file_path)

print("========== DATA CLEANING ==========")

print("Original dataset:", df.shape)

# Remove duplicate records
df = df.drop_duplicates()

# Remove transactions without Customer ID
df = df.dropna(subset=["CustomerID"])

# Remove records without product descriptions
df = df.dropna(subset=["Description"])

# Remove cancelled transactions
df = df[~df["InvoiceNo"].astype(str).str.startswith("C")]

# Keep only valid purchase quantities
df = df[df["Quantity"] > 0]

# Keep only valid product prices
df = df[df["UnitPrice"] > 0]

# Convert CustomerID to integer
df["CustomerID"] = df["CustomerID"].astype(int)

# Calculate total sales for each transaction item
df["TotalPrice"] = df["Quantity"] * df["UnitPrice"]

# Reset index
df = df.reset_index(drop=True)

# Create output directory if needed
os.makedirs("outputs", exist_ok=True)

# Save cleaned dataset
output_path = "outputs/cleaned_retail.csv"
df.to_csv(output_path, index=False)

print("\n========== CLEANING RESULTS ==========")
print("Cleaned dataset:", df.shape)
print("Remaining missing values:", df.isnull().sum().sum())
print("Remaining duplicates:", df.duplicated().sum())
print("Total sales value:", round(df["TotalPrice"].sum(), 2))
print("\nCleaned data saved to:", output_path)

print("\n========== CLEANING COMPLETED ==========")
