"""
=============================================================================
 Output Parser — Extracts structured data from Qwen3-VL text responses
 Handles JSON extraction, validation, and fallback for malformed outputs.
=============================================================================
"""

import json
import re

import config


# Grade aliases the model might use
_GRADE_ALIASES = {
    "prime": "Prime",
    "fresh": "Prime",
    "mature": "Mature",
    "ripe": "Mature",
    "near expiry": "Near Expiry",
    "near-expiry": "Near Expiry",
    "nearexpiry": "Near Expiry",
    "overripe": "Near Expiry",
    "spoiled": "Spoiled",
    "rotten": "Spoiled",
    "expired": "Spoiled",
}


def _extract_json(text: str) -> str:
    """Extract a JSON object from the model response text."""
    # Strategy 1: code-fenced ```json ... ```
    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if m:
        return m.group(1)

    # Strategy 2: first top-level { ... }
    m = re.search(r"(\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\})", text, re.DOTALL)
    if m:
        return m.group(1)

    # Strategy 3: greedy fallback
    m = re.search(r"(\{.*\})", text, re.DOTALL)
    if m:
        return m.group(1)

    raise ValueError("No JSON object found in model response.")


def _grade_from_score(score: int) -> str:
    """Derive freshness grade from a numeric score using config ranges."""
    for grade, info in config.FRESHNESS_GRADES.items():
        if info["min_score"] <= score <= info["max_score"]:
            return grade
    return "Unknown"


def _normalize_grade(raw_grade: str) -> str:
    """Normalize a grade string to one of the canonical grade names."""
    cleaned = raw_grade.strip().lower()
    if cleaned in _GRADE_ALIASES:
        return _GRADE_ALIASES[cleaned]
    for canonical in config.FRESHNESS_GRADES:
        if cleaned == canonical.lower():
            return canonical
    return raw_grade


def parse_freshness_response(raw_text: str) -> dict:
    """
    Parse the raw LVLM text response into a validated dict.

    Returns a dict with guaranteed keys:
        produce_type, freshness_grade, freshness_score, confidence,
        color_description, texture_description, defects_found, reasoning
    """
    default = {
        "produce_type": "Unknown",
        "freshness_grade": "Unknown",
        "freshness_score": 0,
        "confidence": 0.0,
        "color_description": "",
        "texture_description": "",
        "defects_found": "",
        "reasoning": "",
    }

    try:
        json_str = _extract_json(raw_text)
        data = json.loads(json_str)
    except Exception as exc:
        result = dict(default)
        result["parse_error"] = str(exc)
        result["raw_text"] = raw_text
        return result

    result = dict(default)
    result["produce_type"] = str(data.get("produce_type", "Unknown"))

    # Freshness score: clamp to [0, 100]
    score = data.get("freshness_score", 0)
    try:
        score = int(float(score))
    except (ValueError, TypeError):
        score = 0
    result["freshness_score"] = max(0, min(100, score))

    # Freshness grade: normalize then cross-validate with score
    raw_grade = str(data.get("freshness_grade", ""))
    grade = _normalize_grade(raw_grade)
    valid_grades = list(config.FRESHNESS_GRADES.keys())
    if grade in valid_grades:
        result["freshness_grade"] = grade
    else:
        result["freshness_grade"] = _grade_from_score(result["freshness_score"])

    # Confidence: clamp to [0, 1]
    conf = data.get("confidence", 0.0)
    try:
        conf = float(conf)
    except (ValueError, TypeError):
        conf = 0.0
    result["confidence"] = max(0.0, min(1.0, conf))

    # Text fields
    result["color_description"] = str(data.get("color_description", ""))
    result["texture_description"] = str(data.get("texture_description", ""))
    result["defects_found"] = str(data.get("defects_found", ""))
    result["reasoning"] = str(data.get("reasoning", ""))

    return result
