
import pandas as pd
import numpy as np
import os
import joblib

from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer

print("========== CUSTOMER SEGMENTATION ==========")

# Load RFM data
rfm = pd.read_csv("outputs/customer_rfm.csv")

# Select features
features = ["Recency", "Frequency", "Monetary"]
X = rfm[features]

# Build ML pipeline
model = Pipeline([
    ("log_transform", FunctionTransformer(np.log1p, validate=False)),
    ("scaler", StandardScaler()),
    ("kmeans", KMeans(
        n_clusters=4,
        random_state=42,
        n_init=10
    ))
])

# Train K-Means
print("\nTraining K-Means model...")

rfm["Cluster"] = model.fit_predict(X)

# Calculate cluster statistics
summary = rfm.groupby("Cluster")[features].mean().round(2)

# Count customers in each cluster
summary["Customer_Count"] = rfm.groupby("Cluster").size()

# Save results
os.makedirs("models", exist_ok=True)

joblib.dump(model, "models/customer_segmentation.pkl")

rfm.to_csv("outputs/customer_segments.csv", index=False)

summary.to_csv("outputs/segment_summary.csv")

# Display results
print("\nTotal Customers:", len(rfm))

print("\nCluster Distribution:")
print(rfm["Cluster"].value_counts().sort_index())

print("\nCluster Summary:")
print(summary)

print("\nModel saved: models/customer_segmentation.pkl")
print("Segments saved: outputs/customer_segments.csv")

print("\n========== SEGMENTATION COMPLETED ==========")
