from fastapi.testclient import TestClient

from src.api.main import app

client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_predict_with_mock_ocr(sample_png_bytes: bytes) -> None:
    response = client.post(
        "/predict",
        files={"file": ("receipt.png", sample_png_bytes, "image/png")},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["document_type"] == "receipt"
    assert payload["merchant"] == "WINMART"
    assert payload["date"] == "2026-07-04"
    assert payload["total_amount"] == 185000
    assert payload["currency"] == "VND"
    assert "raw_text" in payload


def test_predict_rejects_invalid_extension() -> None:
    response = client.post(
        "/predict",
        files={"file": ("receipt.txt", b"not an image", "text/plain")},
    )

    assert response.status_code == 415
    assert response.json()["error"]["code"] == "UNSUPPORTED_FILE_TYPE"
