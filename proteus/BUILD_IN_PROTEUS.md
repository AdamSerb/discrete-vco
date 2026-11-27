# Building the VCO in Proteus (ISIS)

Proteus cannot import a SPICE netlist as a schematic, so the circuit is drawn by hand in ISIS.
The source of truth for every connection is `spice/vco_core.cir`: each line there is one part,
and the node names (`NC1`, `NEM`, `NRAMP`, ...) are the net labels to place on the wires.

This guide was written without access to Proteus, so check library part names against your version.

## 1. Parts

| Netlist element | Proteus part | Value / note |
|---|---|---|
| `Q1`, `Q2` | `2N3904` (two identical parts) | Proteus matches them perfectly. In real hardware use an SSM2210 or LM394. |
| `Q3` | `2N3904` | Reset transistor. |
| `XA1A`, `XA1B`, `XA2`, `XA3`, `XA4` | `TL072` (2 op-amps per package) | Connect +12 V and -12 V to the supply pins. |
| `XU1`, `XU2` | `LM311` | XU1: supply +12 V, GND pin and pin 1 at 0 V, pin 4 at 0 V in simulation. Output pulled up through 2.2 k to +12 V. |
| Resistors | `RES` | Values as in the netlist. Set `RTC` to 2 k and add the property `TC1=3.5e-3` (Edit Properties, other properties). |
| `CINT` | `CAP` | 1 nF. Use an ideal capacitor. |
| `CA2` | `CAP` | 30 pF. |
| Supplies | `BATTERY` or a DC generator | +12 V, -12 V, +5 V, -5 V. Ground terminal on 0 V. |
| `VCV` | DC generator | Set 0, 1, 2, 3 V one run at a time. A `PWLIN`/piecewise generator can replace it if your version has one. |

## 2. Wiring by block

Follow the netlist. The core of each block:

1. **Summer (Block 1).** `CVIN`, `NCO`, `NFI` each go through 100 k, 100 k and 1 M into the inverting input of A1a. A1a feeds A1b, whose output is `CVP`.
2. **Exponential converter (Block 2).** `CVP` goes through 100 k and a 10 k trimmer to `NB2`, with 2 k (`RTC`) from `NB2` to ground. Q1 base is at ground, Q1 collector is `NC1`, and Q1 and Q2 emitters are joined at `NEM`. A2 has `+` at ground, `-` at `NC1`, output at `NEM`. Iref is 3.3 M + 500 k from +5 V into `NC1`. Q2 collector (`NC2`) is the integrator input.
3. **Integrator, comparator and reset (Block 3).** A3 has `+` at ground, `-` at `NC2`, output `NRAMP`, with 1 nF between `NRAMP` and `NC2`. Q3 has its collector on `NRAMP`, emitter on `NC2`, and base on `NQB`, which comes from the comparator output through 10 k. The comparator `+` input (`NY`) takes `NRAMP` through 39 k and its own output through 100 k. Its `-` input (`NREF`) is the 33 k / 82 k divider from +5 V.
4. **Shaping (Block 4).** A4 inverts and offsets the ramp (47 k in, 100 k feedback, 82 k from -5 V). XU2 compares `NSAW` with the pulse-width voltage `NPW`.

## 3. Simulation setup

1. Place an **Analogue** graph (Graph Mode, left toolbar), then drag the probes `CVP`, `NRAMP`, `NCMP` and `NSAW` onto it.
2. Right-click the graph, choose **Edit Graph**, and set the stop time to 100 ms for a CV of 0 V (about 28 cycles at 281 Hz).
3. Press the space bar (or right-click, **Simulate Graph**).
4. Repeat for CV = 1, 2, 3 V. Measure the period on the `NRAMP` trace.

If Proteus reports a timestep error, set the maximum step to 2 µs in **System, Set Animation Options, SPICE Options**, and raise `GMIN` to 1e-12.

## 4. What the results should be

From `model/check_design.py` (ideal numbers):

| CV | 0 V | +1 V | +2 V | +3 V |
|---|---|---|---|---|
| f (Hz) | 281 | 563 | 1129 | 2262 |

The ramp should swing between about 0.3 V and 5 V. The tuning is a few cents sharp per octave with the 10 k trimmer at mid travel. Adjust the trimmer until 1 V gives exactly 2 ×.
