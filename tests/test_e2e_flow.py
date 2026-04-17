from io import BytesIO
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_upload_classify_and_filter_flow():
    # Simulate image upload
    file_data = BytesIO(b"fake image data")

    response = client.post(
        "/upload",
        files={"file": ("red_dress_floral.jpg", file_data, "image/jpeg")},
        data={"designer": "Test Designer"},
        follow_redirects=False,
    )

    # Upload should redirect
    assert response.status_code == 303

    # Validate API response
    response = client.get("/api/v1/items?garment_type=dress")

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)
    assert len(data) >= 1

    # Ensure at least one item is correctly classified
    assert any(item["garment_type"] == "dress" for item in data)