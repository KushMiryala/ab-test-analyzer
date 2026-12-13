"""Statistics core. Dependency-free: normal CDF from math.erf, inverse by bisection."""
import math


def norm_cdf(z: float) -> float:
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def norm_ppf(q: float) -> float:
    """Inverse normal CDF by bisection; accurate to ~1e-9."""
    lo, hi = -10.0, 10.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if norm_cdf(mid) < q:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def two_proportion_ztest(x1: int, n1: int, x2: int, n2: int) -> dict:
    """Two-sided z-test for conversion difference (arm 1 vs arm 2)."""
    p1, p2 = x1 / n1, x2 / n2
    pooled = (x1 + x2) / (n1 + n2)
    se = math.sqrt(pooled * (1 - pooled) * (1 / n1 + 1 / n2))
    if se == 0:
        return {"z": 0.0, "p_value": 1.0}
    z = (p2 - p1) / se
    return {"z": round(z, 4), "p_value": round(2 * (1 - norm_cdf(abs(z))), 6)}


def difference_ci(x1: int, n1: int, x2: int, n2: int, confidence: float = 0.95) -> tuple:
    """Unpooled confidence interval for p2 - p1."""
    p1, p2 = x1 / n1, x2 / n2
    se = math.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    z = norm_ppf(1 - (1 - confidence) / 2)
    diff = p2 - p1
    return (round(diff - z * se, 6), round(diff + z * se, 6))


def required_sample_size(baseline: float, mde_relative: float, alpha: float = 0.05, power: float = 0.8) -> int:
    """Visitors per arm to detect a relative lift of mde_relative over baseline."""
    p1 = baseline
    p2 = baseline * (1 + mde_relative)
    if p2 >= 1 or p1 <= 0:
        raise ValueError("baseline and mde must keep both rates in (0, 1)")
    z_a = norm_ppf(1 - alpha / 2)
    z_b = norm_ppf(power)
    n = (z_a + z_b) ** 2 * (p1 * (1 - p1) + p2 * (1 - p2)) / (p2 - p1) ** 2
    return math.ceil(n)
