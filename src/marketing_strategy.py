
import pandas as pd

# Load customer segments
df = pd.read_csv("outputs/customer_segments.csv")

# Marketing strategies
strategies = {
    0: {
        "Segment": "High Value Customers",
        "Campaign": "VIP Loyalty Campaign",
        "Strategy": "Offer exclusive products, loyalty rewards and early access."
    },
    1: {
        "Segment": "At-Risk Customers",
        "Campaign": "Customer Win-Back Campaign",
        "Strategy": "Send personalized discounts and product reminders."
    },
    2: {
        "Segment": "Recent Customers",
        "Campaign": "Repeat Purchase Campaign",
        "Strategy": "Recommend related products and encourage another purchase."
    },
    3: {
        "Segment": "Regular Customers",
        "Campaign": "Upselling Campaign",
        "Strategy": "Promote premium products and complementary items."
    }
}

# Generate marketing recommendations
df["Segment_Name"] = df["Cluster"].map(
    lambda x: strategies[x]["Segment"]
)

df["Campaign"] = df["Cluster"].map(
    lambda x: strategies[x]["Campaign"]
)

df["Marketing_Strategy"] = df["Cluster"].map(
    lambda x: strategies[x]["Strategy"]
)

# Save recommendations
df.to_csv("outputs/marketing_recommendations.csv", index=False)

# Display summary
print("========== MARKETING STRATEGY ENGINE ==========")

for cluster, strategy in strategies.items():

    count = len(df[df["Cluster"] == cluster])

    print(f"\n{strategy['Segment']}")
    print("Customers:", count)
    print("Campaign:", strategy["Campaign"])
    print("Strategy:", strategy["Strategy"])

print("\nRecommendations saved successfully!")
print("File: outputs/marketing_recommendations.csv")

print("\n========== COMPLETED ==========")
