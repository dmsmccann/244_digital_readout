# Model 244 • Troubleshooting by symptom

[Bench procedure and test record](procedure.md) · [Project overview](../../README.md) ·
[Fault study](../../spice/studies/244/faults/README.md) ·
[Logic board checks](../80314/README.md) · [Display checks](../80315/README.md) ·
[Switch checks](../80316/README.md)

Use this guide to choose a measurement. The examples come from
simulation. A symptom can have several causes. No physical unit was
tested and none of the simulated opens or shorts needs to be made on
the radio.

## Establish the operating conditions

1. Record the unit serial number, cable arrangement, MODE, supply and
   the exact front-panel indication, including dark positions and point.
   View the digits from the front, DS15-6 at left through DS15-1 at right.
   The factory wiring view is from the pattern side.
2. Follow the [Ten-Tec manual](../../literature/Ten-Tec%20Model%20244%20Digital%20Readout.pdf),
   printed pp. 3–4 (PDF 4–5). Check DC readings first. Investigate
   departures greater than 20% from listed nonzero DC values. DNM
   indicates a pulsed node. Use a scope there. Observe static precautions
   around IC14-3. Attach probes with power off and use common at GND (P1 pin 1)
   or J15-15. Disconnect power before continuity or resistance tests.
3. Start with a verified 13.8 V setup. Compare COUNT with a known
   10 MHz sine at 100 mV RMS measured at INPUT (C14-12 pin 2). Expect 10.0000.
   Change to a second known frequency to expose a frozen latch.
   Verify input level at the board and allow for the 200 ms update.
   Check the time base and signal path before adjusting anything.

## Choose the next probe

| Symptom | Check first | What separates the likely causes |
| --- | --- | --- |
| Completely dark | +13 (C14-13 pin 1) and J15-14 to common, then IC14-3 pins 1 and 2 | Missing +13 on both boards points upstream to S1E or the harness. If present, check the six strobes and shared display return. |
| Unstable at low supply or with more bars lit | IC14-3 pin 1 and IC14-2 pin 5 under load | A normal TTL rail can coexist with a low Mostek rail. Check R14-1, D14-1 and C14-1. Compare +13 (C14-13 pin 1) ripple with P1 to distinguish lead loss from reservoir problems. |
| COUNT reads zero or bands show presets | INPUT (C14-12 pin 2), IC14-1 pin 8, IC14-2 pins 14, 2 and 11 | No input at INPUT (C14-12 pin 2) suggests the source or cable. RF at pin 8 but none at pin 14 suggests C14-7 or its joints. Clock at pin 14 but no QD during the open gate calls for checking reset and the pin 12 to pin 1 link. |
| Reading frozen despite input change | TP14-1, IC14-6 pin 7 and IC14-3 pin 10 | TP14-1 should alternate at 5 Hz. A steady high holds the prescaler reset. A steady low can leave QD running. If TP is good, compare both ends of active-low STORE. |
| Reading changes cumulatively | IC14-6 pin 10 and IC14-3 pin 24 | Check for LOAD high after STORE. If absent, follow IC14-6 pins 6 to 11 and the R14-18/C14-19 timing network. If present, check the BCD voltage late in each strobe. |
| Correct in COUNT, wrong on one band | IC14-3 pins 14, 13, 12, 11 during D6, D5 and D4 | Compare the [switch truth table](../../80316_mode_switch.md). An incorrect bit at the board and IC suggests the diode or contact. A difference between the two suggests wiring. |
| Leftmost digit dark | IC14-3 pin 23 and J15-13 | Test in COUNT or 14–30. D6 at pin 23 but missing at J15-13 points to S1D or the harness. With both present follow R15-3, Q15-13, Q15-19 and DS15-6 pin 14. |
| One digit dark | Its enable terminal and common anode pin 14 | For DS15-4 trace IC14-3 pin 21 → J15-11 → R15-2 → Q15-11 → Q15-17. If the anode pulse is present, inspect the package and its joints. |
| Same bar wrong across digits | Shared segment command, driver collector and resistor | For middle bar g follow IC14-3 pin 9 → J15-7 → R15-17 → Q15-4 → R15-10. If the defect occurs on DS15-4 alone check package pin 11. |
| Digits correct, point dark | DS15-5 pin 9 and R15-21 | A working DS15-5 with no point current narrows the search to the point LED, its joint and the 330 Ω return. |

## Three checks that prevent a false diagnosis

- **Try a pattern with the middle bar lit.** A healthy zero and a zero
  with an open g driver look alike. The simulated 18.8888 pattern becomes
  10.0000 with Q15-4 open. Use a source and frequency already verified
  at the prescaler. At 18.8888 MHz the divided signal exceeds the
  [published Mostek rate](../../spice/studies/244/bands/README.md#counter-timing-needs-a-bench-check).
  A lower test frequency such as 8.8888 also exercises the middle bars.
- **Check the hidden decade.** On 3.5–7.5, trigger on D6 at J16-3 and
  check program A at J16-1 and IC14-3 pin 14. It should be high late
  in D6 and D5. Missing only during D6 suggests D16-3 or B2. Missing
  only during D5 suggests D16-4 or A2. The saved S1D wiring hides D6
  on both lower bands. Confirm that behavior on the actual unit.
- **Check the whole sequence.** With TP14-1 low, IC14-2 pin 2 should
  be low, pin 3 high and QD active with RF applied. At the rising
  TP edge expect reset, about 53 µs of STORE low and about 5.4 ms of
  LOAD high. These widths are model comparisons. A failed first
  one-shot can remove both pulses.

## As-found record

| Condition | Input and MODE | Observation | Decisive measurement | Follow-up |
| --- | --- | --- | --- | --- |
| Rails and ripple | | | | |
| RF and QD | | | | |
| TP, STORE, LOAD | | | | |
| Preset bits and S1D | | | | |
| Digit and segment currents | | | | |
