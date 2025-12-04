# app/audit/llm_fallback.py

def llm_audit_fallback(text: str):
    """
    If rule engine detects nothing, fallback to LLM.
    For now returns empty — but structure is required.
    """
    return []
