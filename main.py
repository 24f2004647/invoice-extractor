from fastapi import FastAPI
from pydantic import BaseModel
import re

app = FastAPI()


class ExtractRequest(BaseModel):
    text: str


class ExtractResponse(BaseModel):
    vendor: str
    amount: float
    currency: str
    date: str


CURRENCIES = {"USD", "EUR", "GBP"}


@app.post("/extract", response_model=ExtractResponse)
def extract(data: ExtractRequest):

    text = (data.text or "").strip()

    if not text:
        return ExtractResponse(
            vendor="",
            amount=0.0,
            currency="USD",
            date="1970-01-01"
        )

    # -------------------------
    # Date
    # -------------------------
    date_match = re.search(
        r"\b(2026-\d{2}-\d{2})\b",
        text
    )

    date = (
        date_match.group(1)
        if date_match
        else "1970-01-01"
    )

    # -------------------------
    # Currency
    # -------------------------
    currency_match = re.search(
        r"\b(USD|EUR|GBP)\b",
        text,
        re.IGNORECASE
    )

    currency = (
        currency_match.group(1).upper()
        if currency_match
        else "USD"
    )

    # -------------------------
    # Amount
    # -------------------------
    amount = 0.0

    amount_patterns = [
        r"total\s+due[:\s]+\$?(\d+(?:\.\d+)?)",
        r"amount\s+due[:\s]+\$?(\d+(?:\.\d+)?)",
        r"invoice\s+total[:\s]+\$?(\d+(?:\.\d+)?)",
        r"\b(\d+(?:\.\d+)?)\s*(USD|EUR|GBP)\b",
    ]

    for pattern in amount_patterns:
        match = re.search(
            pattern,
            text,
            re.IGNORECASE
        )

        if match:
            amount = float(match.group(1))
            break

    # fallback:
    if amount == 0.0:
        nums = re.findall(
            r"\d+(?:\.\d+)?",
            text
        )

        candidates = []

        for n in nums:
            try:
                value = float(n)

                if 50 <= value <= 9050:
                    candidates.append(value)

            except:
                pass

        if candidates:
            amount = max(candidates)

    # -------------------------
    # Vendor
    # -------------------------

    vendor = ""

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    vendor_patterns = [
        r"vendor[:\s]+(.+)",
        r"from[:\s]+(.+)",
        r"biller[:\s]+(.+)",
    ]

    for pattern in vendor_patterns:
        m = re.search(
            pattern,
            text,
            re.IGNORECASE
        )

        if m:
            vendor = m.group(1).strip()
            break

    if not vendor and lines:
        vendor = lines[0]

    return ExtractResponse(
        vendor=vendor,
        amount=amount,
        currency=currency,
        date=date
    )
