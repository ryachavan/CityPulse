"""
Google Generative AI (Gemini) powered complaint classification (text and multimodal).
"""

import os
import google.generativeai as genai
from pathlib import Path

CATEGORIES = ["Pothole", "Garbage", "Streetlight", "Waterlogging", "Water Supply", "Other"]
_CATEGORY_LIST = ", ".join(CATEGORIES)

_SYSTEM_PROMPT = (
    "You are a civic complaint classifier. "
    f"Classify the complaint into exactly ONE of these categories: {_CATEGORY_LIST}. "
    "Respond with ONLY the category name — no explanation, no punctuation."
)


def _get_client():
    """Ensure the Gemini client is configured."""
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("GOOGLE_API_KEY is not set in the environment.")
    genai.configure(api_key=api_key)
    return genai.GenerativeModel('gemini-1.5-flash')


def _sanitize_category(raw: str) -> str:
    """Map model output to an allowed category (case-insensitive), fallback to Other."""
    cleaned = raw.strip().title()
    if cleaned in CATEGORIES:
        return cleaned
    # Fuzzy match: check if any category is a substring
    for cat in CATEGORIES:
        if cat.lower() in raw.lower():
            return cat
    return "Other"


def classify_text(text: str) -> str:
    """Classify a text-only complaint using Gemini."""
    model = _get_client()
    prompt = f"{_SYSTEM_PROMPT}\n\nComplaint: {text}"
    response = model.generate_content(prompt)
    return _sanitize_category(response.text)


def classify_with_image(text: str, image_path: str) -> str:
    """Classify a complaint using both text and an uploaded image (multimodal)."""
    img_path = Path(image_path)
    if not img_path.exists():
        # Fall back to text-only if image missing
        return classify_text(text)

    model = _get_client()
    prompt_text = text or "Classify this image of a civic complaint."
    
    with open(img_path, "rb") as f:
        image_data = f.read()
    
    # Use PIL to load image for Gemini
    from PIL import Image
    from io import BytesIO
    img = Image.open(BytesIO(image_data))
    
    prompt = f"{_SYSTEM_PROMPT}\n\nComplaint: {prompt_text}"
    response = model.generate_content([prompt, img])
    return _sanitize_category(response.text)

