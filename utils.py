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
    """Simple rule-based classifier for document type (case-insensitive)."""
    text_lower = text.lower()  # convert to lowercase

    if "capital call" in text_lower:
        return "Capital Call Notice"
    if "distribution notice" in text_lower:
        return "Distribution Notice"
    if "valuation" in text_lower:
        return "Valuation Report"
        # Quarterly Update heuristic
    # Look for common phrases in shareholder letters
    quarterly_indicators = [
        "dear shareholders",
        "revenue growth",
        "operating income",
        "net income",
        "cash flow",
        "quarter ended",
        "q1", "q2", "q3", "q4"
    ]
    if any(phrase in text_lower for phrase in quarterly_indicators):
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

        # Fund name (take first line if it looks like "XYZ Fund")
        first_line = text.splitlines()[0].strip()
        if "Fund" in first_line:
            fields["fund_id"] = first_line

        # Call Date (look for phrases like "due ... on July 13, 2016")
        if m := re.search(r"due.*on\s+([A-Za-z]+\s+\d{1,2},\s+\d{4})", text, re.IGNORECASE):
            fields["call_date"] = normalize_date(m.group(1))

        # Amount + Currency (e.g., "CAD $0" or "USD $12,345")
        if m := re.search(r"([A-Z]{3})\s*\$([\d,]+(?:\.\d{1,2})?)", text):
            fields["currency"] = m.group(1)
            fields["call_amount"] = float(m.group(2).replace(",", ""))

    return fields
