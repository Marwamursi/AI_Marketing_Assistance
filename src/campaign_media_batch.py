
from src.campaign_media_generator import generate_campaign_media


CAMPAIGN_IDS = [
    "C03",
    "C04",
    "C05",
    "C06",
    "C07",
    "C08",
    "C09",
    "C10",
]


def run_batch():
    results = []

    print("\nStarting campaign media batch generation...")
    print(f"Total campaigns: {len(CAMPAIGN_IDS)}\n")

    for campaign_id in CAMPAIGN_IDS:
        print("=" * 60)
        print(f"Processing campaign: {campaign_id}")

        try:
            result = generate_campaign_media(
                campaign_id=campaign_id,
                skip_existing=True,
            )

            results.append(result)

            print("Status:", result["generation_status"])
            print("Campaign:", result["campaign_title"])

            if result["generation_status"] == "success":
                print("Image:", result["image_path"])

        except Exception as error:
            print("Generation failed:", str(error))

            results.append({
                "campaign_id": campaign_id,
                "generation_status": "failed",
                "error": str(error),
            })

    successful = sum(
        1 for item in results
        if item["generation_status"] in ("success", "already_exists")
    )

    failed = sum(
        1 for item in results
        if item["generation_status"] == "failed"
    )

    print("\n" + "=" * 60)
    print("BATCH GENERATION SUMMARY")
    print("=" * 60)
    print("Total campaigns:", len(results))
    print("Successful or already existing:", successful)
    print("Failed:", failed)


if __name__ == "__main__":
    run_batch()
