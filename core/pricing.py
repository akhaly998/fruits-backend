"""
=============================================================================
 Dynamic Pricing Engine
 Maps the Freshness Index to an automated discount/price using
 interpolated rule-based strategy (Agi & Soni, 2020).
=============================================================================
"""

import config


def calculate_price(produce_type: str, freshness_grade: str,
                    freshness_score: int, base_price: float = None) -> dict:
    """
    Calculate the dynamic price for a produce item.

    Returns:
        dict with keys: produce_type, freshness_grade, freshness_score,
        base_price, discount_percent, final_price, action, price_label
    """
    if base_price is None:
        base_price = config.DEFAULT_BASE_PRICES.get(
            produce_type,
            config.DEFAULT_BASE_PRICES.get("Unknown", 10_000),
        )

    discount = _compute_discount(freshness_grade, freshness_score)
    final = round(base_price * (1 - discount / 100), 2)
    action = _determine_action(freshness_grade)
    label = _make_label(discount, action)

    return {
        "produce_type": produce_type,
        "freshness_grade": freshness_grade,
        "freshness_score": freshness_score,
        "base_price": base_price,
        "discount_percent": round(discount, 1),
        "final_price": max(final, 0),
        "action": action,
        "price_label": label,
    }


def _compute_discount(grade: str, score: int) -> float:
    rule = config.PRICING_RULES.get(grade)
    if rule is None:
        return 0.0

    grade_info = config.FRESHNESS_GRADES.get(grade)
    if grade_info is None:
        return rule["discount_min"]

    min_score = grade_info["min_score"]
    max_score = grade_info["max_score"]
    d_min = rule["discount_min"]
    d_max = rule["discount_max"]

    if d_min == d_max:
        return d_min

    score_range = max_score - min_score
    if score_range == 0:
        return d_min

    ratio = (max_score - score) / score_range
    return d_min + ratio * (d_max - d_min)


def _determine_action(grade: str) -> str:
    mapping = {
        "Prime":       "sell",
        "Mature":      "discount",
        "Near Expiry": "clearance",
        "Spoiled":     "remove",
    }
    return mapping.get(grade, "review")


def _make_label(discount: float, action: str) -> str:
    if action == "remove":
        return "REMOVE FROM SALE"
    if discount == 0:
        return "Full Price"
    return f"{discount:.0f}% OFF"


def format_price_report(pricing: dict) -> str:
    return (
        f"Produce: {pricing['produce_type']}\n"
        f"Grade: {pricing['freshness_grade']} ({pricing['freshness_score']}/100)\n"
        f"Base Price: Rp {pricing['base_price']:,.0f}\n"
        f"Discount: {pricing['discount_percent']:.0f}%\n"
        f"Final Price: Rp {pricing['final_price']:,.0f}\n"
        f"Action: {pricing['action'].upper()}"
    )
