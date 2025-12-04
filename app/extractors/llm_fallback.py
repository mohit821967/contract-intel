"""
Local LLM fallback (Groq/OpenAI optional).
This file is optional — you can skip using it during testing.
"""

from typing import Dict

def llm_extract_fallback(full_text: str) -> Dict:
    """
    If regex fails or field missing:
    Ask LLM to produce structured output.
    For now return an empty structure.
    """
    return {
        "parties": [],
        "effective_date": None,
        "term": None,
        "governing_law": None,
        "payment_terms": None,
        "termination": None,
        "auto_renewal": None,
        "confidentiality": None,
        "indemnity": None,
        "liability_cap": {"amount": None, "currency": None},
        "signatories": []
    }
