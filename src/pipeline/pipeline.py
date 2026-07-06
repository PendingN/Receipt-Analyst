from src.api.schemas import Confidence, ReceiptResponse
from src.core.config import Settings, get_settings
from src.extraction.receipt_extractor import extract_receipt
from src.models.ocr import MockOCREngine, OCREngine
from src.pipeline.preprocessing import preprocess_image
from src.utils.image_io import decode_image, validate_upload


class ReceiptPipeline:
    def __init__(
        self,
        ocr_engine: OCREngine | None = None,
        settings: Settings | None = None,
    ) -> None:
        self.ocr_engine = ocr_engine or MockOCREngine()
        self.settings = settings or get_settings()

    def process(
        self,
        data: bytes,
        filename: str | None,
        content_type: str | None,
    ) -> ReceiptResponse:
        validate_upload(filename, content_type, data, self.settings)

        image = decode_image(data)
        processed_image = preprocess_image(
            image,
            max_dimension=self.settings.max_image_dimension,
            apply_threshold=self.settings.apply_threshold,
        )
        ocr_result = self.ocr_engine.extract_text(processed_image)
        extraction = extract_receipt(ocr_result.text)

        warnings = list(extraction.warnings)

        return ReceiptResponse(
            merchant=extraction.merchant,
            date=extraction.date,
            total_amount=extraction.total_amount,
            currency=extraction.currency,
            raw_text=ocr_result.text,
            confidence=Confidence(ocr=ocr_result.confidence, extraction=extraction.confidence),
            warnings=warnings,
        )
