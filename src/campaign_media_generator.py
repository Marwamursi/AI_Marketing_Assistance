
import json
import re
from pathlib import Path

import pandas as pd

from src.media_generator import generate_ad_image


PROJECT_ROOT = Path(__file__).resolve().parent.parent

CAMPAIGNS_FILE = PROJECT_ROOT / "outputs" / "campaign_plan.json"
PRODUCTS_FILE = PROJECT_ROOT / "outputs" / "segment_product_recommendations.csv"
OUTPUT_FILE = PROJECT_ROOT / "outputs" / "campaign_media_results.csv"
MEDIA_DIR = PROJECT_ROOT / "outputs" / "campaign_media"


def create_image_prompt(campaign, product):
    """Create a product-focused advertising prompt."""

    return f"""
Create a professional e-commerce advertising image.

Product: {product['Description']}
Campaign: {campaign['title']}
Campaign concept: {campaign['concept']}
Target audience: {campaign['segment']}
Campaign objective: {campaign['objective']}
Marketing channel: {campaign['channel']}

Visual direction:
- Present the product as the main subject.
- Use a premium commercial photography style.
- Create a visual atmosphere appropriate for the target audience.
- Use realistic lighting and a clean, attractive composition.
- Make the image suitable for a marketing campaign.
- Do not invent product features or change the product's identity.
- Do not add text, logos, prices, discounts, or promotional claims.
- Square composition.
"""


def safe_filename(value):
    """Convert a campaign title into a safe filename."""

    value = re.sub(r"[^a-zA-Z0-9_-]+", "_", str(value))
    return value.strip("_").lower()


def generate_campaign_media(campaign_id="C01", skip_existing=True):
    """Generate campaign media and optionally skip existing images."""

    MEDIA_DIR.mkdir(parents=True, exist_ok=True)

    # Load campaign data
    with open(CAMPAIGNS_FILE, "r", encoding="utf-8") as file:
        campaigns = json.load(file)

    # Load product recommendations
    products = pd.read_csv(PRODUCTS_FILE)

    # Find requested campaign
    campaign = next(
        (item for item in campaigns if item["campaign_id"] == campaign_id),
        None,
    )

    if campaign is None:
        raise ValueError(f"Campaign not found: {campaign_id}")

    # Build expected image filename
    filename = (
        f"{campaign_id}_{safe_filename(campaign['title'])}.webp"
    )

    image_path = MEDIA_DIR / filename

    # Skip generation if the image already exists
    if skip_existing and image_path.exists():
        print(f"Image already exists for {campaign_id}. Skipping generation.")

        return {
            "campaign_id": campaign["campaign_id"],
            "campaign_title": campaign["title"],
            "image_path": image_path.relative_to(PROJECT_ROOT).as_posix(),
            "generation_status": "already_exists",
        }

    # Find recommended products for the campaign segment
    segment_products = products[
        products["Segment"] == campaign["segment"]
    ].sort_values("Marketing_Score", ascending=False)

    if segment_products.empty:
        raise ValueError(
            f"No recommended products found for {campaign['segment']}"
        )

    # Select the highest-ranked product
    product = segment_products.iloc[0]

    # Create image prompt
    prompt = create_image_prompt(campaign, product)

    # Generate image using Replicate
    generated_path = generate_ad_image(
        prompt=prompt,
        filename=filename,
    )

    # Prepare result
    result = {
        "campaign_id": campaign["campaign_id"],
        "campaign_title": campaign["title"],
        "segment": campaign["segment"],
        "product_code": str(product["StockCode"]),
        "product_name": product["Description"],
        "marketing_score": float(product["Marketing_Score"]),
        "image_path": Path(generated_path).resolve().relative_to(PROJECT_ROOT).as_posix(),
        "generation_status": "success",
        "image_prompt": prompt,
        "image_note": "AI-generated concept image; verify product accuracy before publication.",
    }

    # Save or update campaign media results
    result_df = pd.DataFrame([result])

    if OUTPUT_FILE.exists():
        existing = pd.read_csv(OUTPUT_FILE)

        existing = existing[
            existing["campaign_id"] != campaign_id
        ]

        result_df = pd.concat(
            [existing, result_df],
            ignore_index=True,
        )

    result_df.to_csv(OUTPUT_FILE, index=False)

    return result


if __name__ == "__main__":

    result = generate_campaign_media(
        campaign_id="C01",
        skip_existing=True,
    )

    print("\nCampaign media process completed!")
    print("Campaign:", result["campaign_title"])
    print("Status:", result["generation_status"])
    print("Image:", result["image_path"])
    print("Results saved to:", OUTPUT_FILE)
