import base64
import json
import os
import logging
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from openai import OpenAI
from .schemas import GarmentAttributes

load_dotenv()

# ------------------- Logging -------------------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ------------------- Config -------------------
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
OPENAI_TIMEOUT = int(os.getenv("OPENAI_TIMEOUT", "20"))
MAX_RETRIES = int(os.getenv("OPENAI_MAX_RETRIES", "3"))

PROMPT = """
You are a fashion analysis assistant.
Analyze the garment image and return ONLY valid JSON with these exact fields:
{
  "description": "...",
  "garment_type": "...",
  "style": "...",
  "material": "...",
  "color_palette": "...",
  "pattern": "...",
  "season": "...",
  "occasion": "...",
  "consumer_profile": "...",
  "trend_notes": "...",
  "continent": "...",
  "country": "...",
  "city": "...",
  "year": "...",
  "month": "..."
}
Rules:
- Always return valid JSON
- No markdown
- No explanation
- If unknown, return "unknown"
"""

# ------------------- Client -------------------
def _client() -> OpenAI:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is missing.")
    return OpenAI(api_key=api_key, timeout=OPENAI_TIMEOUT)

# ------------------- Utils -------------------
def _image_to_data_url(image_path: Path) -> str:
    suffix = image_path.suffix.lower().replace(".", "")
    mime = "jpeg" if suffix in {"jpg", "jpeg"} else suffix

    try:
        encoded = base64.b64encode(image_path.read_bytes()).decode("utf-8")
        return f"data:image/{mime};base64,{encoded}"
    except Exception as e:
        logger.error(f"Image encoding failed: {e}")
        raise

# ------------------- Safe JSON Parse -------------------
def _safe_parse(content: str) -> dict:
    try:
        return json.loads(content)
    except json.JSONDecodeError as e:
        logger.error(f"JSON parsing failed: {e}")
        raise RuntimeError("Invalid JSON returned from model")

# ------------------- Main Function -------------------
def classify_image_with_openai(image_path: str) -> GarmentAttributes:
    path = Path(image_path)

    if not path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")

    data_url = _image_to_data_url(path)
    client = _client()

    last_error: Optional[Exception] = None

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            logger.info(f"OpenAI classification attempt {attempt}")

            response = client.chat.completions.create(
                model=OPENAI_MODEL,
                temperature=0,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": "You extract structured fashion metadata from images."},
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": PROMPT},
                            {"type": "image_url", "image_url": {"url": data_url}},
                        ],
                    },
                ],
            )

            content = response.choices[0].message.content
            data = _safe_parse(content)

            return GarmentAttributes(**data)

        except Exception as e:
            logger.warning(f"Attempt {attempt} failed: {e}")
            last_error = e

    logger.error("All OpenAI attempts failed")
    raise RuntimeError(f"OpenAI classification failed after retries: {last_error}")