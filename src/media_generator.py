
import os
import time
from pathlib import Path

import requests
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

MODEL_URL = (
    "https://api.replicate.com/v1/models/"
    "black-forest-labs/flux-schnell/predictions"
)

OUTPUT_DIR = PROJECT_ROOT / "outputs" / "campaign_media"


def generate_ad_image(
    prompt: str,
    filename: str = "campaign_ad.webp",
) -> str:
    """Generate an advertising image using Replicate HTTP API."""

    token = os.getenv("REPLICATE_API_TOKEN")
    if not token:
        raise RuntimeError("REPLICATE_API_TOKEN was not found in .env")

    if not prompt or not prompt.strip():
        raise ValueError("Image prompt cannot be empty")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    safe_filename = Path(filename).name
    if not safe_filename.lower().endswith(".webp"):
        safe_filename += ".webp"

    output_path = OUTPUT_DIR / safe_filename

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Prefer": "wait",
    }

    response = requests.post(
        MODEL_URL,
        headers=headers,
        json={
            "input": {
                "prompt": prompt,
                "num_outputs": 1,
            }
        },
        timeout=180,
    )

    response.raise_for_status()
    prediction = response.json()

    prediction_id = prediction.get("id")
    status = prediction.get("status")

    while status in ("starting", "processing"):
        time.sleep(2)

        status_response = requests.get(
            f"https://api.replicate.com/v1/predictions/{prediction_id}",
            headers={"Authorization": f"Bearer {token}"},
            timeout=30,
        )
        status_response.raise_for_status()

        prediction = status_response.json()
        status = prediction.get("status")

    if status != "succeeded":
        raise RuntimeError(
            f"Image generation failed: {prediction.get('error')}"
        )

    output = prediction.get("output")

    if not output:
        raise RuntimeError("The model returned no image URL")

    image_url = output[0] if isinstance(output, list) else output

    image_response = requests.get(image_url, timeout=60)
    image_response.raise_for_status()

    output_path.write_bytes(image_response.content)

    return str(output_path)