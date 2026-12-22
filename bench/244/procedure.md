# Model 244 bench procedure and test record

[Project and circuit overview](../../README.md) ·
[Troubleshooting by symptom](README.md) ·
[Ten-Tec manual](../../literature/Ten-Tec%20Model%20244%20Digital%20Readout.pdf)

Use a fresh copy for each instrument. The blank columns are for actual
measurements. Keep the original readings and photographs before changing
wiring or alignment. Follow the factory service sequence on printed
pages 3–4. Check DC first, isolate the symptom, then trace signals.

| Setup | Record |
| --- | --- |
| Date, technician, 244 serial and board revisions | |
| 540 serial, VFO modification evidence, accessories and plug photo | |
| Supply, current limit, meter, scope and probe capacitance | |
| Generator, frequency reference, uncertainty and measured input level | |
| Temperature, minutes since switch-on and original C14-15 position | |
| Reported symptom, MODE and exact face including blank positions | |

## 1. Identify the harness with power removed

Disconnect the radio and supply. Verify discharge before resistance
checks. Identify P1 by the molded pin numbers. Trace the cable before
using the [chassis drawing](../../README.md#chassis-and-model-540-interface).
Use the appropriate row of SN-1-540 on PDF page 9 for a radio installation.

| Use | Check at the 244 plug |
| --- | --- |
| Standalone COUNT | Pin 1 common, pin 2 positive DC, pins 6, 7 and 8 joined for signal. Keep the radio disconnected during generator tests. |
| Triton with 244, with or without 240 | Join 6–7–8. Check for 2–5 with the VFO modification or 4–5 without it. Verify early radios below serial 1400 individually. |
| Triton with 242 and 244, with or without 240 | VFO modification required. The chart lists only a 6–7 jumper in the 244 plug. |

Neither radio row above calls for a dummy plug. Preserve the existing
cable conductors on pins 6, 7 and 8. Jumper lists describe links inside
the plug. Resolve any discrepancy against the full accessory chart
before applying power.

- [ ] Check P1 pin 1 to C14-13 pin 2 and J15-15. Check the supply
  path to S1.EC and from there to J15-14 and C14-13 pin 1 through
  S1E. Expect an open switch in OFF and continuity in each active mode.
- [ ] Check INPUT at C14-12 pin 2 back to the signal lead. Check for
  unintended shorts between supply, input and return.
- [ ] Follow the [switch continuity table](../80316/README.md#power-disconnected).
  Verify the inferred A1–A3 link to both D16-5 and D16-6 anodes in OFF.
  Check J16-3 through S1D to J15-13. Expect continuity only in 14–30
  and COUNT. Record differences before interpreting the display.

## 2. Check supply and bias

Observe static precautions around IC14-3. Fit low-capacitance ×10
probes with power off. Connect scope grounds only to common at P1 pin 1
or J15-15. Use short returns. Identify IC pin 1 from the top of the package.

For standalone use Ten-Tec specifies an 11–14 V DC supply rated for
0.5 A. Start in COUNT without RF and use 13.8 V at the board for the
factory comparison. Power down if current limiting persists or parts
overheat. Resolve supply problems before applying a test signal.

| Point | Expected at 13.8 V | As found | After service |
| --- | --- | --- | --- |
| Supply current and switched +13 at C14-13 pin 1 | Record current and voltage | | |
| J15-14 and Q15-14 through Q15-19 emitters | 13.8 V | | |
| Q15-1 through Q15-13 emitters | Common | | |
| IC14-2 pin 5 | 5.1 V | | |
| IC14-3 pins 1 and 2 | 11 V | | |
| Q14-1 drain, gate, source | 13.8, 0, 2.5 V | | |

Complete the [factory DC chart](../80314/README.md#dc-first). Investigate
deviations over 20% from listed nonzero DC values. Check grounds directly
and skip DC measurements at DNM points. Repeat both rail measurements
with changing digits. The [power study](../../spice/studies/244/power/README.md)
shows how the Mostek supply could fall below 10 V while TTL remains
normal. Check installed R15-9 and R15-13 ratings if heating is evident.

## 3. Prove direct counting

With the radio disconnected, apply a clean 10 MHz sine wave in COUNT.
Verify 100 mV RMS (283 mV peak-to-peak) at INPUT, allowing for generator
termination. The manual specifies over 75 mV above 1 MHz, 500 mV at
50 kHz and a maximum of 5 V RMS. Expect 10.0000 after a complete gate
and update. Change to 12.500 MHz and check that the display follows.

For a bad reading use the [symptom guide](README.md) and the
[scope settings](../80314/README.md#trace-a-10-mhz-signal). Return to
10 MHz for this table. Pulse widths are model comparisons.

| Probe | Expected observation | As found | After service |
| --- | --- | --- | --- |
| TP14-1 at IC14-5 pin 12 | 5 Hz, low for about 100 ms | | |
| IC14-2 pins 2 and 3 | Pin 2 follows TP14-1 through R14-21, pin 3 high | | |
| Q14-1 source → IC14-1 pin 4, then pin 8 → C14-7 → IC14-2 pin 14 | 10 MHz through the amplifier | | |
| IC14-2 pin 12 to pin 1, then pin 11 to IC14-3 pin 25 | 5 MHz then 1 MHz while TP14-1 is low | | |
| IC14-6 pin 7 → IC14-3 pin 10 | STORE low about 53 µs at TP14-1 rising | | |
| IC14-6 pin 10 → IC14-3 pin 24 | LOAD high about 5.4 ms as STORE ends | | |

Measure QD high time at IC14-3 pin 25 as well as frequency. The
[Mostek data](../../datasheets/Mostek_MK50398_50399_1980.pdf) give
325 ns minimum high time and 1.5 MHz at 50% duty. At 10 MHz input
the modeled high time is only about 200 ns. Record missed counts and
waveform shape before attributing an error to calibration.

## 4. Separate programming from display faults

Remove the generator and ground the isolated signal input. Record
the actual face, allowing the last two digits to vary. Then remove
the ground and reconnect the 12.500 MHz source. Wait several updates
after each mode change. The two face columns below are predictions.

| MODE | D6 D5 D4 preset digits | Grounded face | 12.500 MHz face | Observed pair before | Observed pair after |
| --- | --- | --- | --- | --- | --- |
| COUNT | 0 0 0 | 00.0000 | 12.5000 | | |
| 1.8–2.0 | 8 9 3 | 9.3000 | 1.8000 | | |
| 3.5–7.5 | 9 1 0 | 1.0000 | 3.5000 | | |
| 14–30 | 0 9 0 | 09.0000 | 21.5000 | | |

Ten-Tec lists 89.3000, 91.0000 and 9.0000 for the three bands.
The redraw blanks the left digit on both lower bands. Compare D6
at J16-3 and J15-13 before diagnosing a missing digit.

- [ ] Trigger on LOAD. During D6, D5 and D4 at IC14-3 pins 23, 22
  and 21, read A, B, C and D at pins 14, 13, 12 and 11 late in
  each slot. Their weights are 1, 2, 4 and 8. Compare the
  [program bits](../80316/README.md#powered-checks) even when D6 is
  hidden. C stays low and the three remaining digits load zeros.
- [ ] Check D1–D6 on IC14-3 pins 18–23. Expect 2–3 kHz stepping,
  about one sixth duty per digit. The model uses 395 µs active and
  5 µs blank per slot. This scan continues between 5 Hz updates.
- [ ] View DS15-6 at left and green DS15-1 at right. Try 12.3456 MHz
  in COUNT for varied strokes. Trace shared segments a–g from IC14-3
  pins 3–9. Check D5 at J15-12 and the point at DS15-5 pin 9 via
  R15-21 using the [display checks](../80315/README.md).

## 5. Calibrate last and repeat

Choose the reference for the intended use. Record the choice because
radio alignment can absorb errors in the radio oscillators.

- **Standalone COUNT.** Compare repeated 10 MHz readings with 10.0000.
  Time 100 periods of TP14-1 against a trusted reference for a nominal
  20 s. Measure low time separately. Follow the [trim procedure](../80314/README.md#check-the-time-base-before-adjusting-c14-15)
  only after verifying division and programming. Increasing C14-15
  should slow the clock and raise the reading. Confirm direction with
  a small change and recheck at a second known frequency.
- **Model 540.** Power down and remove the generator before connecting
  the verified harness. Check 3.5 MHz, then 7 MHz and the remaining
  bands. Check 80277 R27 only if injection is weak. For Ten-Tec's
  SB-N zero-beat procedure on printed page 1, expect 21.0000 on
  15 MHz WWV or 28.0000 on 10 MHz WWV. Account for the approximately
  3 kHz SB-R and 750 Hz CW transmit offsets when comparing modes.

Repeat the COUNT and mode checks after service and after cooling.
Record any unavailable tests as untested. Keep traces with the unit record.

| Run | Reference and MODE | Temperature and elapsed time | 100 periods / low time | Face and C14-15 position |
| --- | --- | --- | --- | --- |
| Cold as found | | | | |
| Warm as found | | | | |
| Warm after service | | | | |
| Repeat cold start | | | | |

**Repairs, wiring differences, unresolved symptoms and trace filenames**

________________________________________________________________________
