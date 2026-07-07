from dataclasses import dataclass
from typing import Protocol


@dataclass
class OCRResult:
    text: str
    confidence: float = 0.85


class OCREngine(Protocol):
    def extract_text(self, image) -> OCRResult:
        ...


class MockOCREngine:
    def extract_text(self, image) -> OCRResult:
        return OCRResult(
            text="WINMART\nNgay: 04/07/2026\nTong cong: 185.000 VND",
            confidence=0.87,
        )
