import argparse
import json

from .experiment import analyze, power_check
from .multiple import analyze_variants, variants_readout
from .readout import readout, sequential_readout
from .sequential import check_sequential


def main(argv=None):
    ap = argparse.ArgumentParser(prog="abtest", description="Analyze an A/B test: significance, CI, and a written readout.")
    ap.add_argument("--control", help="visitors:conversions for the control arm (multi-variant mode)")
    ap.add_argument("--variant", action="append", default=[], help="name:visitors:conversions; repeat per variant")
    ap.add_argument("--correction", choices=["bh", "bonferroni"], default="bh")
    ap.add_argument("--a-visitors", type=int, required=False)
    ap.add_argument("--a-conversions", type=int)
    ap.add_argument("--b-visitors", type=int)
    ap.add_argument("--b-conversions", type=int)
    ap.add_argument("--alpha", type=float, default=0.05)
    ap.add_argument("--mde", type=float, default=0.1, help="relative lift to power against when not significant")
    ap.add_argument("--looks", type=int, help="total preplanned looks for a Bonferroni-adjusted two-arm test")
    ap.add_argument("--look", type=int, help="which look this check is (1-based); requires --looks")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    sequential = args.looks is not None or args.look is not None
    if sequential and (args.control is not None or args.variant):
        ap.error("planned looks are only supported in two-arm mode")
    if sequential and (args.looks is None or args.look is None):
        ap.error("planned-look mode needs both --looks and --look")

    if args.control:
        cv, cc = (int(x) for x in args.control.split(":"))
        variants = {}
        for v in args.variant:
            name, vv, vc = v.split(":")
            variants[name] = (int(vv), int(vc))
        report = analyze_variants((cv, cc), variants, args.alpha, args.correction)
        print(json.dumps(report, indent=2) if args.json else variants_readout(report))
        return 0
    if None in (args.a_visitors, args.a_conversions, args.b_visitors, args.b_conversions):
        ap.error('two-arm mode needs --a-visitors, --a-conversions, --b-visitors, --b-conversions')
    if sequential:
        try:
            report = check_sequential(args.a_visitors, args.a_conversions, args.b_visitors, args.b_conversions,
                                      args.alpha, args.looks, args.look)
        except ValueError as exc:
            ap.error(str(exc))
        if args.json:
            print(json.dumps({"sequential": report}, indent=2))
        else:
            print(sequential_readout(report))
        return 0
    result = analyze(args.a_visitors, args.a_conversions, args.b_visitors, args.b_conversions, args.alpha)
    power = None if result["significant"] else power_check(result, args.a_visitors, args.mde, args.alpha)
    out = {"result": result, **({"power": power} if power else {})}
    if args.json:
        print(json.dumps(out, indent=2))
    else:
        print(readout(result, power))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
