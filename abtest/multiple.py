"""Multiple-variant testing: each variant vs control, with correction.

With k variants tested at alpha each, the family-wise false positive rate
approaches 1-(1-alpha)^k, so per-test verdicts need correction. Bonferroni is
conservative; Benjamini-Hochberg controls the false discovery rate and keeps
more power.
"""
from .experiment import analyze


def bonferroni(p_values: list[float], alpha: float = 0.05) -> list[bool]:
    threshold = alpha / len(p_values)
    return [p < threshold for p in p_values]


def benjamini_hochberg(p_values: list[float], alpha: float = 0.05) -> list[bool]:
    m = len(p_values)
    order = sorted(range(m), key=lambda i: p_values[i])
    cutoff = -1
    for rank, i in enumerate(order, start=1):
        if p_values[i] <= rank / m * alpha:
            cutoff = rank
    return [order.index(i) < cutoff if cutoff > 0 else False for i in range(m)]


CORRECTIONS = {"bonferroni": bonferroni, "bh": benjamini_hochberg}


def analyze_variants(control: tuple, variants: dict, alpha: float = 0.05,
                     correction: str = "bh") -> dict:
    """control: (visitors, conversions). variants: {name: (visitors, conversions)}."""
    results = {}
    for name, (visitors, conversions) in variants.items():
        results[name] = analyze(control[0], control[1], visitors, conversions, alpha)
    adjust = CORRECTIONS[correction]
    names = list(results)
    flags = adjust([results[n]["p_value"] for n in names], alpha)
    for name, passed in zip(names, flags):
        results[name]["significant_corrected"] = passed
    return {"control_rate": round(control[1] / control[0], 4), "correction": correction,
            "alpha": alpha, "variants": results}


def variants_readout(report: dict) -> str:
    n = len(report["variants"])
    winners = [name for name, r in report["variants"].items() if r["significant_corrected"] and r["z"] > 0]
    raw_sig = [name for name, r in report["variants"].items() if r["significant"]]
    lines = [
        f"{n} variants vs control ({report['control_rate']:.1%}), "
        f"{report['correction']} correction at alpha {report['alpha']}."
    ]
    for name, r in report["variants"].items():
        verdict = "significant" if r["significant_corrected"] else "not significant after correction"
        lines.append(f"{name}: {r['rate_b']:.1%} ({r['relative_uplift']:+.1%}), p = {r['p_value']:.4f} - {verdict}.")
    flipped = set(raw_sig) - {n2 for n2, r in report["variants"].items() if r["significant_corrected"]}
    if flipped:
        lines.append(f"{', '.join(sorted(flipped))} looked significant without correction but did not survive it.")
    if winners:
        lines.append(f"Ship: {', '.join(winners)}.")
    else:
        lines.append("No variant beats control after correction; keep testing or iterate.")
    return " ".join(lines)
