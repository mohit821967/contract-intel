from typing import Dict
from app.extractors.rules import apply_regex_rules
from app.extractors.llm_fallback import llm_extract_fallback

def run_extraction(full_text: str) -> Dict:
    rule_results = apply_regex_rules(full_text)

    # if everything missing, fallback to LLM
    if all(v in [None, [], {}] for v in rule_results.values()):
        ai_data = llm_extract_fallback(full_text)
        return ai_data

    return rule_results
