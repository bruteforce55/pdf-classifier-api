import io
import re
import pdfplumber
from datetime import datetime

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract raw text from PDF bytes."""
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        text = ""
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text

def classify_document(text: str) -> str:
    t = text.lower()
    if "capital call" in t:
        return "Capital Call Notice"
    if "distribution" in t and "distribution notice" in t or "distribution of" in t:
        return "Distribution Notice"
    if "valuation report" in t or "business valuation" in t:
        return "Valuation Report"
    quarterly_indicators = [
        "quarterly letter",
        "quarterly update",
        "dear shareholders",
        "revenue growth",
        "operating income",
        "net income",
        "cash flow",
        "quarter ended",
        "q1", "q2", "q3", "q4"
    ]
    if any(phrase in t for phrase in quarterly_indicators) or re.search(r"q[1-4]\s+\d{4}", t):
        return "Quarterly Update"

    return "Unknown"

def normalize_date(raw):
    for fmt in ("%B %d, %Y", "%d/%m/%Y", "%Y-%m-%d", "%m/%d/%Y"):
        try:
            return datetime.strptime(raw, fmt).date()
        except Exception:
            continue
    return raw

def extract_fields(text: str, doc_type: str) -> dict:
    fields = {}

    if doc_type == "Capital Call Notice":
        # Investor ID
        if m := re.search(r"Investor ID[:\s]+(\d+)", text, re.IGNORECASE):
            fields["lp_id"] = m.group(1)

        # Fund name (first line if it contains "Fund")
        first_line = text.splitlines()[0].strip()
        if "Fund" in first_line:
            fields["fund_id"] = first_line

        # Call Date
        if m := re.search(r"due.*on\s+([A-Za-z]+\s+\d{1,2},\s+\d{4})", text, re.IGNORECASE):
            fields["call_date"] = normalize_date(m.group(1))

        # Amount + Currency
        if m := re.search(r"([A-Z]{3})\s*\$([\d,]+(?:\.\d{1,2})?)", text):
            fields["currency"] = m.group(1)
            fields["call_amount"] = float(m.group(2).replace(",", ""))

    elif doc_type == "Distribution Notice":
        # Record Date
        if m := re.search(r"Record Date.*?(\d{1,2}\s+[A-Za-z]+\s+\d{4})", text, re.IGNORECASE):
            fields["record_date"] = normalize_date(m.group(1))

        # Payment Date
        if m := re.search(r"Payment of Distribution.*?(\d{1,2}\s+[A-Za-z]+\s+\d{4})", text, re.IGNORECASE):
            fields["distribution_date"] = normalize_date(m.group(1))

        # Total distribution per unit
        if m := re.search(r"distribution of\s+([\d.]+)\s+cents", text, re.IGNORECASE):
            fields["distribution_amount"] = float(m.group(1))

        # Breakdown
        if m := re.search(r"taxable income distribution of\s+([\d.]+)\s+cents", text, re.IGNORECASE):
            fields["taxable_income"] = float(m.group(1))
        if m := re.search(r"tax-exempt income distribution of\s+([\d.]+)\s+cents", text, re.IGNORECASE):
            fields["tax_exempt_income"] = float(m.group(1))
        if m := re.search(r"capital distribution of\s+([\d.]+)\s+cents", text, re.IGNORECASE):
            fields["capital_distribution"] = float(m.group(1))

    elif doc_type == "Valuation Report":
        # Company being valued
        if m := re.search(r"Business Valuation Report\s+([\w\s,&.-]+)", text, re.IGNORECASE):
            fields["company"] = m.group(1).strip()

        # Valuation
        if m := re.search(r"(USD|CAD|SGD|EUR|GBP)\s*\$?([\d,]+(?:\.\d{1,2})?)", text):
            fields["currency"] = m.group(1)
            fields["valuation"] = float(m.group(2).replace(",", ""))

    elif doc_type == "Quarterly Update":
        # Quarter
        if m := re.search(r"(Q[1-4]\s+\d{4})", text, re.IGNORECASE):
            fields["quarter"] = m.group(1).upper()

        # Simple summary snippet
        fields["summary"] = text[:300] + "..." if len(text) > 300 else text

    return fields
