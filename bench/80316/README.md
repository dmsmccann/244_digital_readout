# 80316 mode switch bench checklist

[Board and pin map](../../80316_mode_switch.md) ·
[Simulated traces and faults](../../spice/studies/80316/operation/README.md) ·
[Ten-Tec manual](../../literature/Ten-Tec%20Model%20244%20Digital%20Readout.pdf)

Proposed tests only. Record the as-found wiring before any changes.
Use printed pp. 3–5 (PDF 4–7, with PDF 6 a duplicate) for service
checks and the main wiring. The switch is drawn from the pattern side.

## Power disconnected

- [ ] Record serial number, switch markings and harness arrangement.
  Photograph both sides. Disconnect the accessory cable and verify the
  supply has discharged. Observe static precautions around IC14-3.
- [ ] Identify the wipers by continuity. J16-5 goes to S16-1.AC and
  J16-3 to S16-1.BC. Verify B at J16-2 goes to chassis D1 cathode.
  It has no local diode branch.
- [ ] Check each wiper against the metal contact or anode listed below.
  Expect near lead resistance through a closed contact. A dash means
  no intended connection to a wired throw. Parallel paths may affect
  in-circuit resistance. Record intermittent contacts separately.

| MODE | AC to anode | BC to anode | S1.CC to chassis anodes | S1.DC to J15-13 | S1.EC to J15-14 |
| --- | --- | --- | --- | --- | --- |
| OFF | — | — | — | Open | Open |
| 1.8–2.0 | D16-5/6 | D16-1 | D1/D2 | Open | Closed |
| 3.5–7.5 | D16-4 | D16-2/3 | — | Open | Closed |
| 14–30 | D16-5/6 | — | — | Closed | Closed |
| COUNT | — | — | — | Closed | Closed |

- [ ] **Resolve S1A first.** With the shaft in OFF, check directly
  between A1 and A3 and from each to the D16-5/6 anodes. The drawing
  predicts a permanent link even in OFF. Trace the foil if readings
  disagree. Check A2 separately to D16-4.
- [ ] Inspect polarity against the [diode table](../../80316_mode_switch.md#diode-matrix).
  The banded cathode faces the program input. Compare forward and
  reverse diode readings on isolated paths. Avoid applying a diode
  tester across connected MOS inputs. In-circuit readings alone can
  include parallel branches.

## Powered checks

1. [ ] Use the [80314 setup](../80314/README.md) with the verified
   accessory arrangement and 13.8 V input. Start in COUNT with no RF.
   Attach low-capacitance ×10 probes with power off. Use common at
   GND (P1 pin 1) or J15-15 for scope ground. No J16 terminal is ground.
2. [ ] Confirm IC14-3 pin 1 near 11 V and pin 17 at common. Apply
   Ten-Tec's 20% screening rule only to listed nonzero DC readings.
   Use a scope at pulse and DNM points. Check TP14-1 for 5 Hz and
   pin 24 for a positive LOAD following active-low STORE on pin 10.
3. [ ] Trigger on LOAD. Capture at least 6 ms and compare D6 at
   J16-3, D5 at J16-5 and D4 at S1.CC with IC14-3 pins 23, 22 and 21.
   Expect successive slots about 400 µs apart at the modeled scan rate.
   Identify a complete scan within LOAD. Allow at least 2 µs of LOAD
   before a rising strobe used for the check.
4. [ ] Read A, B, C and D at IC14-3 pins 14, 13, 12 and 11. Compare
   each with the table late in the active strobe through its falling
   edge. At 11 V logic, look for low ≤ 2.2 V and high ≥ 7.5 V.
   For another VSS use 0.2 × VSS and VSS − 3.5 V respectively per
   [Mostek V-26](../../datasheets/Mostek_MK50398_50399_1980.pdf).
   Early in the slot an old bit may persist for about 20 µs in the
   model. Record actual settling and probe capacitance.

| MODE | High on D6 | High on D5 | High on D4 | Internal word | Observed face |
| --- | --- | --- | --- | --- | --- |
| 1.8–2.0 | D | A, D | A, B | 893000 | |
| 3.5–7.5 | A, D | A | None | 910000 | |
| 14–30 | None | A, D | None | 090000 | |
| COUNT | None | None | None | 000000 | |

5. [ ] Verify all four lines are low late in D3 through D1. C should
   stay low in every slot. If B is missing on D4 at 1.8–2.0, check
   S1.C1 and chassis D1. If D5 loses the same bit on both outer bands,
   compare D16-5 (A) and D16-6 (D) and their shared contact path.
6. [ ] Compare J16-3 with J15-13 in all modes. The saved circuit passes
   D6 to the display only in 14–30 and COUNT. A fault confined to D6
   programming can be hidden by blanking. Verify pins 11 and 14 during
   D6 even if the five visible digits look correct. Record whether the
   actual face shows the manual's leading 8 and 9. Allow variation in
   the two rightmost digits with no signal.
7. [ ] If the program bits are correct but the frequency is wrong,
   compare a known input in COUNT and the selected band. For example,
   12.500 MHz should give 12.5000 in COUNT and 3.5000 on 3.5–7.5.
   Check the [logic board](../80314/README.md) for a common counting
   error before adjusting the time base.

| Record | As found | Trace or photo | Follow-up |
| --- | --- | --- | --- |
| Serial, supply, probe and source | | | |
| A1–A3 link and contact map | | | |
| D6 programming versus display | | | |
| LOAD timing and strobe widths | | | |
| Program levels and settling | | | |
| Known-frequency comparison | | | |
