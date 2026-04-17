from fastapi.testclient import TestClient
from app.main import app
from app.database import SessionLocal
from app.models import GarmentImage

client = TestClient(app)


def setup_module():
    db = SessionLocal()

    # Clean existing data
    db.query(GarmentImage).delete()

    # Insert test data
    db.add_all([
        GarmentImage(
            image_path="/uploads/a.jpg",
            designer="A",
            description="market dress",
            garment_type="dress",
            style="feminine",
            material="cotton",
            color_palette="red",
            pattern="floral",
            season="summer",
            occasion="casual",
            consumer_profile="womenswear",
            trend_notes="",
            continent="Asia",
            country="India",
            city="Delhi",
            year="2026",
            month="April"
        ),
        GarmentImage(
            image_path="/uploads/b.jpg",
            designer="B",
            description="city jacket",
            garment_type="jacket",
            style="outerwear",
            material="denim",
            color_palette="blue",
            pattern="solid",
            season="winter",
            occasion="streetwear",
            consumer_profile="menswear",
            trend_notes="",
            continent="Europe",
            country="France",
            city="Paris",
            year="2025",
            month="December"
        ),
    ])

    db.commit()
    db.close()


def test_filter_by_location_and_time():
    response = client.get("/api/v1/items?country=India&month=April")

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)
    assert len(data) == 1

    assert data[0]["country"] == "India"
    assert data[0]["month"] == "April"