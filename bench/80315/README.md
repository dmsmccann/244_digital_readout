# 80315 display bench checklist

[Board terminal tables](../../80315_display_board.md) ·
[Simulated traces](../../spice/studies/80315/operation/README.md) ·
[80314 checks](../80314/README.md)

Proposed tests only. No hardware readings have been recorded.
Use Ten-Tec's [manual](../../literature/Ten-Tec%20Model%20244%20Digital%20Readout.pdf)
printed pp. 3–4 (PDF 4–5) for service limits, p. 5 (PDF 7) for wiring
and p. 6 (PDF 8) for the front view. DS15-1 is at the right from the front.

## Setup and DC checks

- [ ] Record serial number, board markings, mode, supply, signal source,
  scope probe and observed digits. Photograph the front and rear.
- [ ] With power disconnected verify the harness against the actual
  accessory arrangement. Confirm J15-15 to P1 pin 1 and the switched
  feed to J15-14. Observe static precautions around IC14-3.
- [ ] Check continuity between S1.DC and J15-13 through the switch.
  Expect an open contact on both lower bands and continuity on 14–30
  and COUNT. Record any difference, including alternate wiring.
- [ ] Use a verified 13.8 V setup in COUNT. Attach high-impedance ×10
  probes with power off. Reference grounded probe clips only to common
  at J15-15. Identify transistor leads from the top-view factory legend
  and the installed part.
- [ ] Measure J15-14 and Q15-14 through Q15-19 emitters against J15-15.
  The manual gives +13.8 V at these emitters. Investigate deviations
  over 20% from listed nonzero DC readings before chasing pulses.
  Q15-1 through Q15-13 emitters should be at ground. Investigate any
  appreciable drop back to J15-15. Use the scope for bases, collectors
  and all DNM points.

## Scan and segment checks

1. [ ] Start with no RF in COUNT. Record the reading and point location.
   Then use a known 10 MHz signal per the 80314 setup. Expect about
   10.0000 MHz. For a varied pattern use 12.3456 MHz if available.
   A stable wrong number with correctly drawn digits calls for checking
   the counter and preset first.
2. [ ] Trigger on J15-12 (D5) and view at least 3 ms. Compare J15-8
   through J15-13 with IC14-3 pins 18–23 in COUNT. Expect one pulse
   per digit per frame, each about one sixth of the frame. Record
   adjacent slot spacing and same-digit repetition separately. Ten-Tec
   gives 2–3 kHz scan. The model interprets this as slot rate, giving
   333–500 µs slots and 2–3 ms frames. The 5 Hz counter gate is separate.
3. [ ] Follow a missing enable through its 220 kΩ input, NPN collector,
   PNP base and package pin 14. A high input should pull the PNP base
   below its emitter and raise the anode. Compare with a working digit.
   If only DS15-6 is dark, compare pin 23 with J15-13 in each mode.
4. [ ] For 12.3456, trigger on D5. Expect a, b, d, e and g high
   during the 2. Check the corresponding NPN collectors for low-going
   pulses. If a stroke is absent everywhere, follow its shared path.
   If absent on only one numeral position, check that package pin and
   its joint with a pattern requiring the stroke.
5. [ ] Measure both ends of a 270 Ω resistor relative to common.
   Subtract collector voltage from cathode voltage and divide by 270 Ω
   at slot center. For the point use DS15-5 pin 9 voltage divided by
   330 Ω. Expect point current only during D5. Simulated examples are
   about 40 mA per stroke and 34 mA for the point. These are comparisons,
   not factory limits.
6. [ ] Expand the handoff between two unlike digits to about 1 µs/div.
   Compare outgoing and incoming pin 14 waveforms with a changing
   segment current. Look for persistent conduction into the next slot
   and photograph any faint extra strokes. Anode voltage alone cannot
   establish LED current. Record actual blanking and visible symptoms.
7. [ ] Remove the signal and record each band's leftmost digit and
   point. Compare with the [preset table](../../spice/studies/80315/operation/README.md).
   Ten-Tec allows the two rightmost digits to wander. Resolve the S1D
   discrepancy by continuity and observation before changing wiring.

## As-found record

| Check | Mode and input | Reading or trace file | Finding |
| --- | --- | --- | --- |
| Feed and returns | | | |
| S1D continuity | | | |
| D1–D6 widths and period | | | |
| Segment and point currents | | | |
| Digit handoff | | | |
| No-input readings | | | |
