from src.media_generator import generate_ad_image

prompt = """
Create a professional e-commerce advertising image for
a Regency Cake Stand 3 Tier.
Elegant white three-tier cake stand displayed in a bright,
minimal luxury kitchen, beautifully arranged cakes,
soft natural lighting, premium product photography.
No text, no logos, square composition.
"""

try:
    result = generate_ad_image(
        prompt=prompt,
        filename="regency_cake_stand_test.webp"
    )
    print("Image generated successfully!")
    print("Saved to:", result)

except Exception as error:
    print("Image generation failed:", error)
