import os
import requests
from dotenv import load_dotenv

load_dotenv()

token = os.getenv("REPLICATE_API_TOKEN")

response = requests.post(
    "https://api.replicate.com/v1/models/black-forest-labs/flux-schnell/predictions",
    headers={
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Prefer": "wait"
    },
    json={
        "input": {
            "prompt": "Professional product photography of an elegant three-tier white cake stand in a bright luxury kitchen.",
            "num_outputs": 1
        }
    },
    timeout=180
)

print("HTTP Status:", response.status_code)

data = response.json()
print("Prediction status:", data.get("status"))
print("Error:", data.get("error"))

if response.ok:
    print("Image generated:", bool(data.get("output")))
