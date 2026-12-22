# Ten-Tec Model 244 source map

## Local project

Resolve paths from the Model 244 project root. Recheck the live hierarchy before
drawing conclusions from this initial inventory.

| File | Role |
| --- | --- |
| `244_digital_readout.kicad_pro` | KiCad project |
| `244_digital_readout.kicad_sch` | Root sheet and inter-board connections |
| `80314_logic_board.kicad_sch` | 80314 Logic Board |
| `80315_display_board.kicad_sch` | 80315 Display Board |

Both children were empty at initial inspection. The factory 80316 MODE SW
assembly had no separate sheet. Look for it on the root or in later additions
before declaring it missing. Keep the switch wiring distinct from 80314.

## Factory scan

Ten-Tec Model 244 Owner's Manual, part 74066, is available locally at
`../triton_540/literature/Ten-Tec Model 244 Digital Readout.pdf`.
If relocated, look for the Model 244 manual in local literature. Keep the
scan local. This nine-page copy has no searchable text layer.

| PDF | Printed | Evidence |
| --- | --- | --- |
| 1 | Cover | Model identification |
| 2 | 1 | Installation, VFO injection, WWV calibration, early plug exception |
| 3 | 2 | SB-R and CW offsets, COUNT input, input divider and time base |
| 4 | 3 | Transfer and preset, supply regulation, display and servicing |
| 5 | 4 | Scan timing, no-input presets, voltages, IC types and top-view pin diagrams |
| 6 | 3 | Duplicate of printed page 3 |
| 7 | 5 | Main wiring above 80314, then 80315 and 80316 below. Lower drawing is clipped in this scan |
| 8 | 6 | Board photos, IC locations, C15 and digit positions |
| 9 | 3 of SN-1-540 | Accessory combinations, jumper locations and VFO modification footnotes |

## Wiring and orientation

- PDF 7 shows boards from the pattern side in the main diagram. Read
  individual drawing legends independently. PDF 4 describes the display
  terminals from the rear. PDF 8 shows the front with DS-6 at left and
  DS-1 at right. PDF 5 shows semiconductor pinouts from above.
- In standalone COUNT, PDF 3 identifies octal pin 1 as ground, 2 as +12 VDC
  and 6, 7 and 8 as the joined signal input. For a radio installation, select
  the full accessory combination on PDF 9. With the 540 and 244 alone, check
  the 244 plug for 6-7-8 and the applicable 2-5 or 4-5 jumper. PDF 2 calls
  out serials below 1400 without the VFO modification. Verify modification
  status and existing cables before recommending any jumper change.
- Trace S1 sections and the 80316 diode network through the main diagram to
  IC-3. PDF 4 mentions four program lines but gives pins 12 through 14.
  Resolve that discrepancy from the drawing and MK50398N pinout before
  assigning a fourth line. Check each switch position separately.

## Diagnostic checkpoints

- **80314 input** (PDF 3, 5, 7). Q1 feeds IC-1 MC1350P and IC-2 SN7490AN.
  The divide-by-ten stage converts 5 to 21 MHz into 0.5 to 2.1 MHz for
  IC-3 MK50398N. Check IC-2 reset if the signal disappears there.
- **Time base** (PDF 3-5). IC-5 MC14521B divides 5.24288 MHz by 2^20
  to give 5 Hz at TP-1. A 200 ms period gives a 100 ms counting window
  at 50 percent duty. Check IC-6 MC14528B outputs 7 and 10 and trace to
  IC-3 pins 10 and 24. Verify pairing and edge order on the schematic.
- **Preset** (PDF 5). With no input the manual prints 89.300 0 for 1.8-2.0,
  91.000 0 for 3.5-7.5 and 9.000 0 for 14-30. The two rightmost digits
  may vary even with the input grounded. Compare the selected preset before
  attributing an offset to C15.
- **80315** (PDF 4-5, 8). Q1-Q7 drive shared segments. Q8-Q19 form six
  Darlington digit enable pairs. Expect each enable pulse to occupy one sixth
  of a scan. The manual gives 2-3 kHz scan frequency, distinct from TP-1.
- **Service** (PDF 2-5). Observe static precautions for IC-3. Use the voltage
  chart's 20 percent screening criterion only for listed DC readings. DNM
  means do not measure DC there. Use a scope for pulses. Distinguish Model
  540 VFO injection R27 on 80277 from Model 244 time-base C15 on 80314.
  Check mode, reference source and expected offset before changing either.
