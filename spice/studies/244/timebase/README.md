# Ten-Tec Model 244 • Time base and calibration

[System studies](../README.md) · [80314 circuit](../../../../80314_logic_board.md) ·
[Bench procedure](../../../../bench/80314/README.md#check-the-time-base-before-adjusting-c14-15) ·
[Python runner](../../../tools/run_244_timebase.py)

**A fast clock makes the frequency reading low.** The divider opens
the gate for a fixed number of oscillator cycles. When those cycles
take less time, fewer input pulses reach the counter. Increasing
C14-15 lowered the modeled oscillator frequency and raised the reading.

![Initial growth, crystal loading, frequency error and display steps](timebase.png)

## From crystal frequency to the front panel

Y14-1 runs nominally at 5,242,880 Hz. IC14-5 divides by 1,048,576
to produce 5 Hz at pin 12, TP14-1. The low half spans 524,288 crystal
cycles. The 100 ms nominal gate and divide-by-ten prescaler make
one displayed count worth 100 Hz.

| Clock error | TP14-1 | Gate low | Continuous error at 10 MHz | Example panel |
| ---: | ---: | ---: | ---: | ---: |
| −30 ppm | 4.99985 Hz | 100.003 ms | +300 Hz | 10.0003 |
| 0 ppm | 5 Hz | 100.000 ms | 0 Hz | 10.0000 |
| +30 ppm | 5.00015 Hz | 99.997 ms | −300 Hz | 9.9997 |

The [divider test](divider.csv) runs the exported IC14-5 model for
401 ms at each imposed frequency. It measures two rising and two
falling edges. The measured low intervals agreed with the ideal
calculation within 0.2 µs. An isolated timing source adds solver
breakpoints around the expected edges. It has no board connection.
The model's digital phase clock is independent of its analog inverter.
The test sets FOSC explicitly. A 5 Hz result alone cannot prove that
the crystal starts.

For input frequency F and oscillator frequency f, the gate is
524288 / f seconds. The continuous error in Hz is F × (5242880 / f − 1).
The [drift table](drift.csv) also counts real-valued time intervals
in integer steps. It places the first falling CKA edge half an input
period after reset release. QD rises on falls 8, 18, 28 and so on.
The preset is added modulo 1000000. A different input phase can change
the last digit. The stepped trace illustrates one phase choice.

The error scales with **VFO input frequency**. For example, 12.5 MHz
into either lower band gives about −375 Hz at +30 ppm, even though the
panel reads near 1.8 or 3.5 MHz. The programmed offset stays fixed.
These calculations assume all input pulses are counted. See the
[counter timing limits](../bands/README.md#counter-timing-needs-a-bench-check).

## Will the oscillator start?

The [ngspice transient](envelope.csv) uses the exported oscillator at
13.8 V with C14-15 at 32.5 pF. R14-16 provides 1.8 MΩ feedback from
pin 4 to pin 6. R14-15 connects pin 4 to the 82 pF C14-14 and Y14-1
node through 560 Ω. The other crystal terminal is pin 6. Assume 3 pF
additional capacitance from pin 6 to ground throughout this study.

After establishing DC bias, a single 1 mA, 10 ns current pulse at
the C14-14 node excites the network at 1 µs. Pin 6 oscillation grows
from about 2.07 µV peak at 35 µs to 5.48 µV at 245 µs. The
[two runs](startup.csv) with 1 and 0.5 ns maximum steps give growth
rates near 4,842 and 4,843 per second. The linearized circuit gives
4,920 per second. The transient frequency varies by hundreds of hertz
with solver step. Use these runs for evidence of initial growth only.

The [small-signal sweep](growth.csv) checks all 13 trimmer settings at
20, 40 and 60 Ω motional resistance with fixed motional L and C.
All 39 cases have a growing oscillatory mode. The last column projects
the time from an assumed 1 µV peak to 10 mV using exponential growth.
At midrange and 40 Ω this is about 1.87 ms. This is a seeded model
with an already stable supply. Random noise, cold power-up, time to
full amplitude and the first valid reading still require bench checks.

## What C14-15 can adjust

The factory drawing gives a 5–60 pF trimmer and a 5.24288 MHz crystal.
The original load specification is unknown. Two interpretations of
the same marking give different answers.

| C14-15 | Series reference | Example rated at 30 pF |
| ---: | ---: | ---: |
| 5 pF | 5,245,069 Hz | 5,244,358 Hz |
| 32.5 pF | 5,243,783 Hz | 5,243,073 Hz |
| 60 pF | 5,243,523 Hz | 5,242,813 Hz |

- **Series reference.** The [saved model](../../../models/XTAL5242880.sub)
  uses 5,242,880 Hz as series resonance, 40 Ω, Q = 80,000 and 5 pF
  shunt capacitance. Even at 60 pF the active solution is about
  643 Hz fast. It never reaches the target in this sweep.
- **30 pF reference.** Set the series resonance to about 5,242,170 Hz
  so the lossless parallel resonance with a 30 pF external load and
  5 pF shunt is nominal. Keep Q and resistance fixed. This example
  crosses the target near **50.15 pF**. It illustrates the effect of
  crystal specification. Do not set a physical trimmer by this number.

The [local sweep](calibration.csv) gives about −7.9 Hz of oscillator
shift per pF near the illustrative crossing. That changes the continuous
10 MHz reading by about +15 Hz per pF. The modeled display stays at
10.0000 throughout the ±1 pF test. A single correct display reading
therefore cannot identify the exact calibration point.

### Limits of the active model

The runner solves the nonlinear oscillator separately from the divider.
It uses the [inverter model](../../../models/MC14521B.sub), including
the 120 Ω output resistance, and solves for a periodic state with
the motional capacitor voltage crossing zero. The four state variables
are the two crystal terminal voltages, motional current and motional
capacitor voltage. A periodic solution estimates possible running
frequency. It does not establish that a cold start reaches that state.

The saved inverter has no input protection model. Its unconstrained
periodic solution at midrange reaches roughly −7.7 to +21.5 V on pin 6.
The [trim sweep](trimmer.csv) therefore adds an illustrative smooth
clamp at 0.5 V beyond either rail with 50 Ω slope resistance and
40 mV smoothing. The [comparison](limits.csv) includes no clamp
(coded 0), 50 Ω and 200 Ω. At midrange the 50 Ω assumption changes
frequency by about 48 Hz relative to the unclamped case.

Even with clamping, the series-reference model predicts about 2.86 mW
motional loss at midrange. The representative crystal sheet lists
1 mW maximum and 100 µW recommended. This disagreement makes absolute
drive and pulling estimates uncertain. It does not establish excessive
drive in the actual unit. The [example cycle](cycle.csv) shows the
30 pF case at its calculated crossing. No library model was changed.

## Temperature and calibration

The [representative Jauch sheet](../../../../datasheets/Jauch_HC49-U_representative.pdf)
page 1 lists several temperature stability grades. The
[temperature table](temperature.csv) applies ±10 ppm over 0 to 60 °C,
±30 ppm over −20 to 70 °C and ±50 ppm over −40 to 85 °C as alternative
crystal specifications. They are bounds over each range. The sheet
does not give the drift direction at a particular temperature.
The standard ±30 ppm example corresponds to about ±150 Hz at 5 MHz,
±300 Hz at 10 MHz and ±630 Hz at 21 MHz before display quantization.
These scenarios exclude initial tolerance, aging, trimmer drift and
radio oscillator error. The installed crystal's temperature curve and
the instrument's operating temperature range remain unknown.

For standalone COUNT, Ten-Tec specifies a known frequency standard.
For use with the Model 540 the manual instead describes zero beating
WWV in SB-N. The radio procedure can include error from the radio's
oscillators. See [printed pp. 1–2, PDF 2–3](../../../../literature/Ten-Tec%20Model%20244%20Digital%20Readout.pdf)
and the [bench record](../../../../bench/80314/README.md).

## Reproduction

From the project root on Windows with Python 3, NumPy 2, SciPy,
Matplotlib and KiCad 10 with ngspice, run with assertions enabled.
Set KICAD_BIN for a nonstandard KiCad installation.

```powershell
python -B spice/tools/run_244_timebase.py
```

The runner checks the exported component values and pin mapping before
using the oscillator equations. The [earlier passive study](../../80314/operation/README.md)
measures impedance without inverter feedback. Compare its trend with
the active results while keeping the fixtures distinct.
