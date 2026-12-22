# Ten-Tec Model 244 Digital Readout

An independent, noncommercial KiCad reconstruction of Ten-Tec's digital
readout for the Model 540 Triton IV. The project follows the factory
assembly boundaries and drawing conventions to support restoration,
troubleshooting and education. Ten-Tec designed the instrument and
published the original drawings and service information.

[Bench procedure and test record](bench/244/procedure.md) ·
[Troubleshooting by symptom](bench/244/README.md) ·
[Simulation index](spice/studies/244/README.md)

## What the instrument measures

The 244 counts the Model 540's VFO signal. The MODE switch adds the
offset needed to display the operating frequency. In COUNT the same
circuit reads the input directly. A quick way to see the distinction
is to leave a generator at 12.500 MHz and turn the switch.

| MODE | Internal preset | Frequency calculation | Panel at 12.500 MHz |
| --- | --- | --- | ---: |
| 1.8–2.0 | 893000 | Input − 10.7 MHz | 1.8000 |
| 3.5–7.5 | 910000 | Input − 9 MHz | 3.5000 |
| 14–30 | 090000 | Input + 9 MHz | 21.5000 |
| COUNT | 000000 | Input | 12.5000 |

These are nominal arithmetic results. The band names describe the
operating frequency. The [band study](spice/studies/244/bands/README.md)
gives the corresponding VFO ranges and the SB-R and CW qualifications.
The radio examples assume the normal SB-N relationship.

## Follow one reading

1. **Condition and divide.** P1 pins 6, 7 and 8 feed INPUT through
   the chassis harness. On 80314, Q14-1 buffers the signal and IC14-1
   amplifies it. IC14-2 divides by ten. Its QD output at pin 11 clocks
   the Mostek MK50398N at IC14-3 pin 25.
2. **Count for 100 ms.** IC14-5 divides 5.242880 MHz by 2²⁰. The
   resulting 5 Hz signal at TP14-1 releases the prescaler during its
   low half. One counted pulse represents 100 Hz at the input.
3. **Hold the reading.** When the gate closes, IC14-6 pin 7 takes
   STORE low at IC14-3 pin 10. Returning high holds the finished count
   on the display while the live counter changes.
4. **Prepare the next gate.** IC14-6 pin 10 raises LOAD at IC14-3
   pin 24. The switch and diode network use digit strobes to program
   the six decades. On 3.5–7.5, adding 125000 pulses to 910000 gives
   1035000. The six-digit counter rolls over to 035000.
5. **Scan the panel.** The display scans independently of the 200 ms
   update cycle. Seven shared drivers select the strokes. Six pairs of
   transistors select the digit. DS15-5 supplies the decimal point and
   green DS15-1 shows hundreds of hertz.

![Three simulated 3.5–7.5 measurements, including rollover and the latched display](spice/studies/244/cycles/cycles2.png)

In the last shaded interval the VFO changes halfway through the gate.
The panel shows 4.2500 MHz, the average of the two indicated frequencies
during that gate. The [complete cycle study](spice/studies/244/cycles/README.md)
also shows COUNT and expanded STORE and LOAD waveforms.

## KiCad project and assembly drawings

Open [244_digital_readout.kicad_pro](244_digital_readout.kicad_pro)
in KiCad 10 and start at the [main wiring sheet](244_digital_readout.kicad_sch).
Keep the [symbol library table](sym-lib-table) and four project-local
symbol libraries with the project. The PCB file is an empty placeholder.
This project covers schematic restoration and circuit studies.

| Assembly | KiCad sheet | Circuit description | Study | Bench |
| --- | --- | --- | --- | --- |
| 244 chassis | [Main wiring](244_digital_readout.kicad_sch) | [Harness and switch](#chassis-and-model-540-interface) | [System](spice/studies/244/README.md) | [Whole instrument](bench/244/procedure.md) |
| 80314 logic | [Schematic](80314_logic_board.kicad_sch) | [Logic README](80314_logic_board.md) | [RF and timing](spice/studies/80314/operation/README.md) | [Logic checks](bench/80314/README.md) |
| 80315 display | [Schematic](80315_display_board.kicad_sch) | [Display README](80315_display_board.md) | [Scan and loading](spice/studies/80315/operation/README.md) | [Display checks](bench/80315/README.md) |
| 80316 mode switch | [Schematic](80316_mode_switch.kicad_sch) | [Switch README](80316_mode_switch.md) | [Programming](spice/studies/80316/operation/README.md) | [Switch checks](bench/80316/README.md) |

Factory references repeat between boards. The redraw inserts the final
two assembly digits, so logic R1 is R14-1 and display R1 is R15-1.
Chassis D1 and D2 are distinct from D16-1 and D16-2. On 80314 use
the sheet labels to locate terminals. The [terminal index](80314_logic_board.md#terminal-index)
retains earlier J14 numbers for cross-reference. Only J14-14 remains
a one-pin symbol on that sheet.

## Chassis and Model 540 interface

The saved octal plug represents one installation. The table follows
the root netlist. Verify the physical plug and radio modification status
before connecting power.

| Path | Connections in the redraw |
| --- | --- |
| Supply | P1 pins 2 and 5 → S1.EC. E1–E4 feed +13, C1 positive, C14-13 pin 1 and J15-14. OFF disconnects the feed. |
| Return | P1 pin 1 → GND, C1 negative, C14-13 pin 2 and J15-15. |
| Signal | P1 pins 6, 7 and 8 → INPUT at C14-12 pin 2. P1 pins 3 and 4 are unused in this drawing. |
| Programming | D5 at IC14-3 pin 22 feeds J16-5 and J15-12. D6 at pin 23 feeds J16-3 and S1.DC. S1C uses D4 at pin 21 and chassis D1/D2. |
| Display blanking | S1.D3 and S1.D4 feed J15-13. The saved circuit passes D6 to the panel only in 14–30 and COUNT. The D6 programming path remains active. |

S1A and S1B on 80316 rotate with chassis S1C, S1D and S1E. The
[bench procedure](bench/244/procedure.md) distinguishes standalone
COUNT, the standard radio installation, the early-radio exception and
multi-accessory harnesses.

## Simulation results and open bench questions

The figures and CSV files are model results. No physical readings are
recorded. Start with these checks when comparing a particular unit.

| Question | Evidence and next measurement |
| --- | --- |
| Is the offset correct? | The [band sweep](spice/studies/244/bands/README.md) checked 421,504 arithmetic points. Verify S1A throws A1 and A3 share the D16-5/D16-6 pair. That link was inferred from the preset table. |
| Why does the first digit disappear? | The manual prints six-digit lower-band presets. The [switch study](spice/studies/80316/operation/README.md) predicts a blank leftmost digit. Compare J16-3 with J15-13 and record the actual face. |
| Will it count weak or high-frequency signals? | The [RF study](spice/studies/244/sensitivity/README.md) got correct division at 100 mV RMS for all 12 nominal frequencies with an estimated 2 µH winding. Check L14-1 and the QD high time at IC14-3 pin 25. Some modeled pulses fall outside the [Mostek timing limits](spice/studies/244/bands/README.md#counter-timing-needs-a-bench-check). |
| Where should C14-15 be set? | The [time-base study](spice/studies/244/timebase/README.md) depends on the unknown crystal load specification. Calibrate with a known reference and record temperature and warm-up. |
| Can normal TTL voltage hide a supply problem? | The [power study](spice/studies/244/power/README.md) predicts 9.77 V on the Mostek rail at 11 V input with all bars lit. Check both rails under load and the installed ratings of R15-9 and R15-13. |
| Can a fault leave a plausible number? | The [fault study](spice/studies/244/faults/README.md) shows how a missing middle stroke or a hidden preset bit can do this. Use the [symptom guide](bench/244/README.md) to choose a probe point. |

## Run the schematic in KiCad

Open the root schematic and choose **Inspect → Simulator**. Use the
schematic's transient command and run. The red dashed box on the left
contains V1, V2 and the directives. Both sources return to P1 pin 1
through GND and are excluded from the BOM and board.

- V1 supplies 13.8 V at P1 pins 2 and 5, ahead of S1E. Both switch
  models default to COUNTER (POS=4). The factory drawing shows OFF.
- V2 drives P1 pins 6, 7 and 8 with a 5 MHz sine at 150 mV peak.
  Edit Vbat, Frf and Vpk in the box to change the stimulus.
- Probe RF, IC14-2 pin 14 (CKA) and pin 11 (QD). At the defaults,
  expect about 2 µs between QD rising edges. The 10 µs transient
  uses a 2 ns maximum step. It covers RF division only. Use the
  [cycle study](spice/studies/244/cycles/README.md) for the 100 ms
  gate, transfer and display sequence.
- Lcoil is an estimated 2 µH and Ctrim is the 32.5 pF midpoint.
  C1 exports as 1000 µF. The printed part values remain unchanged.
  The SN7490A includes the study's estimated TTL clock input network.
  The [validator](spice/validate_80314.py) expects the default settings.

## Reproduce the studies

On Windows use KiCad 10 with its ngspice library, Python 3, NumPy 2,
Matplotlib and SciPy. The scripts use the default KiCad 10 installation
unless KICAD_BIN points to its bin directory. Run from the project root
with Python assertions enabled. Start with the logic validator.

```powershell
python -B spice/validate_80314.py
```

The following commands regenerate the saved study outputs in
[spice/studies](spice/studies). Run the power study before the fault
study to refresh its RF bias input.

```powershell
python -B spice/tools/run_80314_operation.py
python -B spice/tools/run_80315_operation.py
python -B spice/tools/run_80316_operation.py
python -B spice/tools/run_244.py
python -B spice/tools/run_244_cycles.py
python -B spice/tools/run_244_bands.py
python -B spice/tools/run_244_sensitivity.py
python -B spice/tools/run_244_timebase.py
python -B spice/tools/run_244_power.py
python -B spice/tools/run_244_faults.py
```

The studies combine extracted ngspice circuits, behavioral device models
and arithmetic or event-driven counting. Each study documents its fixture
and assumptions. The cycle study simulates RF and display operation in
separate windows. A passing simulation cannot establish the condition of
a physical readout.

## Factory sources and attribution

Ten-Tec, *Model 244 Digital Readout Owner's Manual*, part 74066, is the
primary reference. Keep the [manual scan](literature/Ten-Tec%20Model%20244%20Digital%20Readout.pdf)
local. The page map below also works when the scan is absent.

| PDF page | Printed page | Use |
| ---: | --- | --- |
| 2–3 | 1–2 | Installation, calibration, operating offsets, COUNT and theory |
| 4–5 | 3–4 | Service sequence, DC chart, pin views and presets |
| 6 | 3 | Duplicate of PDF 4 |
| 7 | 5 | Main wiring and three board drawings. The lower scan is clipped. |
| 8 | 6 | Board photographs and front-view digit positions |
| 9 | SN-1-540 p. 3 | Accessory combinations, jumper locations and VFO modification notes |

See the [component datasheets](datasheets), [SPICE models](spice/models)
and [library license](spice/models/KiCad-Spice-Library-LICENSE.txt).
The project is an independent educational reconstruction. Ten-Tec's
factory documentation remains the source for the original design.
