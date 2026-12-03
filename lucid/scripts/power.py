#!/usr/bin/env python3
"""power.py: readers needed for the LUCID reader study (rule D5), standard library only.

Usage: python3 power.py --effect 0.5 [--power 0.8] [--alpha 0.05] [--levels 4]

Reports the participants needed per educational level for the within-participant (crossover) design, where each
reader is compared with themselves, and per group for a between-groups design. Uses the normal approximation with
the usual small-sample correction; it agrees with exact noncentral-t results to within one participant for effects
of 0.3 and above. Effect sizes are standardized (Cohen's d for groups, d_z for paired differences).
"""
import argparse, math
from statistics import NormalDist


def n_paired(dz, alpha, power):
    za, zb = NormalDist().inv_cdf(1 - alpha / 2), NormalDist().inv_cdf(power)
    return math.ceil(((za + zb) / dz) ** 2 + za ** 2 / 2)


def n_two_groups(d, alpha, power):
    za, zb = NormalDist().inv_cdf(1 - alpha / 2), NormalDist().inv_cdf(power)
    return math.ceil(2 * ((za + zb) / d) ** 2 + za ** 2 / 4)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--effect", type=float, default=0.5)
    ap.add_argument("--power", type=float, default=0.8)
    ap.add_argument("--alpha", type=float, default=0.05)
    ap.add_argument("--levels", type=int, default=4)
    a = ap.parse_args()
    p, g = n_paired(a.effect, a.alpha, a.power), n_two_groups(a.effect, a.alpha, a.power)
    print(f"Effect {a.effect}, power {a.power:.0%}, two-sided alpha {a.alpha}")
    print(f"Crossover (recommended): {p} readers per level, {p * a.levels} across {a.levels} levels")
    print(f"Between groups: {g} readers per group per level, {2 * g * a.levels} in all")
    print("Set the final numbers from the pilot, and register them before data collection.")
