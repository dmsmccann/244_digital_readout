# Ten-Tec Model 244 • Frequency and offset by MODE

[System index](../README.md) · [Three-cycle timing](../cycles/README.md) ·
[80316 wiring](../../../../80316_mode_switch.md) · [Study runner](../../../tools/run_244_bands.py)

The switch selects the number loaded before each gate. Feed 12.500 MHz
into the counter and the lower two switch settings give 1.8000 and
3.5000 MHz respectively. The input signal is the same in both cases.
The difference comes from the first six digits loaded into IC14-3.

![Input versus displayed frequency in all four positions](bands.png)

| Position | MODE | Input tested (MHz) | Preset | Offset (MHz) | Reading (MHz) | 100 Hz steps including endpoints |
| ---: | --- | --- | --- | ---: | --- | ---: |
| 1 | 1.8–2.0 | 12.5–12.7 | 893000 | −10.7 | 1.8–2.0 | 2,001 |
| 2 | 3.5–7.5 | 12.5–16.5 | 910000 | −9 | 3.5–7.5 | 40,001 |
| 3 | 14–30 | 5–21 | 090000 | +9 | 14–30 | 160,001 |
| 4 | COUNT | 0.05–22 | 000000 | 0 | 0.05–22 | 219,501 |

All 421,504 arithmetic cases agreed with the frequency offsets.
The sweep covers the continuous ranges printed on the switch, including
the gaps between amateur bands. It does not imply continuous Model 540
coverage. In COUNT, 50 kHz is a convenient lower test point from the
manual's input-level discussion. Ten-Tec describes at least 22 MHz
at the upper end. Neither test endpoint establishes a cutoff.

## Follow a reading

For 10.000 MHz in COUNT the prescaler receives 1,000,000 cycles in
100 ms. It delivers 100,000 rising edges. With four digits after the
decimal point the panel reads 10.0000. The same calculation applies
after adding a preset, retaining only the last six decimal digits.

| Input MHz | MODE | Preset + pulses | Stored word | Panel MHz |
| ---: | --- | --- | --- | ---: |
| 12.500 | 1.8–2.0 | 893000 + 125000 | 018000 | 1.8000 |
| 12.500 | 3.5–7.5 | 910000 + 125000 | 035000 | 3.5000 |
| 16.000 | 3.5–7.5 | 910000 + 160000 | 070000 | 7.0000 |
| 5.000 | 14–30 | 090000 + 50000 | 140000 | 14.0000 |
| 12.000 | 14–30 | 090000 + 120000 | 210000 | 21.0000 |
| 19.000 | 14–30 | 090000 + 190000 | 280000 | 28.0000 |
| 22.000 | COUNT | 000000 + 220000 | 220000 | 22.0000 |

All rows above were replayed through the display model. For both lower
ranges S1D disconnects DS15-6. With no input that also hides the 8 in
893000 or the 9 in 910000. The saved circuit predicts 9.3000 and
1.0000 where the service table prints 89.3000 and 91.0000. The
[mode-switch checklist](../../../../bench/80316/README.md) covers this
difference and the inferred A1/A3 link. The rightmost two digits may
vary on an actual unit without a signal.

## Edges, rollover and tuning

- **Band edges.** Each endpoint and its two 100 Hz neighbors advance
  one digit per step. A 12.7001 MHz signal still gives 2.0001 on
  1.8–2.0 in the arithmetic model. The switch does not clamp a reading
  to the engraved range.
- **Rollover.** Every in-range measurement on the two lower settings
  crosses 999999 once. Their mathematical wrap inputs are 10.7 and
  9 MHz. The 91 MHz and 100 MHz equivalents for 14–30 and COUNT are
  arithmetic stress tests outside the instrument's stated coverage.
  A separate ngspice test programs 999999 directly and clocks IC14-3
  twice at 1 MHz with STORE held low. Both counter and transparent latch
  follow 999999 → 000000 → 000001.
- **Tuning during a gate.** Move from 5 to 21 MHz halfway through
  the 100 ms gate. The two halves contribute 25,000 and 105,000 divided
  pulses. With preset 090000 the result is 22.0000 MHz. The study tests
  both directions at 0, 25, 50, 75 and 100 ms in all four positions.
  A 0 ms change uses the second frequency for the entire gate.
- **Radio offsets.** The table assumes the normal SB-N relationship.
  Ten-Tec describes an approximate 3 kHz SB-R difference and a 750 Hz
  keyed CW difference, with the indication high on the lower bands and
  low on the upper bands. Those are radio operating conditions. They
  do not alter the switch matrix. See the [manual](../../../../literature/Ten-Tec%20Model%20244%20Digital%20Readout.pdf)
  printed pp. 1–2 (PDF 2–3) for WWV calibration and operating examples.

## Counter timing needs a bench check

The [Mostek MK50398N data book](../../../../datasheets/Mostek_MK50398_50399_1980.pdf)
V-27 (PDF 5) lists 1.5 MHz maximum count frequency at 50% duty and
325 ns minimum pulse width. The Ten-Tec manual describes up to 2.1 MHz
after division in radio service and at least 22 MHz input in COUNT.
The SN7490A decade output is high for counts 8 and 9, about 20% duty.
At 12.5 MHz the rate alone looks acceptable while the high time is short.

| RF MHz | QD MHz | Simulated QD high (ns) | Outside the listed conditions |
| ---: | ---: | ---: | --- |
| 5 | 0.50 | 400 | Neither numerical limit |
| 12.5 | 1.25 | 160 | Width |
| 12.7 | 1.27 | 157 | Width |
| 16.5 | 1.65 | 121 | Rate and width |
| 21 | 2.10 | 95 | Rate and width |
| 22 | 2.20 | 91 | Rate and width |

Each RF run uses 100 mV RMS, 13.8 V supply, 5.14 V TTL, a 2 µH
L14-1 estimate and the [80314 input model](../../80314/operation/README.md).
Measure CKA at 1.4 V and QD at 6 V over the last 20 µs of 60 µs.
Rate comes from median edge spacing, avoiding whole-pulse rounding in
the 12.7 MHz case. Width uses complete high pulses. The idealized
Mostek model accepts rising edges without enforcing these limits.

**Bench priority.** Use the [80314 setup](../../../../bench/80314/README.md)
in COUNT with a known source. Compare 5, 12.5 and 21 MHz. Record
IC14-2 pin 11 and IC14-3 pin 25 during an open gate, including high
time, duty cycle, levels, probe loading and the displayed frequency.
Check the actual IC marking and revision. A correct QD rate with an
incorrect display warrants checking pulse shape and capture before
changing calibration. The timing discrepancy alone establishes neither
a defective unit nor reliable operation above the listed limits.

## Reproduce the results

From the project root on Windows with KiCad 10 including ngspice,
Python 3, NumPy 2 and Matplotlib, run with assertions enabled.
Set KICAD_BIN if needed.

```powershell
python -B spice/tools/run_244_bands.py
```

1. Export the live hierarchy and use the [switch fixture](../../80316/operation/README.md)
   to load each preset. Check the four input voltages in each slot and
   the latched word. The expected offsets come from the frequency plan.
2. For each 100 Hz step, count falling CKA edges in an ideal 100 ms
   gate starting half a period before the first fall. QD first rises on
   fall 8, then 18, 28 and so on. Add these rising edges to the preset
   modulo 1000000. Compare the visible value with input plus offset.
   The test grid excludes sub-step errors, oscillator drift and settling
   after a change in RF level.
3. Replay the selected words using the [80315 fixture](../../80315/operation/README.md).
   The transistor and LED model receives ideal program inputs for
   diagnostic words. Decode each digit from currents above 10 mA at
   the slot center. Verify the point and S1D blanking.
4. Check the RF amplifier and prescaler separately at six frequencies.
   The 50 kHz case is a digital and panel check only. The manual
   gives a higher drive requirement there. A sensitivity sweep belongs
   to a separate study.

## Data files

| File | Contents |
| --- | --- |
| [Summary](summary.csv) | Full-grid totals, number of readings that wrap, rate flags and maximum arithmetic error |
| [Sweep](sweep.csv) | Plot samples every 10 kHz from each lower endpoint |
| [Edges](edges.csv) | 24 inputs at or adjacent to the eight endpoints |
| [Rollover](rollover.csv) | Three mathematical cases per preset, including blanking |
| [Counter carry](carry_test.csv) | Direct ngspice counter and latch readings |
| [Changes](changes.csv) | 40 changes within a gate |
| [Checks](checks.csv) | 16 display cases including no input, with underscores for blank digits |
| [Panel](panel.csv) | 96 digit slots and individual LED currents |
| [RF](rf.csv) | Amplifier swing, falling and rising edge counts, QD rate and high time |
