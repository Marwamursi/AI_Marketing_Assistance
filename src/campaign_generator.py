
import pandas as pd
import json
import urllib.request
import urllib.error

print("========== AI CAMPAIGN GENERATOR ==========")

print("\nLoading verified customer segments...")

segments = pd.read_csv("outputs/segment_summary.csv")

segment_info = {
    0: {
        "name": "High Value Customers",
        "behavior": "Customers who purchased recently, purchase frequently, and spend the most.",
        "strategy": "VIP loyalty, exclusive rewards, early access, and premium experiences."
    },
    1: {
        "name": "At-Risk Customers",
        "behavior": "Customers who have not purchased for a long time, purchase rarely, and spend little.",
        "strategy": "Customer reactivation, personalized win-back offers, and feedback requests."
    },
    2: {
        "name": "Recent Customers",
        "behavior": "Customers who purchased recently but have relatively low purchase frequency and spending.",
        "strategy": "Encourage second purchases, product recommendations, and onboarding offers."
    },
    3: {
        "name": "Regular Customers",
        "behavior": "Customers with moderate recency, purchase frequency, and spending.",
        "strategy": "Cross-selling, upselling, and personalized product bundles."
    }
}

verified_segments = []

for _, row in segments.iterrows():
    cluster_id = int(row["Cluster"])
    info = segment_info[cluster_id]

    verified_segments.append({
        "segment": info["name"],
        "customer_count": int(row["Customer_Count"]),
        "average_days_since_last_purchase": round(float(row["Recency"]), 2),
        "average_purchase_frequency": round(float(row["Frequency"]), 2),
        "average_total_spending": round(float(row["Monetary"]), 2),
        "behavior": info["behavior"],
        "recommended_strategy": info["strategy"]
    })

print("\nVerified segment data:")
print(json.dumps(verified_segments, indent=2))

prompt = f"""
You are a professional AI marketing strategist.

Create exactly 10 creative and DISTINCT marketing campaign ideas.

Use ONLY these verified customer segment facts:
{json.dumps(verified_segments, indent=2)}

IMPORTANT DATA RULES:
- Recency means average days since the last purchase.
- Lower recency means a more recent purchase.
- Higher frequency means more purchases.
- Higher monetary value means more customer spending.
- Never change, reinterpret, or invent the provided statistics.
- High Value Customers are recently active, frequent buyers, and high spenders.
- At-Risk Customers have the highest recency and lowest purchase frequency.
- Recent Customers purchased recently but have lower frequency and spending.
- Regular Customers show moderate purchasing behavior.

CAMPAIGN REQUIREMENTS:
- Generate exactly 10 campaigns.
- Include all four customer segments.
- Every campaign must have a different central idea and marketing action.
- Do not repeat the same discount, loyalty offer, or reminder idea.
- Use different marketing channels and creative approaches.
- Make campaigns realistic for an online retail business.

For each campaign provide:
1. Campaign Number
2. Campaign Name
3. Target Segment
4. Customer Behavior Insight
5. Marketing Objective
6. Communication Channel
7. Recommended Action
8. Expected Business Benefit

Return only the 10 numbered campaigns.
"""

payload = {
    "model": "llama3.2:3b",
    "prompt": prompt,
    "stream": False,
    "options": {
        "temperature": 0.9,
        "num_predict": 2500
    }
}

print("\nConnecting to Ollama...")

try:
    request = urllib.request.Request(
        "http://localhost:11434/api/generate",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )

    with urllib.request.urlopen(request, timeout=180) as response:
        result = json.loads(response.read().decode("utf-8"))

    campaign_text = result.get("response", "").strip()

    if not campaign_text:
        raise ValueError("The AI returned an empty response.")

    with open("outputs/ai_campaign_ideas.txt", "w", encoding="utf-8") as file:
        file.write("AI-GENERATED MARKETING CAMPAIGNS\n\n")
        file.write(campaign_text)

    print("\n========== AI CAMPAIGN IDEAS ==========\n")
    print(campaign_text)
    print("\nCampaign ideas saved successfully!")
    print("Output: outputs/ai_campaign_ideas.txt")

except urllib.error.URLError as error:
    print("\nCould not connect to Ollama.")
    print("Make sure Ollama is running.")
    print("Details:", error)

except Exception as error:
    print("\nAn error occurred:", error)

print("\n========== COMPLETED ==========")