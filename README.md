# ab-test-analyzer

A dependency-free A/B test analyzer that does the statistics and writes the readout: conversion rates, relative uplift, z-test significance, confidence interval, and, when the test is underpowered, exactly how many more visitors per arm you need.

## Why
Product teams run experiments constantly, and the two failure modes are always the same: shipping on noise, or killing a test that just needed another week. This answers both questions in one command, in plain language a PM can paste into the experiment review.

## Usage
```bash
python -m abtest.cli --a-visitors 5000 --a-conversions 500 --b-visitors 5000 --b-conversions 610
# B converts at 12.2% vs 10.0% for A (+22.0% relative). p = 0.0005.
# Significant at 5%: ship B. 95% CI for the absolute difference is [0.97%, 3.43%].

python -m abtest.cli --a-visitors 200 --a-conversions 20 --b-visitors 200 --b-conversions 26
# Not significant at 5%; do not ship on this data. To detect a 10% relative lift
# at this baseline you need about 14,749 visitors per arm...
```
Add `--json` for machine-readable output, `--alpha` to change the significance level, `--mde` to set the relative lift used in the power check.

## Multiple variants
Testing several variants against one control inflates false positives, so per-test verdicts get corrected (Benjamini-Hochberg by default, Bonferroni available):
```bash
python -m abtest.cli --control 3000:300 --variant weak:3000:345 --variant strong:3000:390 --correction bonferroni
```
The readout reports each variant's corrected verdict and names any variant that looked significant before correction but did not survive it.

## Planned interim checks
If you will check a two-arm test before its final read, set the number and timing
of checks in advance. Pass cumulative counts from the start of the test:

```bash
python -m abtest.cli --a-visitors 1000 --a-conversions 100 --b-visitors 1000 --b-conversions 130 --looks 5 --look 1
```

The overall 5% alpha is split across five looks (1% per look). This example has
a nominal p-value of about 0.036, so it does not cross the stopping boundary.
`--json` reports the threshold, nominal p-value and which arm, if any, crossed
it. The final look uses the same adjusted threshold. The Bonferroni allocation
is conservative and does not require successive looks to be independent,
provided each per-look p-value is valid. The z-test is asymptotic; it gives no decision if any
expected cell count under the null is below five. Use one independent outcome
per randomized unit. The CLI does not store past looks or enforce the plan. Do
not add checks, reset the counts or change the plan after seeing the results.
This adjustment does not cover multiple variants, metrics, or segments.

## Method
Two-proportion z-test (pooled standard error) with a two-sided p-value; unpooled confidence interval for the difference; per-arm sample size from the classic normal-approximation power formula. The normal inverse CDF is computed by bisection, so there are zero dependencies.

## Tests
```bash
python -m unittest discover -s tests
```

## Roadmap
- Bayesian option with probability-to-be-best
