# app/logging_utils.py
import re

# basic patterns
EMAIL_RE = re.compile(r"([a-zA-Z0-9_.+-]+)@([a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+)")
PHONE_RE = re.compile(r"(\+?\d[\d\-\s]{6,}\d)")

def mask_middle(s: str, keep_left: int = 1, keep_right: int = 1):
    if not s or len(s) <= keep_left + keep_right:
        return "*" * len(s)
    return s[:keep_left] + ("*" * (len(s) - keep_left - keep_right)) + s[-keep_right:]

def redacted_log(msg: str) -> str:
    """Return a redacted string for logging (emails, phones)."""
    # emails
    def repl_email(m):
        left = m.group(1)
        right = m.group(2)
        return f"{mask_middle(left,1,1)}@{mask_middle(right,1,1)}"
    out = EMAIL_RE.sub(repl_email, msg)
    # phones
    out = PHONE_RE.sub(lambda m: mask_middle(m.group(1), 2, 2), out)
    return out
