import io
import re
import pdfplumber
from datetime import datetime

def clean_text(text: str) -> str:
    """Normalize whitespace and lowercase the text for robust matching."""
    return re.sub(r"\s+", " ", text).lower()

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
    t_clean = clean_text(text)
    print("DEBUG >>> first 200 chars of text:", repr(t_clean[:200]))

    # Capital calls
    if "capital call" in t_clean:
        return "Capital Call Notice"

    # Distributions
    if "distribution notice" in t_clean or "distribution of" in t_clean:
        return "Distribution Notice"

    # Valuations
    if "valuation report" in t_clean or "business valuation" in t_clean:
        return "Valuation Report"

    # Quarterly updates
    quarterly_patterns = [
        r"quarterly\s+letter",
        r"quarterly\s+update",
        r"dear\s+shareholders",
        r"investor\s+update",
        r"quarter\s+ended",
        r"for\s+quarter\s+ended",
        r"(?:q\s*[1-4](?:\s*fy)?\s*\d{4})",                     # Q1 2025, Q2FY2024
        r"(?:[1-4](?:st|nd|rd|th)\s+quarter(?:\s+\d{4})?)",     # 1st quarter 2025
        r"(?:first|second|third|fourth)\s+quarter(?:\s+\d{4})?" # first quarter 2025
    ]
    for pat in quarterly_patterns:
        if re.search(pat, t_clean):
            print(f"DEBUG >>> Matched quarterly pattern: {pat}")
            return "Quarterly Update"

    # Junk/unknown filters → moved AFTER quarterly checks
    if any(word in t_clean for word in [
        "best practices", "template", "sample capital call",
        "roadmap", "recommendation", "presentation", "guidelines"
    ]):
        return "Unknown"

    return "Unknown"

def normalize_date(raw):
    for fmt in ("%B %d, %Y", "%d/%m/%Y", "%Y-%m-%d", "%m/%d/%Y"):
        try:
            return datetime.strptime(raw, fmt).date()
        except Exception:
            continue
    return None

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

        # Call Date – multiple patterns
        if m := re.search(r"Due Date[:\s]+([A-Za-z]+\s+\d{1,2},\s+\d{4})", text, re.IGNORECASE):
            fields["call_date"] = normalize_date(m.group(1))
        elif m := re.search(r"(?:due.*on|payable.*on|by)\s+([A-Za-z]+\s+\d{1,2},\s+\d{4})", text, re.IGNORECASE):
            fields["call_date"] = normalize_date(m.group(1))

        # Amount + Currency (CAD $0, USD $123, Total Capital Call …)
        if m := re.search(r"([A-Z]{3})\s*\$([\d,]+(?:\.\d{1,2})?)", text):
            fields["currency"] = m.group(1)
            fields["call_amount"] = float(m.group(2).replace(",", ""))
        elif m := re.search(r"Total Capital Call\s*\$([\d,]+(?:\.\d{1,2})?)", text, re.I):
            fields["call_amount"] = float(m.group(1).replace(",", ""))
        elif m := re.search(r"Total amount applied to capital:\s*\$([\d,]+(?:\.\d{1,2})?)", text, re.I):
            fields["call_amount"] = float(m.group(1).replace(",", ""))

    elif doc_type == "Distribution Notice":
        if m := re.search(r"Record Date.*?(\d{1,2}\s+[A-Za-z]+\s+\d{4})", text, re.I):
            fields["record_date"] = normalize_date(m.group(1))

        if m := re.search(r"Payment of Distribution.*?(\d{1,2}\s+[A-Za-z]+\s+\d{4})", text, re.I):
            fields["distribution_date"] = normalize_date(m.group(1))

        if m := re.search(r"Total Distribution\s*\$([\d,]+(?:\.\d{1,2})?)", text, re.I):
            fields["distribution_amount"] = float(m.group(1).replace(",", ""))
        elif m := re.search(r"distribution of\s+([\d.]+)\s+cents", text, re.I):
            fields["distribution_amount"] = float(m.group(1))

        if m := re.search(r"taxable income distribution of\s+([\d.]+)\s+cents", text, re.I):
            fields["taxable_income"] = float(m.group(1))
        if m := re.search(r"tax-exempt income distribution of\s+([\d.]+)\s+cents", text, re.I):
            fields["tax_exempt_income"] = float(m.group(1))
        if m := re.search(r"capital distribution of\s+([\d.]+)\s+cents", text, re.I):
            fields["capital_distribution"] = float(m.group(1))

    elif doc_type == "Valuation Report":
        m = re.search(r"Business Valuation Report\s*\n([\w\s,&.-]+)", text, re.I)
        if m:
            fields["company"] = m.group(1).strip()
        else:
            # fallback: find first line with 'Corporation', 'Limited', etc.
            m2 = re.search(r"([A-Z][\w\s]+(?:Corporation|Limited|Inc))", text)
            if m2:
                fields["company"] = m2.group(1).strip()

        # Valuation: look for USD, CAD, etc. anywhere near 'valuation'
        m_val = re.search(r"(USD|CAD|SGD|EUR|GBP)[\s$]*([\d,]+(?:\.\d{1,2})?).{0,50}valuation", text, re.I)
        if not m_val:
            # fallback: just first USD amount after 'valuation'
            m_val = re.search(r"valuation.*?(USD|CAD|SGD|EUR|GBP)[\s$]*([\d,]+(?:\.\d{1,2})?)", text, re.I)
        if m_val:
            fields["currency"] = m_val.group(1)
            fields["valuation"] = float(m_val.group(2).replace(",", ""))


    elif doc_type == "Quarterly Update":
        if m := re.search(r"(Q[1-4](?:\s+FY)?\s*\d{4})", text, re.I):
            fields["quarter"] = m.group(1).upper()

        fields["summary"] = text[:300] + "..." if len(text) > 300 else text

    # Fallback: if nothing extracted, at least store a snippet
    if not fields:
        fields["summary"] = text[:300] + "..." if len(text) > 300 else text

    return fields
