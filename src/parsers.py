"""Parsing and post-processing helpers for CaiTI tasks."""

from __future__ import annotations

import re

GENERAL_CATEGORIES = ["Yes", "No", "Maybe", "Question", "Stop"]


def parse_task1_prediction(text: str, default_label: str = "1_weight") -> tuple[str, int]:
    """Parse Task1 output as (<dimension_label>, <score>)."""
    head = (text or "").strip().splitlines()[0].strip()
    m = re.search(r"([0-9]+_[a-zA-Z_]+)\s*,\s*([012])\b", head, flags=re.IGNORECASE)
    if m:
        return m.group(1), int(m.group(2))

    m2 = re.search(r"([0-9]+)[\s_]+([a-zA-Z_]+)\s*,\s*([012])\b", head, flags=re.IGNORECASE)
    if m2:
        return f"{m2.group(1)}_{m2.group(2)}", int(m2.group(3))

    m3 = re.search(r"\b([012])\b", head)
    if m3:
        return default_label, int(m3.group(1))

    return default_label, 0


def parse_task2_prediction(text: str, categories: list[str] | None = None) -> str:
    """Parse Task2 output with category and numeric fallback."""
    cats = categories or GENERAL_CATEGORIES
    raw = (text or "").strip()

    # direct category match
    for cat in cats:
        if re.search(rf"\b{re.escape(cat)}\b", raw, flags=re.IGNORECASE):
            return cat

    # numeric fallback for quantized/compressed behavior
    # canonical order: 1->Yes, 2->No, 3->Maybe, 4->Question, 5->Stop
    m = re.search(r"\b([1-5])\b", raw)
    if m:
        idx = int(m.group(1)) - 1
        canonical = [c for c in ["Yes", "No", "Maybe", "Question", "Stop"] if c in cats]
        if 0 <= idx < len(canonical):
            return canonical[idx]

    return "Yes"


def parse_binary_decision(text: str, default: str = "1") -> str:
    """Parse DECISION 0/1 robustly from text."""
    raw = (text or "").strip()
    m = re.search(r"DECISION\s*[:=]\s*([01])", raw, flags=re.IGNORECASE)
    if m:
        return m.group(1)
    m2 = re.search(r"\b([01])\b", raw)
    if m2:
        return m2.group(1)
    return default


def clean_guide_text(text: str) -> str:
    """Clean guide generation output to single concise line."""
    s = (text or "").strip()
    s = re.sub(r"(?i)\b(IMPORTANT|INVALID|SCORE|NOTE)\s*:\s*.*", "", s)
    s = re.sub(r"(?i)^Guide\s*:\s*", "", s).strip()
    # keep at most one sentence ending with question mark if present
    if "?" in s:
        s = s.split("?")[0].strip() + "?"
    return f"Guide: {s}" if s else "Guide: Please share more details related to the current topic."


def clean_validation_text(text: str) -> str:
    """Clean validation generation output and remove trailing questions."""
    s = (text or "").strip()
    s = re.sub(r"(?i)\b(IMPORTANT|INVALID|SCORE|NOTE)\s*:\s*.*", "", s)
    s = re.sub(r"(?i)^VALIDATION\s*:\s*", "", s).strip()
    # validation should not end with a question
    if "?" in s:
        s = s.split("?")[0].strip() + "."
    return f"VALIDATION: {s}" if s else "VALIDATION: I hear you, and your experience makes sense."
