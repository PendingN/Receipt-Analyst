from src.pipeline.pipeline import ReceiptPipeline


def test_pipeline_runs_with_mock_ocr(sample_png_bytes: bytes) -> None:
    result = ReceiptPipeline().process(sample_png_bytes, "receipt.png", "image/png")

    assert result.merchant == "WINMART"
    assert result.date == "2026-07-04"
    assert result.total_amount == 185000
    assert result.currency == "VND"
    assert result.confidence.ocr > 0


def test_pipeline_rejects_corrupted_image() -> None:
    pipeline = ReceiptPipeline()

    try:
        pipeline.process(b"not image bytes", "receipt.png", "image/png")
    except Exception as exc:
        assert getattr(exc, "code", None) == "INVALID_IMAGE"
    else:
        raise AssertionError("Expected INVALID_IMAGE error")
