# Discrete 1 V/oct VCO (CEM3340-style)

A voltage-controlled sawtooth oscillator built from discrete parts, as a replacement for the hard-to-find
CEM3340. It is a functional equivalent, not a copy of the chip's die: same architecture (exponential converter,
current-charged integrator, hysteresis comparator, reset), with sawtooth, square (PWM) and triangle outputs.

![Frequency vs CV](docs/f_vs_cv.png)

## Status

| Item | State |
|---|---|
| Design maths (`model/check_design.py`) | Run, results below |
| SPICE netlist (`spice/vco_core.cir`) | Written, **not yet simulated** |
| Proteus project | Not included, see `proteus/BUILD_IN_PROTEUS.md` |
| Hardware | Not built |

If you simulate it, please open an issue or pull request with the result and any fixes.

## Block diagram

```
CV -> summer -> exponential converter (Q1/Q2, Rtc) -> I_out -> integrator (C = 1 nF) -> ramp
                                                                   ^                      |
                                                    reset (Q3) <---+---- comparator <-----+
ramp -> shaping -> saw / PWM square / triangle
```

## Key numbers

* f = I / (C x dV), with C = 1 nF and dV = 4.68 V (ramp from 0.28 V to 4.96 V)
* Iref = 5 V / 3.8 M = 1.32 uA, giving 281 Hz at CV = 0 V
* 1 V on CV becomes 17.9 mV on the base of Q2 (2 k / 112 k), which is VT x ln 2 at 25 C
* Range: CV from -5 V to +5 V gives about 8.7 Hz to 9.1 kHz

## Repository layout

* `model/check_design.py`: numerical model of the exponential converter, integrator and temperature drift (needs numpy and matplotlib for the plots)
* `spice/vco_core.cir`: full netlist and test bench, standard SPICE3 syntax
* `proteus/BUILD_IN_PROTEUS.md`: parts list, wiring and simulation setup for Proteus
* `tools/analyze_csv.py`: measures frequency and tuning error (in cents) from an exported transient trace
* `docs/`: plots produced by the model

## Run the checks

```
python3 model/check_design.py
ngspice -b spice/vco_core.cir        # or open the file in LTspice
python3 tools/analyze_csv.py trace.csv
```

## Model results (25 C, trimmer at mid travel)

| CV | -2 V | -1 V | 0 V | +1 V | +2 V | +3 V |
|---|---|---|---|---|---|---|
| f (Hz) | 70.0 | 140.3 | 281.2 | 563.4 | 1128.9 | 2262.0 |
| error (cents) | -6.5 | -3.3 | 0 | +3.3 | +6.5 | +9.8 |

The 3.3 cents per octave is a scale error that the 1 V/oct trimmer removes.
Without the +3500 ppm/degC resistor, a 10 C warm-up detunes the oscillator by about 36 cents per octave in the model.

## Known limits

* The reset takes time, so the real oscillator runs flat at high frequency. The model ignores this.
* Q1 and Q2 are ideal and matched in simulation. Real hardware needs an SSM2210, LM394 or THAT340.
* The op-amp and comparator in the netlist are generic macro models, not the TL072 or LM311 vendor models.
* The square output in the netlist swings +/-12 V. The hardware clips it to +/-5 V with zeners.

## License

MIT, see `LICENSE`.
