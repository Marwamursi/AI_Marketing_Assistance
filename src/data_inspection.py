
import pandas as pd

# Load the dataset
file_path = "data/Online Retail.xlsx"
df = pd.read_excel(file_path)

print("\n========== DATASET OVERVIEW ==========")

# Dataset dimensions
print("\nDataset Shape:", df.shape)

# Column names
print("\nColumns:")
print(df.columns.tolist())

# First 5 records
print("\nFirst 5 Rows:")
print(df.head())

# Data types
print("\nData Types:")
print(df.dtypes)

# Missing values
print("\nMissing Values:")
print(df.isnull().sum())

# Duplicate records
print("\nDuplicate Rows:")
print(df.duplicated().sum())

print("\n========== INSPECTION COMPLETED ==========")
