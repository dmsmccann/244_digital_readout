# 80314 bench checks

Proposed checks for the [Model 244 logic board](../../80314_logic_board.md).
No as-found readings have been recorded. The [manual](../../literature/Ten-Tec%20Model%20244%20Digital%20Readout.pdf)
gives the test sequence on printed pages 3–4 (PDF 4–5), part locations
on printed page 6 (PDF 8) and calibration on pages 1–2 (PDF 2–3).

## Set up

Record serial number, board revision, supply at +13 (C14-13 pin 1), MODE, source
level at the board and probe capacitance. Use GND (P1 pin 1) as the reference.
Read IC pins from the top, identifying pin 1 by the package mark.
Observe static precautions around IC14-3. Connect probes with power off.
Use a high-impedance low-capacitance ×10 probe with a short ground return.
An earth-referenced scope ground belongs only on the common return.

Start in COUNT with 13.8 V at the board. For a complete readout, Ten-Tec
specifies 11–14 V DC and a 0.5 A supply for counter use. Check actual
accessory wiring first. For a standalone unit the manual identifies P1
pin 1 as return, pin 2 as supply and joined pins 6, 7 and 8 as signal.
Do not assume an installed 540 accessory plug has the same jumpers.

## DC first

These are **factory readings in volts**, transcribed from printed page 4.
DNM means do not measure DC there. A dash means no such pin on the package.
Ten-Tec suggests investigating departures greater than 20% from the listed
DC readings. Check expected grounds directly. Do not apply that percentage
to simulated amplitudes, pulse widths or component values.

| Pin | IC14-1 | IC14-2 | IC14-4 | IC14-5 | IC14-6 |
|---:|---:|---:|---:|---:|---:|
| 1 | 7.1 | DNM | DNM | DNM | 0 |
| 2 | 12.4 | DNM | 5.2 | 0 | 13.6 |
| 3 | 0 | 5.1 | 5.1 | 0 | 13.6 |
| 4 | 4.3 | DNM | 5.1 | 5.9 | DNM |
| 5 | 4.6 | 5.1 | 5.1 | 13.8 | 13.6 |
| 6 | 4.3 | 0 | 7.0 | 5.6 | DNM |
| 7 | 0 | 0 | 0 | DNM | DNM |
| 8 | 12.9 | DNM | DNM | 0 | 0 |
| 9 | — | DNM | DNM | 0 | DNM |
| 10 | — | 0 | 5.2 | DNM | DNM |
| 11 | — | DNM | 13.8 | DNM | DNM |
| 12 | — | DNM | 13.8 | DNM | 0 |
| 13 | — | DNM | 6.5 | DNM | 13.6 |
| 14 | — | DNM | DNM | DNM | 13.6 |
| 15 | — | — | — | DNM | 0 |
| 16 | — | — | — | 13.8 | 13.6 |

- Q14-1 drain, gate and source should read 13.8, 0 and 2.5 V.
- IC14-3 pins 1 and 2 should read 11 V, pin 28 should read 11.6 V
  and pins 15, 17 and 26 should read 0 V. Check other pins with the
  scope. UP/DN has an ideal high-impedance model input, so its simulated
  13.8 V omits the real input load.
- **IC14-1 pin 1 needs confirmation.** The manual prints 7.1 V while
  pin 8 reads 12.9 V. L14-1 joins them. If both are near 12.9 V, check
  the winding resistance and trace the physical board before assuming a
  bad amplifier. In-circuit R14-10 provides a parallel 1 kΩ path.
- Start oscillator checks at TP14-1. Probing IC14-5 pins 4 or 6 can
  change the frequency. The manual's DC entries are retained above.

## Trace a 10 MHz signal

Apply a known sine wave in COUNT, initially 100 mV RMS at INPUT (C14-12 pin 2)
(283 mVpp). Verify actual amplitude because an unloaded generator can
differ from its 50 Ω setting. Use the times below as starting points.

| Step | Probe and time base | Expected observation | If absent or wrong |
|---|---|---|---|
| 1 | TP14-1, 50 ms/div | 5 Hz, roughly equal high and low intervals | Check IC14-5 supply, reset pin 2, Y14-1 and the oscillator network. |
| 2 | IC14-2 pin 2, 50 ms/div | In phase with TP14-1. Estimated 0.5 to 3.15 V swing. | A stuck high holds the divider reset. Check R14-21 and R14-20. |
| 3 | Q14-1 source then IC14-1 pin 4, 20 ns/div | About 0.20 Vpp at 10 MHz in the model | Compare the gate and source and check C14-12, C14-11 and bias. |
| 4 | IC14-1 pin 8 then IC14-2 pin 14, 20 ns/div | Same frequency. Model gives approximately 1.9 Vpp with 2 µH. | Check gain bias, R14-11, L14-1 and C14-7. Try less probe capacitance. |
| 5 | IC14-2 pins 12 and 11 while TP14-1 is low, 200 ns/div | 5 MHz at pin 12, 1 MHz at pin 11. Check pin 11 again at IC14-3 pin 25. | Verify pin 12 reaches pin 1. Check reset, R14-6 and the shielded lead. |
| 6 | IC14-6 pin 7 and IC14-3 pin 10, 20 µs/div | Trigger on TP14-1 rising. Expect a low pulse around 53 µs. | Inspect R14-17 and C14-18 and pin 4 trigger. |
| 7 | IC14-6 pin 10 and IC14-3 pin 24, 1 ms/div | Positive pulse around 5.4 ms beginning as STORE ends | Check pin 6 to pin 11 and R14-18 / C14-19. |
| 8 | IC14-3 pins 23 through 18, 500 µs/div | D6 to D1, one pulse per digit per frame. About 333–500 µs per slot and 2–3 ms per frame. | Check C14-2, SET pin 2, digit wiring and the 80315 drivers. |
| 9 | Display with known input | 10.000 0 in COUNT | Check program lines, latch timing and the reference before adjusting C14-15. |

With the signal removed and the isolated input grounded, the manual
lists 89.300 0, 91.000 0 and 9.000 0 in ascending switch order.
The [whole-unit procedure](../244/procedure.md#4-separate-programming-from-display-faults)
shows how S1D can hide the leading 8 and 9. Allow for the last two
digits to wander. If COUNT works but one offset is wrong,
compare the A, B, C and D pulses with the selected digit strobe during LOAD.

## Measure RF sensitivity

Use COUNT and the setup above. See the [RF study](../../spice/studies/244/sensitivity/README.md)
for the model comparisons. Leave the time-base trim and radio injection
adjustments unchanged during the test.

1. Start at 100 mV RMS measured at INPUT (C14-12 pin 2). Check 5, 10, 12.5, 16.5
   and 21 MHz, then 22 MHz for COUNT. Record supply, generator level,
   measured input, cable, termination and probe capacitance.
2. While IC14-2 pin 2 is low, check for a clean clock at pin 14
   and one rising edge at pin 11 per ten falling edges at pin 14.
   Compare IC14-3 pin 25 with pin 11. Record high time and peak levels.
   Trigger inside the gate so a normal reset is not mistaken for dropout.
3. Lower the generator in 10 mV steps, then use 5 mV steps around the
   transition. Repeat upward. For each level check ten consecutive
   updates against the stable strong-signal reading at that frequency.
   Record the lowest level with correct division and separately the
   lowest giving ten consistent readings within one 100 Hz count.
   This is a proposed repeatability test. If the strong-signal reading
   itself is wrong, record that before interpreting sensitivity.
4. Remove the CKA probe and repeat the panel test. A moving threshold
   indicates probe loading. If QD remains correct but the display loses
   counts, check the [Mostek timing comparison](../../spice/studies/244/bands/README.md#counter-timing-needs-a-bench-check).

| MHz | INPUT (C14-12 pin 2) RMS at divider threshold | Panel threshold | QD high time | Probe effect |
| --- | --- | --- | --- | --- |
| 5 | | | | |
| 10 | | | | |
| 12.5 | | | | |
| 16.5 | | | | |
| 21 | | | | |
| 22 | | | | |

## Check the time base before adjusting C14-15

Record the crystal markings, original trim position, ambient temperature,
elapsed time from switch-on, supply and reference uncertainty. See the
[time-base study](../../spice/studies/244/timebase/README.md) for the
model assumptions. Its capacitance values are unsuitable as dial settings.

1. Start in COUNT with a known 10 MHz signal. Verify correct division at
   IC14-2 pin 11 before attributing an error to the crystal. Trigger on
   TP14-1 at IC14-5 pin 12. Record the first pulses and when the readings
   stabilize. TP14-1 includes divider latency. Its first edge cannot
   give crystal startup time by itself. Probing pins 4 or 6 can pull
   the oscillator frequency.
2. Check for a 200 ms period with about 100 ms low. Use a calibrated
   period counter or timestamp many cycles against a trusted reference.
   For example, 100 periods should take 20 s. A 200 µs difference over
   that interval corresponds to about 10 ppm. Measure low time separately
   if pulse symmetry is suspect.
3. For **standalone COUNT**, compare successive readings with 10.0000.
   A short gate gives a low reading. Increasing C14-15 should slow the
   oscillator and raise the reading. Check the direction with a small
   movement using an insulated tool. Remove the tool and let the reading
   settle. Stop if the clock drops out or the error cannot be bracketed.
   Confirm at another known frequency and recheck after a cold start.
4. For **Model 540 operation**, Ten-Tec specifies SB-N zero beat on WWV.
   Printed p. 1 (PDF 2) gives 21.0000 for a 15 MHz WWV signal or
   28.0000 for 10 MHz. Those are radio calibration indications.
   Printed p. 2 warns that this adjustment can absorb radio oscillator
   errors. Record which reference was used. R27 on 80277 sets injection
   level and is separate from the Model 244 time-base trimmer.

| Condition | Temperature | Elapsed | 100 periods | Gate low | Display | Trim position |
| --- | --- | --- | --- | --- | --- | --- |
| Cold start | | | | | | |
| Warm before adjustment | | | | | | |
| Warm after adjustment | | | | | | |
| Repeat cold start | | | | | | |

## Check the loaded power supply

Use the [combined power study](../../spice/studies/244/power/README.md)
for comparisons. These are proposed checks. Use the factory DC chart
above for service screening. Record actual readings before adjusting
anything.

1. With power off, identify chassis C1 (1000 µF), board C14-13
   (100 µF), the 47 Ω feed R14-1, D14-1 and the 270 Ω display resistors.
   Record capacitor condition and resistor markings, particularly
   R15-9 and R15-13. Verify the plug arrangement and common return.
2. Start at 13.8 V in COUNT. Capture source current, +13 (C14-13 pin 1), IC14-3
   pin 1 and IC14-2 pin 5 during startup. Record the supply's current
   limit and time to reach steady rails. Check the reference at IC14-4
   pin 5 if TTL rises slowly. Repeat in 3.5–7.5 with no RF and note
   the first stable preset. The study's STORE schedule is synthetic.
3. Compare the supply at P1 pin 2, +13 (C14-13 pin 1) and J15-14. A large DC
   difference under load calls for checking S1E, connectors and return
   wiring. If the switched feed is stable but IC14-3 pin 1 sags, check
   R14-1, D14-1, C14-1 and the load. The R14-1 voltage drop divided
   by 47 Ω gives total branch current, including the Mostek.
4. Compare 11.1111 and 12.3456 MHz inputs in COUNT if available.
   Trigger on J15-12 and inspect at least one complete scan. Record
   peak-to-peak ripple on the three supplies with the same probe and
   bandwidth. Compare both sides of R14-5. Its DC drop divided by
   4.7 Ω estimates TTL load. Note any count errors as supply changes
   within the manual's 11–14 V range. The simulated 88.8888 pattern
   is a load test outside the specified input range.
5. For R15-9 and R15-13 use two probes referenced to common and
   subtract the channels. Calculate mean squared differential voltage
   over whole scan frames divided by 270 Ω. Include the DC component.
   The resistor is shared across six digits. Compare with the installed
   part's rating and temperature derating before drawing conclusions.

| Condition | Source mA | +13 (C14-13 pin 1) | IC14-3.1 | IC14-2.5 | Ripple and observations |
| --- | --- | --- | --- | --- | --- |
| Cold start | | | | | |
| COUNT, no RF | | | | | |
| 11.1111 MHz | | | | | |
| 12.3456 MHz | | | | | |
| Lowest tested supply | | | | | |

## Record the instrument readings

| Check | As found | After service |
|---|---|---|
| Supply / TTL / Mostek rails | | |
| Q14-1 source / IC14-1 pins 1 and 8 | | |
| L14-1 DC resistance and inductance, test frequency | | |
| TP14-1 frequency and duty cycle | | |
| STORE / LOAD widths | | |
| Prescaler input level and output frequency | | |
| Display in COUNT and each band position | | |
