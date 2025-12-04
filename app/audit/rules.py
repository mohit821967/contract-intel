# app/audit/rules.py

import re
from typing import List, Dict

def detect_auto_renewal(text: str) -> List[Dict]:
    """
    Detect risky auto-renewal clauses:
    - Auto renewal with <30 day notice
    """
    findings = []
    pattern = r"(auto[-\s]?renew\w*)(.*?)(\d+)\s*day"
    matches = re.finditer(pattern, text, flags=re.IGNORECASE | re.DOTALL)

    for m in matches:
        notice_days = int(m.group(3))
        if notice_days < 30:
            findings.append({
                "type": "auto_renewal_short_notice",
                "severity": "medium",
                "evidence": m.group(0),
                "start": m.start(),
                "end": m.end(),
                "detail": f"Auto-renewal with {notice_days} day notice (<30)."
            })
    return findings


def detect_unlimited_liability(text: str) -> List[Dict]:
    """
    If contract says 'unlimited liability' or equivalent phrases.
    """
    findings = []
    pattern = r"unlimited\s+liabilit(y|ies)"
    matches = re.finditer(pattern, text, flags=re.IGNORECASE)

    for m in matches:
        findings.append({
            "type": "unlimited_liability",
            "severity": "high",
            "evidence": m.group(0),
            "start": m.start(),
            "end": m.end(),
            "detail": "Unlimited liability clause detected."
        })
    return findings


def detect_broad_indemnity(text: str) -> List[Dict]:
    """
    Indemnity clauses covering too broad conditions.
    e.g. 'indemnify for any and all losses'
    """
    findings = []
    pattern = r"indemnif\w+.*?any\s+and\s+all\s+losses"
    matches = re.finditer(pattern, text, flags=re.IGNORECASE | re.DOTALL)

    for m in matches:
        findings.append({
            "type": "broad_indemnity",
            "severity": "medium",
            "evidence": m.group(0),
            "start": m.start(),
            "end": m.end(),
            "detail": "Overbroad indemnity clause found ('any and all losses')."
        })
    return findings


def run_rule_engine(text: str) -> List[Dict]:
    """Combine all rule checks."""
    findings = []
    findings += detect_auto_renewal(text)
    findings += detect_unlimited_liability(text)
    findings += detect_broad_indemnity(text)
    return findings
