from app.ai_mock import parse_model_output


def test_parse_model_output_returns_expected_fields():
    raw_input = {
        "garment_type": "dress",
        "material": "silk"
    }

    parsed = parse_model_output(raw_input)

    # Validate fields are correctly mapped
    assert parsed.garment_type == "dress"
    assert parsed.material == "silk"

    # Validate defaults are filled
    assert parsed.description is not None
    assert parsed.style is not None
    assert parsed.occasion is not None

    # Ensure no crash on missing fields
    assert hasattr(parsed, "consumer_profile")
    assert hasattr(parsed, "color_palette")