import re
from typing import Dict, List

# Reusable regex helpers
def extract_parties(text: str) -> List[str]:
    pattern = r"between\s+(.*?)\s+and\s+(.*?)\s"
    match = re.search(pattern, text, flags=re.IGNORECASE | re.DOTALL)
    if match:
        return [match.group(1).strip(), match.group(2).strip()]
    return []


def extract_effective_date(text: str) -> str | None:
    pattern = r"effective\s+date\s+(?:is\s+)?([\w\s,]+)"
    m = re.search(pattern, text, flags=re.IGNORECASE)
    return m.group(1).strip() if m else None


def extract_term(text: str) -> str | None:
    pattern = r"term\s+of\s+this\s+agreement\s+(.*?)\."
    m = re.search(pattern, text, flags=re.IGNORECASE | re.DOTALL)
    return m.group(1).strip() if m else None


def extract_governing_law(text: str) -> str | None:
    pattern = r"governing\s+law\s+(?:of|shall be)\s+(.*?)\."
    m = re.search(pattern, text, flags=re.IGNORECASE)
    return m.group(1).strip() if m else None


def extract_payment_terms(text: str) -> str | None:
    pattern = r"payment\s+terms?(.*?)[\.\n]"
    m = re.search(pattern, text, flags=re.IGNORECASE | re.DOTALL)
    return m.group(0).strip() if m else None


def extract_termination(text: str) -> str | None:
    pattern = r"termination(.*?)(?=\n[A-Z])"
    m = re.search(pattern, text, flags=re.IGNORECASE | re.DOTALL)
    return m.group(1).strip() if m else None


def extract_auto_renewal(text: str) -> str | None:
    pattern = r"auto[-\s]?renew(al)?(.*?)[\.\n]"
    m = re.search(pattern, text, flags=re.IGNORECASE | re.DOTALL)
    return m.group(0).strip() if m else None


def extract_confidentiality(text: str) -> str | None:
    pattern = r"confidentiality(.*?)(?=\n[A-Z])"
    m = re.search(pattern, text, flags=re.IGNORECASE | re.DOTALL)
    return m.group(1).strip() if m else None


def extract_indemnity(text: str) -> str | None:
    pattern = r"indemnity(.*?)(?=\n[A-Z])"
    m = re.search(pattern, text, flags=re.IGNORECASE | re.DOTALL)
    return m.group(1).strip() if m else None


def extract_liability_cap(text: str):
    pattern = r"liability\s+shall\s+not\s+exceed\s+([\$€₹]?)(\d[\d,]*)"
    m = re.search(pattern, text, flags=re.IGNORECASE)
    if m:
        currency = m.group(1) or None
        amount = m.group(2).replace(",", "")
        return {"currency": currency, "amount": amount}
    return {"currency": None, "amount": None}


def extract_signatories(text: str):
    # simple signature block detection
    pattern = r"Signed\s+by\s+(.*?)\s+Title:\s+(.*?)\n"
    matches = re.findall(pattern, text, flags=re.IGNORECASE)
    result = []
    for name, title in matches:
        result.append({"name": name.strip(), "title": title.strip()})
    return result


def apply_regex_rules(text: str) -> Dict:
    """Run all rule-based extractors."""
    return {
        "parties": extract_parties(text),
        "effective_date": extract_effective_date(text),
        "term": extract_term(text),
        "governing_law": extract_governing_law(text),
        "payment_terms": extract_payment_terms(text),
        "termination": extract_termination(text),
        "auto_renewal": extract_auto_renewal(text),
        "confidentiality": extract_confidentiality(text),
        "indemnity": extract_indemnity(text),
        "liability_cap": extract_liability_cap(text),
        "signatories": extract_signatories(text),
    }
