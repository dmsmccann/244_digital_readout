# 80316 • How the mode switch loads the counter

[Terminal and diode tables](../../../../80316_mode_switch.md) ·
[Bench checks](../../../../bench/80316/README.md) ·
[Study runner](../../../tools/run_80316_operation.py)

The saved switch network loaded all four expected presets. The test
checked 24 digit slots and 96 individual program levels. All ten
single-open cases lost the expected contribution. The S1A contact map
was inferred from the target words, so agreement establishes consistency
with the reconstruction. Physical continuity remains an independent test.

![Low-band program timing, currents and D5 to D4 transition](programming.png)

## Reading the traces

In the 1.8–2.0 position, follow D6, D5 and D4 across the top panel.
During D6 only program D is high (8). During D5, A joins D (9).
During D4 the chassis diodes drive A and B (3). The next three
strobes see zero. The lower left shows one current per conducting
path, with paired diodes carrying about 105 µA **each** at slot center.
Use the CSV columns to inspect the two currents independently.

| Switch position | Second frame | Preset after LOAD | Latch before STORE | Latch after STORE |
| --- | --- | --- | --- | --- |
| 1.8–2.0 | [Frame 1](frame1.csv) | 893000 | 000000 | 893000 |
| 3.5–7.5 | [Frame 2](frame2.csv) | 910000 | 000000 | 910000 |
| 14–30 | [Frame 3](frame3.csv) | 090000 | 000000 | 090000 |
| COUNT | [Frame 4](frame4.csv) | 000000 | 000000 | 000000 |

The latch contains six digits even when S1D blanks the leading one.
Each frame file contains 1 µs samples of D6 through D1 and pa through
pd in volts, then eight anode currents in µA. Use [slots.csv](slots.csv)
for center levels, conducting diodes and the decade read 1 µs after its
slot. Values in the decoded and held columns agreed for all 24 slots.

### Why the falling edge matters

[Mostek MK50398N](../../../../datasheets/Mostek_MK50398_50399_1980.pdf)
V-24 (PDF 2) specifies LOAD high at least 2 µs before a selected
strobe rises and BCD data valid through its falling edge. At VSS = 11 V
and VDD = 0 V, V-26 (PDF 4), note 3, gives the special counter BCD
high limit of VSS − 3.5 V, or 7.5 V minimum. Low is at most
0.2 × VSS, or 2.2 V. The model internally switches at 5.5 V.
The external checks use the two data sheet limits.

At the [D5 to D4 handoff](handoff.csv), program D is still near
7.44 V when D4 rises. The model briefly decodes 9 before settling on
3. About 19.1 µs after D4 rises, D is below 2.2 V. The slowest case
across all modes was A entering D4 on 3.5–7.5, about 20.0 µs into
395 µs of active time. The assumed 100 kΩ and 150 pF alone give a
15 µs time constant. Probe capacitance and actual pull-downs matter.

[Margins](margins.csv) gives the first and last active solver samples.
Margin is high voltage minus 7.5 V or 2.2 V minus low voltage at the
last active sample. High levels near 10.46 V left about 2.96 V and lows
near zero left about 2.20 V. Settling time runs from the first active
sample to the first sample that stays valid for the rest of the strobe.
Allow roughly 1 µs resolution. The ideal strobe drivers and simplified
pull-downs preclude a hardware noise guarantee.

## Single open diodes

Each [fault run](opens.csv) adds 1 TΩ in series with one anode, only
in positions using that diode. Leading zeros are significant. These
are internal words. Another break on the same branch can look identical.

| Open | 1.8–2.0 | 3.5–7.5 | 14–30 |
| --- | --- | --- | --- |
| D16-1 | 093000 | — | — |
| D16-2 | — | 110000 | — |
| D16-3 | — | 810000 | — |
| D16-4 | — | 900000 | — |
| D16-5 | 883000 | — | 080000 |
| D16-6 | 813000 | — | 010000 |
| Chassis D1 | 891000 | — | — |
| Chassis D2 | 892000 | — | — |

## Reproduce the study

Run from the project root using Python 3, NumPy 2, Matplotlib and
KiCad 10 with ngspice. Set KICAD_BIN for a nonstandard installation.
Leave Python assertions enabled.

```powershell
python -B spice/tools/run_80316_operation.py
```

The [244 fixture](../../../tools/run_244.py) exports the live hierarchy
and keeps the display, program network and Mostek model. Both
[switch A/B](../../../models/S244_AB.sub) and
[switch C/D/E](../../../models/S244_CDE.sub) use the same position,
50 mΩ closed and 1 TΩ open. OFF is a separate DC check requiring less
than 1 µV across a 100 Ω load on the switched feed. The
[1N4154 model](../../../models/1N4154.lib) uses a library fit.
See the [Fairchild data sheet](../../../../datasheets/Fairchild_1N4154_DiscretePowerAndSignal_1998.pdf)
for device identification. Zero-volt sources measure forward current.

At 25 °C use 13.8 V switched supply input and ideal 11 V logic with
no count pulses. The [sequence](sequence.csv) starts LOAD at 100 µs
for 5.42 ms, after D6 has already started. D5 loads first, then D4,
and D6 gets its turn in the next frame. The register holds 893000 at
5.9 ms. A 53 µs active-low STORE starting at 6 ms transfers the word.
This compressed test uses widths from the [80314 study](../../80314/operation/README.md)
and deliberately omits the intervening RF count. It does not reproduce
the full 200 ms cycle, mechanical rotation, bounce or startup.
