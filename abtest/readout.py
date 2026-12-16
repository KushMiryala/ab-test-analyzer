"""PM-voice readout of an experiment result. Deterministic: words always match the numbers."""


def sequential_readout(report: dict) -> str:
    """Report the current look without implying unobserved stopping history."""
    header = f"Look {report['current_look']} of {report['looks']} (Bonferroni)."
    p = report["nominal_p_value"]
    if p is None:
        detail = "Counts are too sparse for the z-test. No significance decision at this look."
    else:
        detail = f"Nominal p = {p:.6g}; per-look alpha = {report['per_look_alpha']:.6g}."
    if report["stop"]:
        outcome = f"Boundary crossed in favor of {report['winner']}; the plan permits stopping."
    elif report["final_look"]:
        outcome = "No boundary crossed at this look. Do not add an unplanned look."
    else:
        outcome = "No boundary crossed at this look. Wait for the next planned look."
    return " ".join((header, detail, outcome))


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
