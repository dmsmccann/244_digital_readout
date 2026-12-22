# 80315 display scan and loading

[Board wiring](../../../../80315_display_board.md) ·
[Bench checklist](../../../../bench/80315/README.md) ·
[Python runner](../../../tools/run_80315_operation.py)

![Simulated 12.3456 display and timing](display.png)

Read the plot vertically. At 0.6 ms, D5 selects the second digit from the
left. The high segment lines spell 2. The point draws current for that
slot only. The lower right plot expands the transition to the next digit.

## Reproduce the study

From the project root on Windows with Python 3, NumPy 2, Matplotlib and
KiCad 10 including ngspice, run the following with assertions enabled.
Set KICAD_BIN to the KiCad bin directory for a nonstandard installation.

```powershell
python -B spice/tools/run_80315_operation.py
```

The runner reuses the [244 scan fixture](../../../tools/run_244.py)
and exports the current root SPICE netlist. It inserts a zero-volt
ammeter into each of 42 segment cathodes and the one connected point.
At 25 °C the switched source is 13.8 V and the separate ideal Mostek
supply is 11 V. LOAD stays high, STORE low and the count input low.
C1 is represented as 1000 µF. Only the display, switching and selected
logic parts are present. The 13.8 V feed includes switch and capacitor
effects and excludes the separate logic source. These results cannot
establish complete instrument current or RF counting performance.

The first four rows use the exported programming network. The last four
hold S1 in COUNT and substitute ideal strobe-derived BCD inputs at
IC14-3 pins 11–14, retaining 100 kΩ loads on the disconnected matrix.
These are test patterns independent of the RF input. Read words as six
characters including leading zeros. The underscore denotes a dark digit.

| Position or test | Word | Front view | Mean feed (mA) | Peak feed (mA) |
| --- | --- | --- | ---: | ---: |
| 1.8–2.0 | 893000 | `_9.3000` | 208.77 | 288.55 |
| 3.5–7.5 | 910000 | `_1.0000` | 188.97 | 255.34 |
| 14–30 | 090000 | 09.0000 | 257.38 | 288.63 |
| COUNT | 000000 | 00.0000 | 257.37 | 288.63 |
| Mixed digits | 123456 | 12.3456 | 198.05 | 252.74 |
| Remaining numerals | 789012 | 78.9012 | 211.04 | 327.95 |
| Two strokes | 111111 | 11.1111 | 98.77 | 128.55 |
| Seven strokes | 888888 | 88.8888 | 296.38 | 328.00 |

The factory no-input table gives 89.3000 and 91.0000 for the two lower
bands. S1D removes the first digit in the saved wiring. Verify that
contact and the physical display before treating either as faulty.

## Timing and current checks

The behavioral model assumes 2.5 kHz steps and a 5 µs blank. It does
not derive either from measured C14-2 or device switching times. Each run
lasts 4.8 ms. Measurements use the second 2.4 ms frame. At every slot
center the runner checks the selected logic strobe, the expected strokes
above 10 mA, the point and less than 0.1 mA total in each unselected
digit. Strobe duration above 5.5 V must be within 1 µs of 395 µs.
These are simulation checks. All 48 slots passed.

| LED in 12.3456 | Mid-slot mA | Peak mA | Frame mean mA |
| --- | ---: | ---: | ---: |
| Red DS15-5 a | 40.531 | 40.557 | 6.675 |
| DS15-5 point | 34.070 | 34.452 | 5.624 |
| Green DS15-1 a | 40.077 | 40.086 | 6.600 |
| DS15-1 b, commanded off | 0 | 17.998 | 0.0007 |

A short pulse can have a substantial peak and very little integrated
current. The last row illustrates why the slot centers alone cannot
rule out ghosting. The modeled LED junctions and PN3638 proxy have no
verified optical or switching response for this unit.

Overlap is the integrated time with **two or more packages each above
1 mA** summed LED current. For 123456 it totals 0.580 µs per frame
with a 0.5 µs maximum step and 0.575 µs with 0.1 µs. Both runs give
198.049 mA mean feed. The largest secondary current occurs at different
edges in the two runs. Treat the exact peaks as approximate. A falling
strobe can leave current in the outgoing digit even before another turns
on. The unstrobed peak includes this tail. It is distinct from overlap.

## Data files

- [Slots](slots.csv) records strobes before S1D and LED currents after
  switching. [LEDs](leds.csv) gives each connected junction's mid-slot,
  peak and time-weighted mean current.
- [Loading](loading.csv) and the [finer repeat](resolution.csv) give
  source current and switching metrics. Peak values use solver samples.
- [Frame](scan.csv) gives 1 µs plot samples, with D and s columns in
  volts. [D5 to D4](transition.csv) retains adaptive solver samples
  relative to the 800 µs slot boundary.
- [Coarse](overlap_0.5.csv) and [fine](overlap_0.1.csv) excerpts center
  on each run's largest second-highest digit current. Columns DS6 through
  DS1 are summed LED currents in mA. Time is relative to frame start.
