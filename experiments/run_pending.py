"""Convenience dispatcher: spend a fixed slice of time on whichever of the two
data jobs (per-generation traces, then parameter sensitivity) still has work.

Usage: python experiments/run_pending.py [--seconds 100]
"""
import subprocess, sys, os, argparse, json

HERE = os.path.dirname(os.path.abspath(__file__))
JOBS = ["add_generation_traces.py", "run_sensitivity.py"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seconds", type=float, default=100.0)
    args = ap.parse_args()
    for job in JOBS:
        subprocess.run([sys.executable, os.path.join(HERE, job),
                        "--seconds", str(max(5.0, args.seconds * 0.45))], check=False)
    print("--- dispatcher pass finished ---")


if __name__ == "__main__":
    main()
