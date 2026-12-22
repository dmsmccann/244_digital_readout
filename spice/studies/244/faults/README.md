# Model 244 • Fault diagnosis simulations

[Bench symptom guide](../../../../bench/244/README.md) ·
[Study runner](../../../tools/run_244_faults.py) · [System index](../README.md)

A plausible number on the panel can conceal a fault. The most useful
comparison is between the RF signal, the count transferred to the
latch and the strokes that actually light. These tests introduce one
change at a time in temporary ngspice circuits. The project schematics
and device libraries stay unchanged.

## Display and mode switch

![Healthy and failed displays decoded from simulated LED currents](faults.png)

The leftmost position is DS15-6. The rightmost is DS15-1. In COUNT,
the [display fixture](../../80315/operation/README.md) supplies a known
word so display faults can be examined independently of RF counting.
The 18.8888 example is a forced word. Reliable capture at that RF
frequency is an open [timing question](../bands/README.md#counter-timing-needs-a-bench-check).

| Injected fault | Panel | Evidence that distinguishes it |
| --- | --- | --- |
| Q15-4 collector open | 10.0000 | The latch still holds 188888. The g command rises to about 10.8 V for an 8, but all middle strokes lose current. |
| DS15-4 g lead open | 18.0888 | Only the middle stroke of DS15-4 is missing. |
| Q15-17 collector open | `18._888` | D4 reaches 11 V at IC14-3 pin 21 while all DS15-4 segment currents vanish. |
| S1D COUNT throw open | `_8.8888` | Logic D6 reaches 11 V at pin 23. J15-13 reaches only 0.28 V at slot center. |
| R15-21 open | `188888` | All six numerals remain correct. The point alone disappears. |
| Q15-4 collector-emitter short | 88.8888 | With 000000 latched and g commanded low, the short sinks current through each middle stroke. |

[Panel readings](display.csv) include both control patterns. The
[48 slot measurements](segments.csv) use the second frame and a 10 mA
threshold per segment. The runner verifies each latch before decoding
the cathode currents. An underscore marks a dark digit. An absent
point is distinct from a dark digit. The drawings show electrical
selection, not predicted brightness.

### A hidden program error

In the [preset test](presets.csv) the 3.5–7.5 position normally loads
910000. During D6 and D5, A is about 10.46 V. Removing one diode
changes one of these two samples. The last columns below add 125000
counts for a 12.5 MHz input, wrap at one million and suppress DS15-6.

| Case | A at D6 | A at D5 | Simulated preset | Calculated word | Predicted panel |
| --- | --- | --- | --- | --- | --- |
| Healthy | High | High | 910000 | 035000 | 3.5000 |
| D16-4 open | High | Low | 900000 | 025000 | 2.5000 |
| D16-3 open | Low | High | 810000 | 935000 | 3.5000 |

The third row is invisible on the saved lower-band display. Probe
J16-1 during D6 at J16-3 to find it. Verify the physical switch and
the [inferred S1A wiring](../../../../80316_mode_switch.md) before
drawing a conclusion. The [80316 study](../../80316/operation/README.md)
covers all ten active diode and mode combinations.

## RF, divider and reset

The [RF tests](rf.csv) use the exported 80314 front end and SN7490A,
13.8 V supply, 5.14 V TTL, estimated 2 µH L14-1 and a 10 MHz,
100 mV RMS source except in the no-input case. Count edges over the
last 10 µs of 30 µs. CKA falls through 1.4 V and QD rises through 6 V.

| Case | IC14-1 pin 8 Vpp | IC14-2 pin 14 Vpp | CKA falls | QD rises |
| --- | ---: | ---: | ---: | ---: |
| Healthy, reset low | 1.89 | 1.89 | 100 | 10 |
| No RF | 0 | 0 | 0 | 0 |
| C14-7 open | 3.17 | 0 | 0 | 0 |
| Reset pin 2 held high | 1.86 | 1.87 | 100 | 0 |

The last three cases send no pulses to IC14-3. If STORE and LOAD
still work, expect the next complete no-signal reading to return to
the selected preset. With C14-7 open the amplifier loses its normal
load, explaining the larger upstream swing. A healthy CKA waveform
alone cannot establish that the divider is enabled.

## Frozen and accumulating readings

The [gate test](gates.csv) drives the reset network and IC14-6 with
one TP14-1 rising edge or a fixed level. A normal edge raises reset
from about 0.50 to 3.19 V, gives 52.65 µs of active-low STORE and
5.428 ms of active-high LOAD. Holding TP low or high throughout
produces neither pulse. Low permits counting. High keeps reset
asserted. The test represents a stopped divider output and does
not identify which oscillator or divider component failed.

The [counter test](transfers.csv) uses the actual MK50398N model and
exported programming matrix. Two short bursts of 12 and 23 QD edges
replace long RF gates. The first STORE captures 910012. The second
burst starts only after LOAD has finished and the selected strobe
has released. The [register log](registers.csv) samples before and
after each transfer.

| Condition after first reading | Second live count | Second latch | Full-gate example |
| --- | --- | --- | ---: |
| Healthy | 910023 | 910023 | 5.0000 |
| Second STORE absent, reload worked | 910023 | 910012 | 3.5000 |
| Intervening LOAD absent | 910035 | 910035 | 7.5000 |
| No QD in second gate | 910000 | 910000 | 1.0000 |
| TP stopped low after reload | 910023 | 910012 | 3.5000 |
| TP stopped high after reload | 910000 | 910012 | 3.5000 |

The final column is a separate arithmetic illustration for 12.5 MHz
followed by 14 MHz on 3.5–7.5. A missed reload adds 140000 to the
previous 035000, leaving 175000. The leading 1 is blanked. The
short-burst test uses two 2.6 ms LOAD windows and 53 µs STORE pulses.
The stopped-TP cases impose the corresponding consequences at the
counter inputs after the first reload. For TP low the finite burst
samples a counter that could continue indefinitely. To distinguish it
from a missing STORE connection, check TP14-1 itself. Compare with
[normal full measurement cycles](../cycles/README.md).

## Supply faults

[Supply results](supply.csv) repeat the 12.3456 pattern with the
[combined power fixture](../power/README.md). Both fault cases retain
the 100 µF logic-board reservoir. Values cover the third 2.4 ms frame.

| Case | Switched ripple | Minimum IC14-3 rail | IC14-3 ripple | Minimum TTL |
| --- | ---: | ---: | ---: | ---: |
| 13.8 V control | 30.59 mVpp | 11.018 V | 6.88 mVpp | 5.139 V |
| 11 V source | 23.84 mVpp | 9.812 V | 171.89 mVpp | 5.139 V |
| Chassis C1 open at 13.8 V | 50.82 mVpp | 11.018 V | 7.49 mVpp | 5.139 V |

At 11 V, the modeled Mostek supply falls below the 10 V minimum
while TTL appears normal. The Zener loses regulation. Removing C1
instead raises switched ripple while the Mostek rail stays near
11 V. The behavioral model cannot predict which digits might fail
below the rated supply. The results give electrical clues only.

## Reproduce and interpret

From the project root with Python 3, NumPy 2, Matplotlib and KiCad 10
including ngspice, run with assertions enabled. Use KICAD_BIN for a
nonstandard installation.

```powershell
python -B spice/tools/run_244_faults.py
```

The runner exports the live hierarchy. Supply tests reuse the saved
[idle RF bias](../power/rf_bias.csv) from step 7. Regenerate that
study if the RF bias network changes. Open branches use 1 TΩ or
an omitted capacitor. The Q15-4 short uses 0.1 Ω across collector
and emitter. Timing and RF tests impose individual signal conditions.
The runner checks 27 cases including seven controls across six fixtures.
Do not add case counts as independent physical faults. For example,
loss of QD occurs in several different upstream failures. These are
simulations and proposed diagnostic checks, with no hardware results.
