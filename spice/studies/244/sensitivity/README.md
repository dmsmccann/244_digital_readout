# Ten-Tec Model 244 • RF input sensitivity

[System studies](../README.md) · [80314 logic board](../../../../80314_logic_board.md) ·
[Bench procedure](../../../../bench/80314/README.md#measure-rf-sensitivity) ·
[Python runner](../../../tools/run_244_sensitivity.py)

**100 mV RMS at INPUT (C14-12 pin 2) gave correct divide-by-ten operation at all
12 nominal test frequencies.** The weakest margin was at 5 MHz. With
the estimated 2 µH winding, 75 mV RMS failed there and 80 mV passed.
At 80 mV the highest modeled clock voltage was only 1.412 V, about
12 mV above the model threshold. Treat the boundary as a bench test
region. Actual sensitivity depends on the coil, gain, TTL input and load.

![Passing input levels, loading, gain compression and threshold crossings](sensitivity.png)

## Where the divider starts counting

The [60 µs runs](confirmation.csv) check the final 100 RF periods.
Each row below gives adjacent **tested** levels for the baseline circuit.
The true transition could lie anywhere between them. The ideal source
drives the board directly in these runs.

| Input frequency (MHz) | Last failure (mV RMS) | First pass (mV RMS) |
| --- | ---: | ---: |
| 5 | 75 | 80 |
| 7 | 60 | 75 |
| 9, 10 | 50 | 60 |
| 12.5, 12.7, 14, 15, 16.5, 19 | 40 | 50 |
| 21, 22 | 40 | 50 |

Ten-Tec's [Model 244 manual](../../../../literature/Ten-Tec%20Model%20244%20Digital%20Readout.pdf),
printed p. 2 (PDF 3), calls for input above 75 mV above 1 MHz and
describes a higher requirement at 50 kHz. The study covers 5–21 MHz
radio input and the 22 MHz COUNT reference. The low-frequency COUNT
range is outside this sweep. Keep using the factory input guidance.

### Missed edges and settling

Of 480 short runs, 235 passed and 245 missed at least one clock edge.
No extra falling edges were detected with the clean sine source.
For example, at 19 MHz and 40 mV the short screen found just three
falling edges in 50 periods. At 21 and 22 MHz, 40 mV initially passed
the short screen. In the longer, finer runs the peaks were 1.395 and
1.399 V respectively and both missed all 100 expected edges. Both
duration and step size changed, so this comparison cannot isolate the
cause. The longer run determines the reported bracket.

At 21 MHz, raising the drive fivefold from 100 to 500 mV increased
IC14-1 pin 8 swing only from 2.29 to 2.74 Vpp. The amplifier is limiting.
A taller input sine no longer produces a proportional output. See the
[100 mV](wave_21_100.csv) and [500 mV](wave_21_500.csv) traces.

## Winding, probe and cable

First passing source level in mV RMS from the **100-cycle screen**.
Compare columns at the same frequency. The loading cases have not had
the baseline's longer confirmation runs.

| MHz | 0.5 µH | 2 µH | 8 µH | 2 µH + probe | 8 µH + probe | 2 µH + cable |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | 250 | 80 | 50 | 75 | 50 | 80 |
| 10 | 150 | 60 | 40 | 50 | 40 | 60 |
| 15 | 100 | 50 | 40 | 50 | 40 | 50 |
| 21 | 75 | 40 | 40 | 40 | 40 | 50 |

- **Winding.** The factory drawing gives 20 turns. The
  [80314 study](../../80314/operation/README.md) explains the low-confidence
  2 µH estimate. Each case includes 0.5 Ω winding resistance and 2 pF
  parallel capacitance. The variation is a sensitivity test, not a
  tolerance specification or a recommendation to replace L14-1.
- **Probe.** Add 10 pF at IC14-2 pin 14 to the assumed 5 pF input.
  At 21 MHz with 8 µH and 100 mV drive the CKA swing falls from about
  2.20 to 1.83 Vpp. At 5 MHz with 2 µH the probe lowers the apparent
  threshold. Loading can move the response in either direction.
- **Cable.** Use a 50 Ω source and 100 pF shunt at INPUT (C14-12 pin 2). At 21 MHz,
  100 mV open circuit delivered about 83 mV at the board. This is a
  lumped example. Cable length, impedance discontinuities, reflections
  and installed harness losses were not measured. Plot markers are
  shifted slightly sideways to separate coincident levels.

## What a pass proves

The [runner](../../../tools/run_244_sensitivity.py) exports the saved
KiCad hierarchy and extracts Q14-1, IC14-1, their bias and coupling
network, L14-1, IC14-2 and R14-6. It uses 13.8 V, a fixed 5.14 V TTL
rail, estimated TTL loading and reset held low. The
[MC1350 model](../../../models/MC1350.sub) has approximate gain and
parasitics. The [SN7490A model](../../../models/SN7490A.sub) switches
at an idealized 1.4 V. Timing and noise margin in hardware may differ.

The test bins falling CKA edges by RF phase, then checks QD rising
crossings at 6 V. A pass requires one fall per RF period, exactly one
QD rise per ten input periods over the window, and every measured QD
period within 1% of ten RF periods. This last limit is a simulation
consistency check. A blank width or spacing entry means insufficient
pulses. Missed and extra counts refer to CKA edges.

At 21 MHz and 100 mV, QD pulses were about 95 ns high. The
[Mostek timing comparison](../bands/README.md#counter-timing-needs-a-bench-check)
explains the 325 ns minimum and the 1.5 MHz rating. Correct division
alone cannot establish reliable capture by IC14-3, a stable 100 ms
measurement or the sensitivity of a physical unit.

## Reproduce and inspect

Run from the project root with Python 3, NumPy 2, Matplotlib and KiCad
10 with ngspice. Use KICAD_BIN for a nonstandard installation. Keep
assertions enabled. Four worker processes run independent circuits.

```powershell
python -B spice/tools/run_244_sensitivity.py
```

- [Screen](screen.csv) uses 15 levels from 5 to 500 mV RMS per case,
  32 nominal steps per RF period and the last 50 of 100 periods.
- [Confirmation](confirmation.csv) contains 47 baseline runs with
  60 nominal steps per period. Each starts independently. The runner
  fills gaps if the lowest passing screen level fails the longer test.
- [Thresholds](thresholds.csv) gives both brackets, actual input RMS,
  peak CKA voltages and pulse widths at 100 mV. The adjacent levels
  are source settings. Small differences in recovered RMS with ideal
  drive arise from interpolation.
- Wave files give the final 20 periods with time in ns and voltages at
  INPUT (C14-12 pin 2), IC14-1 pins 4 and 8, CKA and QD. Compare [5 MHz at 75 mV](wave_5_75.csv)
  with [80 mV](wave_5_80.csv) or [10 MHz at 50 mV](wave_10_50.csv)
  with [60 mV](wave_10_60.csv).
