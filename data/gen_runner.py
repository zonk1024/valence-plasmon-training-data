#!/usr/bin/env python3
"""Generate all 8 Plasmon training batches by running individual generators."""
import subprocess, sys, os

BASE = os.path.dirname(os.path.abspath(__file__))
scripts = [f"gen_b{i}.py" for i in range(6, 14)]
# Actually we'll use gen_b6..gen_b13 for our 8 files

for s in scripts:
    p = os.path.join(BASE, s)
    if os.path.exists(p):
        print(f"Running {s}...")
        r = subprocess.run([sys.executable, p], cwd=BASE)
        if r.returncode != 0:
            print(f"  FAILED: {s}")
    else:
        print(f"  Skipping {s} (not found)")
