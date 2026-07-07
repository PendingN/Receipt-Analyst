from src.extraction.receipt_extractor import ReceiptExtractor, extract_receipt_fields


def test_extracts_total_from_dot_vnd_suffix() -> None:
    result = extract_receipt_fields("WinMart\nTong cong: 185.000d")

    assert result["merchant"] == "WinMart"
    assert result["total_amount"] == 185000
    assert result["currency"] == "VND"
    assert result["raw_text"] == "WinMart\nTong cong: 185.000d"


def test_extracts_total_from_comma_vnd_suffix() -> None:
    result = extract_receipt_fields("Cua hang A\nThanh toan: 185,000 VND")

    assert result["merchant"] == "Cua hang A"
    assert result["total_amount"] == 185000
    assert result["currency"] == "VND"


def test_extracts_total_from_plain_total_line() -> None:
    result = extract_receipt_fields("TOTAL 185000")

    assert result["total_amount"] == 185000
    assert result["currency"] == "VND"
    assert "missing_merchant" in result["warnings"]


def test_extracts_vietnamese_date_as_iso_date() -> None:
    result = extract_receipt_fields("WinMart\nNgay: 04/07/2026\nTong cong: 185.000d")

    assert result["date"] == "2026-07-04"


def test_missing_fields_do_not_crash() -> None:
    result = ReceiptExtractor().extract("")

    assert result["merchant"] is None
    assert result["date"] is None
    assert result["total_amount"] is None
    assert result["currency"] is None
    assert result["raw_text"] == ""
    assert result["confidence"]["extraction"] == 0
    assert set(result["warnings"]) == {
        "missing_merchant",
        "missing_date",
        "missing_total_amount",
        "missing_currency",
    }
