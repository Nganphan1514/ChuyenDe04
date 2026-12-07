"""Parser for Vietnamese Citizen ID (CCCD) QR Code strings.

Standard format:
    SoCCCD|SoCMND|HoTen|NgaySinh(DDMMYYYY)|GioiTinh|DiaChi[|NgayCap(DDMMYYYY)]
Example:
    079200012345|272123456|NGUYEN VAN AN|15051995|Nam|Quan 1, TP HCM|10012022
"""
from datetime import date, datetime
import re
import unicodedata
from typing import Optional

from fastapi import HTTPException, status

from backend.app.schemas.driver import CccdQrParseResponse


def _strip_vietnamese_accents(text: str) -> str:
    text = text.replace("đ", "d").replace("Đ", "D")
    normalized = unicodedata.normalize("NFD", text)
    return "".join(ch for ch in normalized if unicodedata.category(ch) != "Mn")


def _parse_ddmmyyyy(raw: str, field_name: str) -> date:
    cleaned = raw.strip()
    if not re.fullmatch(r"\d{8}", cleaned):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid {field_name} format in CCCD QR (expected DDMMYYYY)",
        )
    try:
        return datetime.strptime(cleaned, "%d%m%Y").date()
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid calendar date for {field_name} in CCCD QR",
        ) from exc


def suggest_username_from_name(full_name: str, cccd_number: str) -> str:
    ascii_name = _strip_vietnamese_accents(full_name).lower()
    slug = re.sub(r"[^a-z0-9]+", "", ascii_name)
    if len(slug) < 3:
        slug = f"driver{cccd_number[-4:]}"
    return slug[:32]


def parse_vietnam_cccd_qr(raw_text: str) -> CccdQrParseResponse:
    """Parse and validate a Vietnamese CCCD QR payload."""
    parts = [part.strip() for part in raw_text.strip().split("|")]
    if len(parts) < 6:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Invalid Vietnamese CCCD QR format: expected at least 6 '|'-separated fields",
        )

    cccd_number = parts[0]
    if not re.fullmatch(r"\d{12}", cccd_number):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Invalid CCCD number: must contain exactly 12 digits",
        )

    old_cmnd = parts[1] or None
    full_name = parts[2]
    if len(full_name) < 2:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Missing or invalid full name in CCCD QR",
        )

    dob = _parse_ddmmyyyy(parts[3], "date_of_birth")
    gender = parts[4] or "Khác"
    address = parts[5]

    issue_date: Optional[date] = None
    if len(parts) >= 7 and parts[6]:
        issue_date = _parse_ddmmyyyy(parts[6], "issue_date")

    return CccdQrParseResponse(
        cccd_number=cccd_number,
        old_cmnd_number=old_cmnd,
        full_name=full_name,
        date_of_birth=dob,
        gender=gender,
        address=address,
        issue_date=issue_date,
        suggested_username=suggest_username_from_name(full_name, cccd_number),
    )
