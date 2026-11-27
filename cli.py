"""Usage: python cli.py <problem> <candidate.py> [--seed N]"""
import argparse
import sys

from problems import REGISTRY
from verifier.core import verify


def main():
    p = argparse.ArgumentParser()
    p.add_argument("problem", choices=REGISTRY)
    p.add_argument("candidate")
    p.add_argument("--seed", type=int, default=None)
    args = p.parse_args()
    report = verify(args.candidate, REGISTRY[args.problem], seed=args.seed)
    print("PASS" if report.passed else "FAIL")
    for reason in report.reasons:
        print(" -", reason)
    sys.exit(0 if report.passed else 1)


if __name__ == "__main__":
    main()
