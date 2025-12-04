# app/audit/auditor.py

from typing import List, Dict
from app.audit.rules import run_rule_engine
from app.audit.llm_fallback import llm_audit_fallback

def audit_document(text: str, use_fallback: bool = True) -> List[Dict]:
    """
    Run rule engine first.
    If no findings & fallback enabled, call LLM.
    """
    findings = run_rule_engine(text)

    if len(findings) == 0 and use_fallback:
        ai_findings = llm_audit_fallback(text)
        return ai_findings

    return findings
