from typing import Annotated

from fastapi import APIRouter, File, UploadFile

from src.api.schemas import ReceiptResponse
from src.pipeline.pipeline import ReceiptPipeline

router = APIRouter()


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/predict", response_model=ReceiptResponse)
async def predict(file: Annotated[UploadFile, File()]) -> ReceiptResponse:
    data = await file.read()
    pipeline = ReceiptPipeline()
    return pipeline.process(data, file.filename, file.content_type)
