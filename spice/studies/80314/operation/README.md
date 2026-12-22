# 80314 operating measurements

See the [board explanation](../../../../80314_logic_board.md) and
[bench checklist](../../../../bench/80314/README.md). This is a simulation
study of the saved 80314 circuit. No physical readings are claimed.

## Repeat the study

Use Python 3 with NumPy and Matplotlib and the ngspice shared library
supplied with KiCad 10. On Windows set KICAD_BIN if KiCad is installed
outside the default Program Files location. From the project root run

```powershell
python -B spice/validate_80314.py
python -B spice/tools/run_80314_operation.py
```

The [runner](../../../tools/run_80314_operation.py) exports the root schematic
to a temporary file and identifies nets by model terminals. It runs the
complete board for DC bias and extracts smaller circuits for frequency
and timing work. The digital tests in the [validator](../../../validate_80314.py)
also cover the three programmed presets, rollover and display hold.
The study regenerates CSV data and both plots in this folder.

## DC loading

[Bias sweep](bias.csv) lists volts unless a column specifies mA. The
supply spans 11, 12, 13, 13.8 and 14 V. Each point includes paired
Mostek and TTL current sinks of 10/15, 20/25 and 40/40 mA. These
approximate unmodeled package current. The Mostek data book V-26 gives
20 mA typical excluding segments and a 40 mA limit. TTL load is a
scenario estimate. Clock bias is additional. The 80315 display, switched
wiring, source resistance and current pulses are absent.

At 13.8 V and the middle load, the estimated Zener current is 39 mA.
At 12 V it falls to 3.05 mA. At 11 V the Zener drops out of regulation,
leaving 10.06 V at 20 mA or 9.12 V at 40 mA. Check the supply under
load before diagnosing the Mostek part. Do not infer total unit current
from these fixtures.

The regulator envelope predicts 5.29 V at COMP versus 6.5 V in the
manual. The approximate inverter biases give 6.90 V on both oscillator
pins. Neither model is fitted for those internal voltages. The ideal
UP/DN input draws no bias current. DNM entries in the factory table
remain DNM even where the model reports a DC operating point.

## Input network and prescaler

The drawing specifies a 20-turn winding with a core indication. Its
dimensions and permeability are unknown. As a low-confidence starting
point, use a 6.35 mm diameter and 5.08 mm winding length. These are
assumed dimensions. Using [Wheeler's single-layer air-core approximation](https://www.worldradiohistory.com/BOOKSHELF-ARH/Technology/Technology-Handbooks/Radio-Engineer%27s-Handbook-1-A.pdf#page=63)
with radius and length in inches gives

```text
L (µH) = r² N² / (9r + 10 length)
       = 0.125² × 20² / (9 × 0.125 + 10 × 0.2) = 2.0
```

The 0.5–50 µH sweep explores smaller geometry and possible magnetic
loading. It is not a tolerance interval. Each case includes estimated
0.5 Ω DC resistance, 2 pF parallel capacitance and 5 pF at CKA.
There is no fitted frequency-dependent core loss. The base network
uses the standard TTL equivalent circuit on [TI SDLS940A page 4](../../../../datasheets/TI_SN7490A_SDLS940A.pdf#page=4)
with 2.5 kΩ at CKA and 6 kΩ on RESET. Transistor and diode parameters
are approximate. The counter's 1.4 V switching threshold is idealized.

- [AC response](ac.csv) gives small-signal V/V from 1 to 22 MHz with
  0 or 10 pF additional probe capacitance. The loaded amplifier limits
  at large signal. Do not scale this curve to predict the clipped swing.
- [Short RF sweeps](rf.csv) use 100 mV RMS at INPUT, 13.8 V supply,
  5.14 V TTL, 40 cycles and the last 10 cycles for peak-to-peak values.
  At 21 MHz and 8 µH, adding 10 pF lowered the clock swing from
  2.17 to 1.82 Vpp. The short sweep compares cases during settling.
- [Connected chain](chain.csv) drives the same RF circuit through the
  SN7490A model for 60 µs per frequency with reset low, 2 µH and no
  added probe. The last 10 µs supply the board table. Frequency comes
  from median rising-edge spacing at 1.4, 2 and 6 V for CKA, QA and QD.
  The [10 MHz trace](prescaler.csv) shows the last 2.1 µs. The QD
  model releases to R14-6. Its high voltage and edge shape depend on
  the actual output and cable load. Check the ratio first.

## Gate, transfer and reload

[Timing sweep](timing.csv) starts 100 µs before a nominal Q20 rising
edge and uses the board's RC parts and a modeled TTL reset load.
The internal phase initialization saves the preceding 99.9 ms. The
separate validation run measures a complete Q20 period. The divider's
nominal clock is independent of the crystal sweep. At 13.8 V the
[time trace](pulse.csv) starts with TP14-1 low. Time zero is its rising
half-supply crossing. Pulse widths use half-supply crossings before
plot resampling. The idealized L14-2/C14-17 supply filter has little
damping, so small simulated ripples are uncertain.

| Supply | STORE low | LOAD high |
|---:|---:|---:|
| 11 V | 48.9 µs | 4.96 ms |
| 12 V | 50.6 µs | 5.14 ms |
| 13.8 V | 53.3 µs | 5.42 ms |
| 14 V | 53.6 µs | 5.46 ms |

Scaling both timing capacitors to 80% and 120% at 13.8 V yielded
42.9–63.0 µs and 4.35–6.52 ms. This sensitivity exercise excludes
part-to-part one-shot variation. The onsemi equation is approximate,
especially for the long second pulse. The validator's 13 V test uses
a separate stiff supply and gives 51.4 µs and 5.30 ms.

## Trimmer and open checks

[Passive crystal sweep](trim.csv) finds the peak of impedance across
Y14-1 including C14-14, C14-15 and an estimated 3 pF of stray capacitance.
The grid spacing is 1 Hz. The model uses 5.24288 MHz series resonance,
40 Ω, 5 pF shunt and Q of 80,000. The peak falls 1,371 Hz across
5–60 pF. The active inverter, R14-15 and R14-16 are excluded from this
passive test. Neither that shift nor the midpoint frequency establishes
the real adjustment range. Use a known signal for calibration.

Next measure the actual winding and its resistance, input sensitivity,
clock swing with a known probe load, TP14-1 period and the two pulse
widths. Crystal startup, full-duration RF counting with analog drive,
mode-switch wiring and display loading still require separate checks.

[Simulated oscilloscope traces](scope.png) · [Parameter sweeps](sweeps.png)
