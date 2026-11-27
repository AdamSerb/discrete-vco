#!/usr/bin/env python3
"""Measure the VCO frequency and tuning error from an exported transient trace.

Input: CSV with a header row and columns  time, cv, ramp   (volts, seconds), as exported
from ngspice (wrdata), LTspice (File > Export data) or a Proteus graph.

Usage: python3 tools/analyze_csv.py trace.csv [--col-time 0 --col-cv 1 --col-ramp 2]
"""
import argparse, csv, math
import numpy as np

p = argparse.ArgumentParser()
p.add_argument("csv")
p.add_argument("--col-time", type=int, default=0)
p.add_argument("--col-cv", type=int, default=1)
p.add_argument("--col-ramp", type=int, default=2)
p.add_argument("--level", type=float, default=2.5, help="rising threshold crossing (V)")
a = p.parse_args()

rows = []
with open(a.csv) as fh:
    for r in csv.reader(fh):
        try:
            rows.append([float(x) for x in r])
        except ValueError:
            continue  # header
d = np.array(rows)
t, cv, ramp = d[:, a.col_time], d[:, a.col_cv], d[:, a.col_ramp]

crossings = t[1:][(ramp[:-1] < a.level) & (ramp[1:] >= a.level)]
periods = np.diff(crossings)
cv_at = np.interp(crossings[1:], t, cv)

print(" CV(V)   f(Hz)   cycles")
f0 = None
for level in sorted(set(np.round(cv_at, 1))):
    sel = periods[np.round(cv_at, 1) == level]
    if len(sel) < 3:
        continue
    f = 1.0 / np.median(sel[1:])  # skip the first cycle after a CV step
    if level == 0:
        f0 = f
    err = "" if f0 is None else f"  err {1200*math.log2(f/(f0*2**level)):+.1f} cents"
    print(f"{level:+6.1f} {f:8.1f} {len(sel):7d}{err}")
