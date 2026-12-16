"""Conservative, equal alpha allocation across a fixed set of planned looks."""
import math


def check_sequential(a_visitors: int, a_conversions: int, b_visitors: int, b_conversions: int,
                     alpha: float, looks: int, current_look: int) -> dict:
    """Check cumulative two-arm counts at a single look; no history is stored."""
    if not isinstance(looks, int) or not isinstance(current_look, int) or not 1 <= current_look <= looks:
        raise ValueError("look must be between 1 and the total planned looks")
    if not 0 < alpha < 1:
        raise ValueError("alpha must be in (0, 1)")
    if min(a_visitors, b_visitors) <= 0:
        raise ValueError("visitor counts must be positive")
    if not (0 <= a_conversions <= a_visitors and 0 <= b_conversions <= b_visitors):
        raise ValueError("conversions must be between 0 and visitors")

    # The union bound does not require successive looks to be independent.
    # Each nominal p-value still relies on a valid per-look approximation.
    threshold = alpha / looks
    if threshold <= 0:
        raise ValueError("per-look alpha is too small to represent")
    total = a_visitors + b_visitors
    successes = a_conversions + b_conversions
    # Exact count comparison before division, including near the all-success edge.
    adequate_counts = min(a_visitors, b_visitors) * min(successes, total - successes) >= 5 * total
    z = p = None
    if adequate_counts:
        var = (successes / total) * ((total - successes) / total)
        z = (b_conversions / b_visitors - a_conversions / a_visitors) / math.sqrt(
            var * (1 / a_visitors + 1 / b_visitors)
        )
        p = math.erfc(abs(z) / math.sqrt(2))
    stop = p is not None and p <= threshold
    return {
        "method": "bonferroni_planned_looks",
        "z": z,
        "nominal_p_value": p,
        "per_look_alpha": threshold,
        "stop": stop,
        "winner": ("B" if z > 0 else "A") if stop else None,
        "looks": looks,
        "current_look": current_look,
        "final_look": current_look == looks,
        "alpha": alpha,
    }
