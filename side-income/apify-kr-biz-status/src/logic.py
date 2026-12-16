"""Pure helpers: Korean business registration number (BRN) normalisation,
checksum validation, and mapping of NTS status API fields to English."""
import re

WEIGHTS = (1, 3, 7, 1, 3, 7, 1, 3, 5)

STATUS = {"01": "active", "02": "suspended", "03": "closed"}
TAX_TYPE = {
    "01": "vat_general",
    "02": "vat_simplified",
    "03": "vat_special",
    "04": "vat_exempt",
    "05": "nonprofit_no_business",
    "06": "unique_number_organization",
    "07": "vat_simplified_invoice_issuer",
}
NOT_REGISTERED_MARK = "등록되지 않은"


def normalize(raw) -> str:
    """Keep digits only (accepts '123-45-67890', ' 1234567890 ', ints)."""
    return re.sub(r"\D", "", str(raw))


def checksum_ok(brn: str) -> bool:
    """Official 10-digit BRN check digit rule."""
    if len(brn) != 10 or not brn.isdigit():
        return False
    d = [int(c) for c in brn]
    s = sum(a * b for a, b in zip(d[:9], WEIGHTS))
    s += (d[8] * 5) // 10
    return (10 - s % 10) % 10 == d[9]


def fmt_date(s):
    s = (s or "").strip()
    return f"{s[:4]}-{s[4:6]}-{s[6:8]}" if len(s) == 8 and s.isdigit() else None


def map_record(r: dict, input_value) -> dict:
    """Map one NTS 'status' response row to an English record."""
    tax_text = r.get("tax_type") or ""
    registered = NOT_REGISTERED_MARK not in tax_text
    stt = r.get("b_stt_cd") or ""
    ttc = r.get("tax_type_cd") or ""
    return {
        "input": input_value,
        "businessNumber": r.get("b_no"),
        "formatted": _dash(r.get("b_no") or ""),
        "checksumValid": True,
        "registered": registered,
        "status": STATUS.get(stt, "unknown" if registered else "not_registered"),
        "statusCode": stt or None,
        "taxType": TAX_TYPE.get(ttc, None) if registered else None,
        "taxTypeCode": ttc or None,
        "closedDate": fmt_date(r.get("end_dt")),
        "taxTypeChangeDate": fmt_date(r.get("tax_type_change_dt")),
        "invoiceApplyDate": fmt_date(r.get("invoice_apply_dt")),
        "previousTaxTypeCode": r.get("rbf_tax_type_cd") or None,
        "statusKo": r.get("b_stt") or None,
        "taxTypeKo": (tax_text or None) if registered else None,
        "message": None if registered else "This number is not registered with the National Tax Service." + (f" (NTS: {tax_text})" if tax_text else ""),
        "source": "National Tax Service (NTS) via data.go.kr",
    }


def invalid_record(input_value, digits: str) -> dict:
    return {
        "input": input_value,
        "businessNumber": digits or None,
        "formatted": _dash(digits) if len(digits) == 10 else None,
        "checksumValid": False,
        "registered": None,
        "status": "invalid_number",
        "statusCode": None, "taxType": None, "taxTypeCode": None,
        "closedDate": None, "taxTypeChangeDate": None, "invoiceApplyDate": None,
        "previousTaxTypeCode": None, "statusKo": None, "taxTypeKo": None,
        "message": "Check digit is invalid, so this is not a real business number. Not sent to the NTS and not charged.",
        "source": "local checksum (no API call)",
    }


def _dash(b: str) -> str:
    return f"{b[:3]}-{b[3:5]}-{b[5:]}" if len(b) == 10 else b


def chunks(seq, n=100):
    for i in range(0, len(seq), n):
        yield seq[i:i + n]
