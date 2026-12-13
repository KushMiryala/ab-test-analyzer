"""Experiment analysis: rates, uplift, significance, and sample-size guidance."""
from .stats import difference_ci, required_sample_size, two_proportion_ztest


def analyze(a_visitors: int, a_conversions: int, b_visitors: int, b_conversions: int,
            alpha: float = 0.05) -> dict:
    if min(a_visitors, b_visitors) <= 0:
        raise ValueError("visitor counts must be positive")
    if not (0 <= a_conversions <= a_visitors and 0 <= b_conversions <= b_visitors):
        raise ValueError("conversions must be between 0 and visitors")
    rate_a, rate_b = a_conversions / a_visitors, b_conversions / b_visitors
    test = two_proportion_ztest(a_conversions, a_visitors, b_conversions, b_visitors)
    lo, hi = difference_ci(a_conversions, a_visitors, b_conversions, b_visitors, 1 - alpha)
    return {
        "rate_a": round(rate_a, 4),
        "rate_b": round(rate_b, 4),
        "relative_uplift": round((rate_b - rate_a) / rate_a, 4) if rate_a else None,
        "diff_ci": [lo, hi],
        "z": test["z"],
        "p_value": test["p_value"],
        "significant": test["p_value"] < alpha,
        "alpha": alpha,
    }


def power_check(result: dict, a_visitors: int, mde_relative: float = 0.1, alpha: float = 0.05) -> dict:
    """When a test is not significant, how many visitors per arm would the
    observed control rate need to detect mde_relative?"""
    needed = required_sample_size(result["rate_a"], mde_relative, alpha)
    return {"needed_per_arm": needed, "have_per_arm": a_visitors,
            "shortfall": max(0, needed - a_visitors), "mde_relative": mde_relative}
