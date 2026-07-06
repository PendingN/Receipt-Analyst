from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from datetime import date
from typing import Any

TOTAL_KEYWORDS = (
    "tong cong",
    "tong tien",
    "thanh toan",
    "total",
)

DATE_KEYWORDS = (
    "ngay",
    "date",
)

AMOUNT_PATTERN = re.compile(r"(?<!\d)(\d{1,3}(?:[.,]\d{3})+|\d{4,})(?!\d)")
DATE_PATTERN = re.compile(
    r"(?<!\d)(\d{1,2})[/-](\d{1,2})[/-](\d{2,4})(?!\d)|"
    r"(?<!\d)(\d{4})-(\d{1,2})-(\d{1,2})(?!\d)"
)


@dataclass(frozen=True)
class ReceiptExtraction:
    merchant: str | None
    date: str | None
    total_amount: int | None
    currency: str | None
    raw_text: str
    confidence: float
    warnings: list[str]


def _strip_accents(value: str) -> str:
    normalized = unicodedata.normalize("NFD", value)
    return "".join(char for char in normalized if unicodedata.category(char) != "Mn")


def _normalize_for_match(value: str) -> str:
    return _strip_accents(value).casefold()


def normalize_amount(value: str) -> int | None:
    digits = re.sub(r"\D", "", value)
    if not digits:
        return None
    return int(digits)


def normalize_date(value: str) -> str | None:
    match = DATE_PATTERN.search(value)
    if not match:
        return None

    try:
        if match.group(1) is not None:
            day = int(match.group(1))
            month = int(match.group(2))
            year = int(match.group(3))
            if year < 100:
                year += 2000
        else:
            year = int(match.group(4))
            month = int(match.group(5))
            day = int(match.group(6))
        return date(year, month, day).isoformat()
    except ValueError:
        return None


def _line_has_any(line: str, keywords: tuple[str, ...]) -> bool:
    normalized = _normalize_for_match(line)
    return any(keyword in normalized for keyword in keywords)


def _extract_currency(text: str, total_amount: int | None) -> str | None:
    normalized = _normalize_for_match(text)
    if re.search(r"\bvn[dđ]\b", normalized) or " vnd" in normalized:
        return "VND"
    if re.search(r"\d\s*[dđ]\b", normalized):
        return "VND"
    if total_amount is not None:
        return "VND"
    return None


def _extract_total_amount(lines: list[str]) -> int | None:
    keyword_lines = [line for line in lines if _line_has_any(line, TOTAL_KEYWORDS)]
    search_lines = keyword_lines or lines

    for line in search_lines:
        match = AMOUNT_PATTERN.search(line)
        if match:
            return normalize_amount(match.group(1))

    return None


def _extract_date(lines: list[str]) -> str | None:
    keyword_lines = [line for line in lines if _line_has_any(line, DATE_KEYWORDS)]
    search_lines = keyword_lines + [line for line in lines if line not in keyword_lines]

    for line in search_lines:
        parsed = normalize_date(line)
        if parsed is not None:
            return parsed

    return None


def _is_merchant_candidate(line: str) -> bool:
    if not line.strip():
        return False
    if _line_has_any(line, TOTAL_KEYWORDS + DATE_KEYWORDS):
        return False
    if normalize_date(line) is not None:
        return False
    if AMOUNT_PATTERN.search(line):
        return False
    return bool(re.search(r"[A-Za-z0-9À-ỹ]", line))


def _extract_merchant(lines: list[str]) -> str | None:
    for line in lines:
        cleaned = line.strip(" :-\t")
        if _is_merchant_candidate(cleaned):
            return cleaned
    return None


class ReceiptExtractor:
    def extract(self, raw_text: str | None, ocr_confidence: float | None = None) -> dict[str, Any]:
        text = raw_text or ""
        lines = [line.strip() for line in text.splitlines() if line.strip()]

        merchant = _extract_merchant(lines)
        extracted_date = _extract_date(lines)
        total_amount = _extract_total_amount(lines)
        currency = _extract_currency(text, total_amount)

        warnings = []
        if merchant is None:
            warnings.append("missing_merchant")
        if extracted_date is None:
            warnings.append("missing_date")
        if total_amount is None:
            warnings.append("missing_total_amount")
        if currency is None:
            warnings.append("missing_currency")

        extracted_fields = sum(
            value is not None for value in (merchant, extracted_date, total_amount, currency)
        )
        extraction_confidence = round(extracted_fields / 4, 2)

        return {
            "document_type": "receipt",
            "merchant": merchant,
            "date": extracted_date,
            "total_amount": total_amount,
            "currency": currency,
            "raw_text": text,
            "confidence": {
                "ocr": ocr_confidence,
                "extraction": extraction_confidence,
            },
            "warnings": warnings,
        }


def extract_receipt_fields(
    raw_text: str | None, ocr_confidence: float | None = None
) -> dict[str, Any]:
    return ReceiptExtractor().extract(raw_text, ocr_confidence=ocr_confidence)


def extract_receipt(raw_text: str | None) -> ReceiptExtraction:
    result = extract_receipt_fields(raw_text)
    return ReceiptExtraction(
        merchant=result["merchant"],
        date=result["date"],
        total_amount=result["total_amount"],
        currency=result["currency"],
        raw_text=result["raw_text"],
        confidence=result["confidence"]["extraction"],
        warnings=result["warnings"],
    )
