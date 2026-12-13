import argparse
import json

from .experiment import analyze, power_check
from .readout import readout


def main(argv=None):
    ap = argparse.ArgumentParser(prog="abtest", description="Analyze an A/B test: significance, CI, and a written readout.")
    ap.add_argument("--a-visitors", type=int, required=True)
    ap.add_argument("--a-conversions", type=int, required=True)
    ap.add_argument("--b-visitors", type=int, required=True)
    ap.add_argument("--b-conversions", type=int, required=True)
    ap.add_argument("--alpha", type=float, default=0.05)
    ap.add_argument("--mde", type=float, default=0.1, help="relative lift to power against when not significant")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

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
