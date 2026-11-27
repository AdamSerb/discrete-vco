#!/usr/bin/env python3
"""Numerical check of the discrete 1 V/oct VCO (no SPICE needed).

Models the exponential converter (Q1/Q2 + CV divider + Rtc), the constant-current
integrator and the hysteresis comparator, and prints frequency and tuning error.
Run:  python3 model/check_design.py
"""
import math, os
import numpy as np

K_OVER_Q = 8.617333e-5          # V/K
# --- design values (same as spice/vco_core.cir) ---
V5, R_IREF = 5.0, 3.3e6 + 500e3  # 3.3M + trimmer at 500k
R_TOP, R_TRIM, R_TC = 100e3, 10e3, 2e3   # CV divider (trimmer at mid travel)
TC_RTC = 3.5e-3                  # +3500 ppm/degC
C_INT = 1e-9
RS, RH = 39e3, 100e3             # comparator hysteresis
R_A, R_B = 33e3, 82e3            # reference divider from +5 V
VOH, VOL = 12.0, 0.0             # comparator output levels

def thresholds():
    vref = V5 * R_B / (R_A + R_B)
    up = vref * (RS + RH) / RH - VOL * RS / RH
    down = vref * (RS + RH) / RH - VOH * RS / RH
    return vref, up, down

def freq(cv, temp_c=25.0, compensated=True):
    vt = K_OVER_Q * (temp_c + 273.15)
    rtc = R_TC * (1 + (TC_RTC * (temp_c - 25.0) if compensated else 0.0))
    vb = cv * rtc / (R_TOP + R_TRIM + rtc)
    iref = V5 / R_IREF
    i2 = iref * math.exp(vb / vt)
    _, up, down = thresholds()
    return i2 / (C_INT * (up - down))

def cents_error(cv, **kw):
    ideal = freq(0.0, **kw) * 2 ** cv
    return 1200 * math.log2(freq(cv, **kw) / ideal)

if __name__ == "__main__":
    vref, up, down = thresholds()
    print(f"Vref = {vref:.3f} V, ramp thresholds: {down:.3f} V -> {up:.3f} V (dV = {up-down:.3f} V)")
    print(f"Iref = {V5/R_IREF*1e6:.3f} uA\n")
    print(" CV(V)   f(Hz) @25C   err(cents) 25C   err 35C comp.   err 35C no comp.")
    for cv in range(-5, 6):
        print(f"{cv:+5d} {freq(cv):11.1f} {cents_error(cv):13.1f} "
              f"{cents_error(cv, temp_c=35):15.1f} {cents_error(cv, temp_c=35, compensated=False):17.1f}")
    try:
        import matplotlib; matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        cvs = np.linspace(-5, 5, 201)
        out = os.path.join(os.path.dirname(__file__), "..", "docs")
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.semilogy(cvs, [freq(c) for c in cvs]); ax.set_xlabel("CV (V)"); ax.set_ylabel("f (Hz)")
        ax.set_title("Frequency vs control voltage"); ax.grid(True, which="both", alpha=.3)
        fig.tight_layout(); fig.savefig(os.path.join(out, "f_vs_cv.png"), dpi=140); plt.close(fig)
        fig, ax = plt.subplots(figsize=(6, 4))
        for t, comp in ((25, True), (35, True), (35, False)):
            ax.plot(cvs, [cents_error(c, temp_c=t, compensated=comp) for c in cvs],
                    label=f"{t} C, {'with' if comp else 'without'} Rtc")
        ax.set_xlabel("CV (V)"); ax.set_ylabel("tuning error (cents)"); ax.legend(); ax.grid(alpha=.3)
        ax.set_title("Tracking error"); fig.tight_layout()
        fig.savefig(os.path.join(out, "tracking_error.png"), dpi=140)
    except ImportError:
        pass
