"""PM-voice readout of an experiment result. Deterministic: words always match the numbers."""


def readout(result: dict, power: dict | None = None, arm_names=("A", "B")) -> str:
    a, b = arm_names
    uplift = result["relative_uplift"]
    uplift_txt = "n/a (control rate is 0)" if uplift is None else f"{uplift:+.1%} relative"
    lines = [
        f"{b} converts at {result['rate_b']:.1%} vs {result['rate_a']:.1%} for {a} ({uplift_txt}). "
        f"p = {result['p_value']:.4f}."
    ]
    if result["significant"]:
        winner = b if result["z"] > 0 else a
        lo, hi = result["diff_ci"]
        lines.append(
            f"Significant at {result['alpha']:.0%}: ship {winner}. "
            f"95% CI for the absolute difference is [{lo:.2%}, {hi:.2%}]."
        )
    else:
        lines.append(f"Not significant at {result['alpha']:.0%}; do not ship on this data.")
        if power:
            lines.append(
                f"To detect a {power['mde_relative']:.0%} relative lift at this baseline you need about "
                f"{power['needed_per_arm']:,} visitors per arm; you have {power['have_per_arm']:,}, "
                f"so keep the test running (~{power['shortfall']:,} more per arm)."
            )
    return " ".join(lines)
