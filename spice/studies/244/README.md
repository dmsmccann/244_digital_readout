# Ten-Tec Model 244 simulation

Start with the [complete measurement cycles](cycles/README.md) to follow
three consecutive readings in COUNT and on 3.5–7.5. That study combines
continuous gate timing, short RF simulations, event-driven counting and
LED current checks. Its separate runner is `python -B spice/tools/run_244_cycles.py`.

The [all-band study](bands/README.md) follows the four switch positions
across their input ranges, including edge cases, decimal rollover and
frequency changes during the gate. It also checks the prescaler waveform
against the available Mostek timing specifications.

The [RF sensitivity study](sensitivity/README.md) brackets the drive
needed for correct division at IC14-2 and compares winding inductance,
probe loading and cable capacitance.

The [time-base study](timebase/README.md) tests initial oscillator
growth, C14-15 adjustment, the 5 Hz divider, temperature sensitivity
and calibration against a known frequency.

The [combined power study](power/README.md) couples the display to
the switched supply and logic rails. It covers current, low-voltage
operation, ripple, dissipation and a current-limited start.

The [fault study](faults/README.md) compares healthy and failed RF,
timing, programming, power and display paths. For a unit on the bench,
start with the [symptom guide](../../../bench/244/README.md).

## Switch, display and short RF tests

Run `python spice/tools/run_244.py` from the project root with NumPy 2
and KiCad 10 as in the 80314 study. This exports the current hierarchy
and writes three CSV files here. All four positions use the
exported switch connections directly.

## S1D and the sixth digit

The main drawing in the Ten-Tec manual (PDF p. 7, printed 5) shows
the S1D wiper on the logic D6 strobe (IC14-3 pin 23, J16-3).
The linked throws S1.D3 and S1.D4 feed display D6 (J15-13, R15-3).
Program D stays on IC14-3 pin 11 and J16-4. Segment d stays on
IC14-3 pin 6 and J15-4.

| Position | Target BCD | Simulated BCD | DS15-6 | Display feed |
| --- | --- | --- | --- | --- |
| 1.8–2.0 | 893000 | 893000 | Blank | 209 mA |
| 3.5–7.5 | 910000 | 910000 | Blank | 189 mA |
| 14–30 | 090000 | 090000 | 0 | 257 mA |
| COUNT | 000000 | 000000 | 0 | 257 mA |

The manual (PDF p. 5, printed 4) lists six-digit no-input readings for
the three bands and allows variation in the rightmost two digits.
The internal BCD values agree. The visible lower-band readings differ
because S1D disconnects the leftmost digit while the D6 strobe continues
to program the counter. On the actual unit, check whether DS15-6 lights
on the lower bands. With power disconnected, check continuity from the
S1D wiper to J15-13 in each position. The schematic predicts continuity
only on 14–30 and COUNT.

## What the tests cover

- [Scan](scan.csv) uses the exported diode matrix, switches, MK50398N,
  C14-20 through C14-23 and 80315. LOAD is held high and STORE low
  with an ideal 11 V logic supply and no pulses. The second 2.4 ms
  frame checks all six strobes and segment resistor currents at slot
  centers. Lit segments draw about 40 mA during a slot. Only DS15-5
  lights its decimal point, through R15-21. The last column averages
  the switched 13.8 V feed over that frame, excluding the separate
  logic source. S1 sections A through E use the same POS value with
  50 milliohms closed and 1 teraohm open. POS defaults to 4. OFF
  is checked separately with 100 ohms on the switched feed.
- [RF burst](burst.csv) uses the full saved circuit in COUNT at 13.8 V
  and 100 mV RMS at P1 pins 6–8, with a 2 µH coil estimate, 32.5 pF
  trim, estimated TTL input loading and 20/25 mA counter/TTL loads.
  Starting the nominal divider 20 µs before the gate edge gave 20
  rising QD edges at 10 MHz input and 20 in the low pair during STORE.
  The 35 µs run starts from zero before the first LOAD. It cannot
  validate a complete 100 ms measurement, the next preset or absolute
  supply current. Some behavioral sources supply energy internally.
- [Devices](devices.csv) compares five DC points with the
  [2N3638 sheet](../../../datasheets/NJS_2N3638.pdf) and six typical
  forward drops with [HP pp. 51–52](../../../datasheets/HP_5082-7650_series.pdf).
  PN3638 is a proxy for Q15-14 through Q15-19. Its switching times
  and package are unverified. The HP models use package B, common
  anodes 3 and 14, DP 9 and NC 6 with a numerical leakage path.
  DS15-1 is green and DS15-2 through DS15-6 are red. The fits at
  25 °C predict electrical load only.

The shared KiCad-Spice-Library supplied fairch.lib (PN3638 and
MPS6514) and DIODE.LIB (DN4154). The latter two device extracts
come via triton_540. See the [library license](../../models/KiCad-Spice-Library-LICENSE.txt).
All results are simulations. No hardware measurements were made.

