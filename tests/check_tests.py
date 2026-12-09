#!/usr/bin/env python3
"""Run main.py over every tests/*.in case and diff against tests/*.out.

Usage: python3 tests/check_tests.py   (from the repository root)
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

def main():
    cases = sorted(f[:-3] for f in os.listdir(HERE) if f.endswith(".in"))
    failed = 0
    for case in cases:
        inp = os.path.join(HERE, case + ".in")
        exp = os.path.join(HERE, case + ".out")
        out = os.path.join("/tmp", case + ".got")
        r = subprocess.run(
            [sys.executable, os.path.join(ROOT, "main.py"), inp, out],
            capture_output=True, text=True)
        if r.returncode != 0:
            print(f"{case}: CRASH rc={r.returncode}\n{r.stderr}")
            failed += 1
            continue
        with open(exp) as fh:
            want = fh.read()
        with open(out) as fh:
            got = fh.read()
        if got.split() == want.split():
            print(f"{case}: OK")
        else:
            print(f"{case}: MISMATCH")
            failed += 1
    print("FAILURES:", failed)
    return 1 if failed else 0

if __name__ == "__main__":
    raise SystemExit(main())
