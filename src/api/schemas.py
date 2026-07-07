from pydantic import BaseModel, Field


class Confidence(BaseModel):
    ocr: float = Field(ge=0.0, le=1.0)
    extraction: float = Field(ge=0.0, le=1.0)


class ReceiptResponse(BaseModel):
    document_type: str = "receipt"
    merchant: str | None = None
    date: str | None = None
    total_amount: int | None = None
    currency: str | None = None
    raw_text: str
    confidence: Confidence
    warnings: list[str] = Field(default_factory=list)


class ErrorDetail(BaseModel):
    code: str
    message: str


class ErrorResponse(BaseModel):
    error: ErrorDetail
