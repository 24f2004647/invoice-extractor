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
    # -------------------------
# Amount
# -------------------------

amount = None

# Strong signals first
patterns = [
    r"total\s+due\s*[:=]?\s*(?:USD|EUR|GBP)?\s*\$?\s*([0-9]+(?:\.[0-9]{1,2})?)",
    r"amount\s+due\s*[:=]?\s*(?:USD|EUR|GBP)?\s*\$?\s*([0-9]+(?:\.[0-9]{1,2})?)",
    r"invoice\s+total\s*[:=]?\s*(?:USD|EUR|GBP)?\s*\$?\s*([0-9]+(?:\.[0-9]{1,2})?)",
    r"balance\s+due\s*[:=]?\s*(?:USD|EUR|GBP)?\s*\$?\s*([0-9]+(?:\.[0-9]{1,2})?)",
    r"grand\s+total\s*[:=]?\s*(?:USD|EUR|GBP)?\s*\$?\s*([0-9]+(?:\.[0-9]{1,2})?)",

    # Currency after amount
    r"([0-9]+(?:\.[0-9]{1,2})?)\s*(USD|EUR|GBP)",
]

for p in patterns:
    m = re.search(p, text, re.IGNORECASE)
    if m:
        amount = float(m.group(1))
        break

# Fallback
if amount is None:

    # Find all decimal amounts
    decimals = re.findall(
        r"\b([0-9]+\.[0-9]{1,2})\b",
        text
    )

    if decimals:
        # Invoice totals are usually the largest decimal value
        amount = max(float(x) for x in decimals)

    else:
        amount = 0.0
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
