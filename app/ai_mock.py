import os
from typing import Dict
from .schemas import GarmentAttributes

KEYWORDS: Dict[str, Dict[str, str]] = {
    "dress": {"garment_type": "dress", "style": "feminine", "occasion": "casual"},
    "jacket": {"garment_type": "jacket", "style": "outerwear", "occasion": "streetwear"},
    "shirt": {"garment_type": "shirt", "style": "smart casual", "occasion": "daywear"},
    "denim": {"material": "denim", "trend_notes": "denim-led styling"},
    "silk": {"material": "silk", "trend_notes": "luxury fabric emphasis"},
    "floral": {"pattern": "floral"},
    "striped": {"pattern": "striped"},
    "red": {"color_palette": "red"},
    "blue": {"color_palette": "blue"},
    "black": {"color_palette": "black"},
}

DEFAULT_VALUES = {
    "description": "AI-generated fashion metadata from fallback classifier.",
    "garment_type": "unknown",
    "style": "unknown",
    "material": "unknown",
    "color_palette": "unknown",
    "pattern": "unknown",
    "season": "summer",
    "occasion": "casual",
    "consumer_profile": "womenswear",
    "trend_notes": "",
    "continent": "Asia",
    "country": "India",
    "city": "Mumbai",
    "year": "2026",
    "month": "April",
}


def classify_image(filename: str) -> GarmentAttributes:
    name = os.path.basename(filename).lower()

    data = DEFAULT_VALUES.copy()

    # Keyword-based enrichment
    for key, values in KEYWORDS.items():
        if key in name:
            data.update(values)

    # Ensure description always reflects filename
    data["description"] = f"Fallback classification for {name}"

    return GarmentAttributes(**data)


def parse_model_output(raw: dict) -> GarmentAttributes:
    data = DEFAULT_VALUES.copy()

    # Safely merge only known keys
    for key in data.keys():
        if key in raw and raw[key] is not None:
            data[key] = str(raw[key])

    return GarmentAttributes(**data)