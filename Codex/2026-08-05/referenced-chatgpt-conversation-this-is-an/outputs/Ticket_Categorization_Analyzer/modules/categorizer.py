from __future__ import annotations

import re
import pandas as pd

from modules.utils import clean_text


DEFAULT_CATEGORY = "Uncategorised"


def prepare_rules(rules: pd.DataFrame) -> pd.DataFrame:
    """Normalise category, keyword and optional automation fields."""
    rules = rules.copy()
    rules.columns = [str(column).strip().lower() for column in rules.columns]
    if "automation_potential" not in rules:
        rules["automation_potential"] = "Review"
    for field in ["category", "keywords", "automation_potential"]:
        rules[field] = clean_text(rules[field])
    return rules[(rules["category"] != "") & (rules["keywords"] != "")].reset_index(drop=True)


def _is_match(text: str, keyword: str, mode: str) -> bool:
    keyword = keyword.strip()
    if not keyword:
        return False
    if mode == "Exact phrase":
        return keyword.lower() in text.lower()
    # Whole word mode prevents "vpn" matching "svpn".
    return bool(re.search(r"(?<!\w)" + re.escape(keyword) + r"(?!\w)", text, flags=re.IGNORECASE))


def categorise_tickets(
    tickets: pd.DataFrame,
    rules: pd.DataFrame,
    text_columns: list[str],
    matching_mode: str = "Contains keyword",
) -> pd.DataFrame:
    """Assign the first matching rule category to each ticket."""
    output = tickets.copy()
    if not text_columns:
        output["Suggested Category"] = DEFAULT_CATEGORY
        output["Matched Keyword"] = ""
        output["Automation Potential"] = "Review"
        return output

    prepared = prepare_rules(rules)
    searchable = output[text_columns].fillna("").astype(str).agg(" ".join, axis=1)
    categories, keywords, automation = [], [], []
    for text in searchable:
        match = None
        for _, rule in prepared.iterrows():
            alternatives = [item.strip() for item in rule["keywords"].split("|")]
            hit = next((word for word in alternatives if _is_match(text, word, matching_mode)), None)
            if hit:
                match = (rule["category"], hit, rule["automation_potential"])
                break
        if match:
            categories.append(match[0])
            keywords.append(match[1])
            automation.append(match[2])
        else:
            categories.append(DEFAULT_CATEGORY)
            keywords.append("")
            automation.append("Review")
    output["Suggested Category"] = categories
    output["Matched Keyword"] = keywords
    output["Automation Potential"] = automation
    return output
