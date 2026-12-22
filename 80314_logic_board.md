# Ten-Tec Model 244 • 80314 logic board

Independent schematic redraw of Ten-Tec drawing 2-1-77, Owner's Manual
74066, printed page 5 (PDF 7). The dashed boundary encloses 80314.
The pins are viewed from the top. The main diagram above the original
uses a pattern-side view for 80315 and 80316.

## Reference convention

Insert the board suffix 14 between the component prefix and its factory
number. For example, R1 maps to R14-1, IC-3 to IC14-3 and TP1 to TP14-1.
D1 through D6 on the display terminals are signal names. The zener is D14-1.

## Terminal index

The 20 named sheet connections use hierarchical labels. Search by
the factory marking in the first column. The J14 numbers preserve
the earlier documentation index. Only J14-14 (UP/DN) remains a
one-pin symbol on the logic sheet. The root sheet connects A, B,
D6, D and D5 to 80316 terminals J16-1 through J16-5 respectively.
The root also connects a–g, D1–D6, +13 and GND to 80315 terminals
J15-1 through J15-15 in that order. D5 and D6 retain their branches
to 80316. The root shows S1C common on D4, S1D common on D6
and S1E common on P1 pins 2 and 5. P1 uses the jumper arrangement on
printed page 5 (PDF 7). Check accessory and early-radio variants before use.
The chassis wiring has not been physically verified.

| Factory marking | Earlier index | On 80314 | Factory destination |
|---|---|---|---|
| a through g | J14-1 through J14-7 | IC14-3 pins 3 through 9 respectively | 80315 matching segments |
| D6 through D1 | J14-8 through J14-13 | IC14-3 pins 23 through 18 respectively | D1–D5 direct to 80315, D6 via S1D posts 3 and 4. D5 and D6 also feed 80316 |
| UP/DN | J14-14 | IC14-3 pin 28, R14-19 | Open in main drawing |
| A | J14-15 | IC14-3 pin 14, C14-23 | 80316 A and S1C diode branch |
| B | J14-16 | IC14-3 pin 13, C14-22 | 80316 B and S1C diode branch |
| D | J14-17 | IC14-3 pin 11, C14-21 | 80316 D |
| C | J14-18 | IC14-3 pin 12, C14-20 | Open in main drawing |
| INPUT | J14-19 | C14-12 to Q14-1 gate | P1 signal via shielded lead |
| GND | J14-20 | Common return | P1 pin 1 and chassis |
| +13 | J14-21 | Supply rail | Switched P1 supply, external reservoir capacitor and 80315 |

Printed page 3 mentions four lines but gives only pins 12 through 14.
The drawing includes pin 11. Pin 27 is unconnected as drawn. The
dashed shield marks on the IC14-2 to IC14-3 signal are graphical annotations.

## How it works, component by component

The Model 244 counts the Model 540's variable-frequency oscillator (VFO)
and applies a band-dependent offset so the display reads operating frequency.
In COUNT the offset is zero. A good first test is a known 10 MHz signal
in COUNT. Expect **10.000 0** on the display, 1 MHz at IC14-2 pin 11
and 5 Hz at TP14-1. Those three readings check different parts of the board.

The [Ten-Tec manual](literature/Ten-Tec%20Model%20244%20Digital%20Readout.pdf)
covers operation and alignment on printed pages 1–2 (PDF 2–3), timing
and service on pages 3–4 (PDF 4–5), the drawing on page 5 (PDF 7) and
component locations on page 6 (PDF 8).

### Power and bias

| Parts | What they do |
|---|---|
| +13 (C14-13 pin 1), GND (P1 pin 1), C14-13 | Bring in the switched supply and return. C14-13 is the 100 µF board reservoir. The larger capacitor in the main diagram is external. |
| R14-1, D14-1, C14-1 | Feed, clamp and bypass the Mostek rail. At 13.8 V, roughly 59 mA flows through 47 Ω to an 11 V rail. The counter and Zener share that current. IC14-3 uses the older PMOS convention, with VSS positive and VDD at ground. |
| IC14-4, R14-2, R14-3, C14-3 | Divide the regulator reference at pin 6 by 12 / (12 + 4.7). A 7.15 V reference gives about 5.14 V at pin 5. C14-3 smooths this reference. |
| R14-4, C14-4, R14-5, C14-5 | Feed output voltage back to pin 4, compensate the loop, sense current across 4.7 Ω and bypass the TTL rail. Measure the regulated rail after R14-5 at IC14-2 pin 5. |
| C14-16, L14-2, C14-17 | Bypass the divider supply and filter the feed to IC14-6. These CMOS stages run near the incoming supply, well above the TTL rail. |

### From the VFO socket to the first counted edge

1. C14-12 couples the signal into Q14-1. R14-13 returns the gate to
   ground and R14-12 sets source bias. The JFET source follower keeps
   the counter from heavily loading the VFO. C14-11 passes the RF to
   IC14-1 pin 4 while keeping the two DC bias points separate.
2. R14-14 and C14-6 filter the MC1350 supply at pin 2. R14-9 and
   C14-8 set and bypass the gain-control input at pin 5. R14-7 and
   C14-9 provide the return and RF bypass for the other input at pin 6.
3. R14-11 supplies the collector network. C14-10 holds pin 1 near
   RF ground. L14-1 connects the two collectors and R14-10 damps the
   response. C14-7 takes the amplified RF from pin 8 to IC14-2 pin 14.
   R14-8 and the TTL input current establish the clock input bias.
4. IC14-2 divides by two at pin 12. That output drives pin 1 of the
   divide-by-five section. Pin 11 therefore repeats once per ten input
   cycles. R14-6 pulls that signal toward the incoming rail for IC14-3
   pin 25. Probe this point with a scope rated for the supply voltage.
   The high portion occupies roughly two counts in ten.

### One reading every 200 ms

Y14-1, IC14-5 pins 4 and 6, R14-15, R14-16, C14-14 and C14-15 form
the time base. R14-16 provides DC feedback, R14-15 limits crystal drive
and C14-15 trims the load. Dividing 5,242,880 Hz by 2²⁰ gives 5 Hz
at IC14-5 pin 12, brought out as TP14-1.

| TP14-1 event | What happens |
|---|---|
| Low for about 100 ms | R14-21 and R14-20 bring IC14-2 pin 2 low. Pin 3 stays high. The prescaler runs and IC14-3 counts rising edges on pin 25. |
| Rising edge | IC14-2 pin 2 rises, resetting the prescaler. IC14-6 pin 4 triggers the first one-shot. R14-17 and C14-18 set its width. Pin 7 pulls IC14-3 pin 10 (STORE) low so the display latch follows the finished count. |
| End of STORE | Pin 7 returns high to hold the reading. IC14-6 pin 6 falls at pin 11, triggering the second one-shot. R14-18 and C14-19 set the positive LOAD pulse from pin 10 to IC14-3 pin 24. |
| Rest of the high half-cycle | IC14-3 has loaded the next preset, the display retains the previous result and IC14-2 remains reset until the next falling edge. |

A 10 MHz input gives 1,000,000 pulses per second after division. The
100 ms window admits 100,000 pulses. **One count represents 100 Hz.**
A missed or extra input edge near a gate boundary can change the last digit.

### How the band offset and display work

R14-19 pulls UP/DN high for upward counting. The mode switch and
80316 use the digit strobes to present a different binary-coded decimal
(BCD) value during each digit time. IC14-3 reads A, B, C and D on
pins 14, 13, 12 and 11 with weights 1, 2, 4 and 8. C14-23, C14-22,
C14-20 and C14-21 respectively bypass these lines to the supply.
The counter rolls over at 1,000,000. For example, 910,000 plus 125,000
leaves 35,000, displayed as 3.500 0 MHz.

| MODE | No-input preset | Example input | Calculated display |
|---|---:|---:|---:|
| COUNT | 000000 | 10.000 MHz | 10.000 0 |
| 1.8–2.0 | 893000 | 12.500 MHz | 1.800 0 |
| 3.5–7.5 | 910000 | 12.500 MHz | 3.500 0 |
| 14–30 | 090000 | 5.000 MHz | 14.000 0 |

The three internal band presets match the service table. The modeled
display blanks the leading digit on both lower bands. The two rightmost digits
can vary with no signal. The examples use arithmetic and ideal programming.
The actual 80316 harness has yet to be exercised.

C14-2 controls display scanning independently of the 5 Hz gate. IC14-3
scans D6 through D1 on pins 23 through 18 while pins 3–9 provide the
shared a–g pattern. The 80315 drivers light one digit at a time. At a
2.5 kHz step rate each digit gets a turn every 2.4 ms. A missing stroke
on every digit points toward a segment line. For a dark digit, check its enable path
and the selected S1D position for DS15-6.

## What a healthy board should show

Use the [bench checklist and full factory voltage chart](bench/80314/README.md)
for probe locations and fault isolation. The values below are model
predictions at 13.8 V relative to GND (P1 pin 1). No physical unit was measured.

| DC probe | Ten-Tec | Simulated | Interpretation |
|---|---:|---:|---|
| Q14-1 source | 2.5 V | 2.54 V | Check the gate near 0 V and drain at supply first. |
| IC14-1 pin 2 | 12.4 V | 12.33 V | Supply after R14-14. |
| IC14-1 pins 4 / 5 / 6 | 4.3 / 4.6 / 4.3 V | 4.12 / 4.68 / 4.08 V | The two signal inputs should have similar bias. |
| IC14-1 pins 1 / 8 | 7.1 / 12.9 V | 12.90 / 12.89 V | **Unresolved factory discrepancy.** See below. |
| IC14-2 pins 3 and 5 | 5.1 V | 5.14 V | TTL reset bias and supply. |
| IC14-3 pins 1 and 2 | 11 V | 11.03 V | 20 mA assumed counter load. |
| IC14-4 pins 2 / 3 | 5.2 / 5.1 V | 5.26 / 5.14 V | About 0.12 V across R14-5 at the assumed load. |

**Resolve the MC1350 discrepancy before replacing parts.** The drawing
and KiCad netlist put L14-1 directly between pins 1 and 8. With 0.5 Ω
winding resistance the model gives only 3 mV across it. The printed
readings differ by 5.8 V. Check the pin orientation, measure both ends
against the same ground, then check winding continuity with power off.
Record the measured values and board revision. The printed 7.1 V remains
in the chart until that conflict is resolved.

### Oscilloscope checks in COUNT

The RF simulation applies a sine wave of 100 mV RMS **at INPUT (C14-12 pin 2)**.
The 2 µH case uses a modeled TTL input and no added probe capacitance.
Compare frequency first. Amplitudes are estimates, especially at pin 14.

| INPUT | Q14-1 source | IC14-2 pin 14 | Pin 12 / pin 1 | Pin 11 / IC14-3 pin 25 |
|---:|---:|---:|---:|---:|
| 5 MHz | 0.199 Vpp | 1.22 Vpp | 2.50 MHz | 0.50 MHz |
| 10 MHz | 0.198 Vpp | 1.88 Vpp | 5.00 MHz | 1.00 MHz |
| 21 MHz | 0.193 Vpp | 2.28 Vpp | 10.50 MHz | 2.10 MHz |

Check the divided signals during TP14-1 low. The model predicts about
0.50 V low and 3.15 V high at IC14-2 pin 2. Trigger on TP14-1 rising
to see **STORE low for 53 µs**, immediately followed by **LOAD high
for 5.42 ms**. The first pulse is easy to miss at the 200 ms time scale.

![Simulated 10 MHz clock and divided output, STORE and LOAD](spice/studies/80314/operation/scope.png)

### What the adjustments change

- **L14-1** has 20 turns. A single-layer air coil 6.35 mm in diameter
  and 5.08 mm long would be about 2 µH. The winding and core are
  unverified. At 5 MHz the short transient sweep gave 1.23 Vpp at the
  clock with 2 µH and 2.63 Vpp with 8 µH. Use the sweep to interpret
  weak drive at one end of the band.
- **C14-15** changes the crystal load. Increasing capacitance lowered
  the passive network's resonance in the study. Use a known frequency
  in COUNT for calibration. The Model 540 injection control R27 on
  80277 affects drive level. It does not set the 244 time base.

![Small-signal coil sensitivity and passive trimmer sweep](spice/studies/80314/operation/sweeps.png)

See the [operation study](spice/studies/80314/operation/README.md) for
the calculation, loading assumptions, CSV results and rerun instructions.

## Parts and evidence

The six package symbols in Logic_80314 use the factory pin positions.
IC14-1 and IC14-4 adapt the pin definitions from the Triton 540 libraries
model_249 (MC1350) and triton_iv (MC1723CL). IC14-1 pins 1 and 8 are
collector outputs. The schematic keeps the CP markings on IC14-5 and IC14-6.
The voltage chart on printed page 4 lists the B family. The divider
output is Q14-20 at pin 12 and the decade output is QD at pin 11.
See the [divider pinout](https://www.onsemi.com/pdf/datasheet/mc14521b-d.pdf)
and [decade counter pinout](https://www.ti.com/lit/ds/symlink/sn74ls93.pdf).

Check the faint markings against a clearer print or the unit before
ordering parts. The provisional readings are C14-14 82 pF, R14-15 560 ohms,
R14-16 1.8 MΩ, R14-21 3.3 kΩ and the choke L14-2 (RFC) 1 mH. Y14-1's 5.24288 MHz
value comes from printed page 2. L14-1 is specified in turns.

The four original datasheets and the Q14-1, IC14-1 and IC14-4 models
are unchanged copies from triton_540. The MC1723CL envelope model omits
unused pin 9. D14-1 links to the unsuffixed 1N4741 in the Digitron sheet.
The [Diodes Inc. A-series sheet](datasheets/DiodesInc_1N4728A-1N4761A_DS18007_2015.pdf)
remains available for the 1N4741A SPICE approximation.

## SPICE models and tests

See the [Model 244 integration study](spice/studies/244/README.md) for
the loaded display and switch tests. All four stored presets match the targets.
S1D enables DS15-6 only on 14–30 and COUNT. The isolated tests below
use ideal program sources and bypass the switch.

Run `python spice/validate_80314.py` from the project directory with
KiCad 10 installed. Set `KICAD_BIN` if the Windows installation differs.
The [validator](spice/validate_80314.py) exports a temporary root netlist,
checks supply voltages, then tests individual models and connected stages.
The four PGM labels distinguish program inputs from segment outputs
in case-insensitive SPICE. The physical wiring is unchanged.

| Reference | Model | Implementation |
|---|---|---|
| D14-1 | [DI_1N4741A](spice/models/DI_1N4741A.sub) | Diodes Inc. 11 V A-grade approximation. Model A,K maps to KiCad pins 2,1. |
| IC14-2 | [SN7490A](spice/models/SN7490A.sub) | Native falling-edge /2 and /5 sections, reset and preset. QD releases to R14-6 when high. |
| IC14-3 | [MK50398N](spice/models/MK50398N.sub) | Six BCD decades, up/down, inhibit, clear, carry, transparent-low STORE, strobe-selected presets and multiplexed segments. VSS is positive. |
| IC14-5 | [MC14521B](spice/models/MC14521B.sub) | Q18 through Q24, reset, nominal frequency or external clock. |
| IC14-6 | [MC14528B](spice/models/MC14528B.sub) | Two retriggerable one-shots using external resistors and capacitors and the onsemi page 4 pulse-width formula. |
| Y14-1 | [XTAL5242880](spice/models/XTAL5242880.sub) | Series motional RLC with parallel capacitance. |

The Zener and crystal come from KiCad-Spice-Library. Their file headers
identify the source paths. The [library license](spice/models/KiCad-Spice-Library-LICENSE.txt)
is included. The crystal omits the library's forced initial current.
The chosen 40 Ω series resistance, 5 pF shunt capacitance and Q of 80,000
are illustrative. Replace them with measured parameters for alignment.
The SN7490A follows the signal order of the library's PSpice 7490A with
explicit supply pins. All four IC implementations are behavioral models.

### Interpretation

- With 13.8 V applied, the 2 µs board check gave 11.05 V at D14-1
  and 5.14 V at IC14-2 pin 5. The [root simulation](README.md#run-the-schematic-in-kicad)
  uses 2 µH for L14-1 as an estimate and 32.5 pF at midrange for C14-15.
  The drawing retains 20 turns and 5–60 pF. The coil geometry and core
  are unknown.
- IC14-5 defaults to an ideal 5,242,880 Hz reference. Q20 has a 200 ms
  period and a 100 ms gate. Set EDGE=1 for a driven IN2 clock.
  The independent crystal sweep checks series resonance. The
  [active time-base study](spice/studies/244/timebase/README.md) examines
  initial growth, C14-15 pulling and divider error. Startup and absolute
  accuracy on the physical board remain unverified.
- The timing test starts 100 µs before the Q20 edge. At 13 V,
  IC14-6 pin 7 went low for 51.4 µs, then pin 10 went high for 5.30 ms.
  Use Gear integration and at most 100 ns steps for these pulses. Coarse
  timesteps can miss triggers. The 5 MHz digital chain test uses 2 ns.
- The 5 MHz test drives IC14-2 directly. IC14-3 registered 12 counts
  over 120 input cycles. The preset tests use ideal strobe-driven BCD
  sources for 893000, 910000 and 090000. The scan uses FSC=2500 steps/s
  and BLANK=5 µs, independent of C14-2. A six-digit frame takes 2.4 ms.
- These tests leave RF sensitivity, actual mode-switch and display loads,
  propagation limits, full-cycle readings and bench calibration open.

## Additional component datasheets

| Reference | Local copy | Source |
|---|---|---|
| IC14-2 | [SN7490AN](datasheets/TI_SN7490A_SDLS940A.pdf) | [Texas Instruments SDLS940A](https://www.ti.com/lit/ds/symlink/sn74ls93.pdf) |
| IC14-3 | [MK50398N](datasheets/Mostek_MK50398_50399_1980.pdf) | [Mostek 1980 Industrial Products Data Book](https://www.bitsavers.org/components/mostek/_dataBooks/1980_Mostek_Industrial_Products_Data_Book.pdf#page=60), V-23 through V-28 |
| IC14-5 | [MC14521CP](datasheets/Motorola_MC14521CP_McMOS_1973.pdf) | [Motorola McMOS 1973, pp. 7-178 through 7-182](https://bitsavers.trailing-edge.com/components/motorola/_dataBooks/1973_Motorola_McMOS_Data_Book.pdf#page=278), advance information |
| IC14-6 | [MC14528CP](datasheets/Motorola_MC14528CP_McMOS_1973.pdf) | [Motorola McMOS 1973, pp. 7-196 through 7-199](https://bitsavers.trailing-edge.com/components/motorola/_dataBooks/1973_Motorola_McMOS_Data_Book.pdf#page=296) |
| D14-1 | [1N4741](datasheets/Digitron_1N4728-1N4764.pdf) | [Digitron](https://digitroncorp.com/Digitron/media/Files/Datasheets/1N4728-1N4764.pdf), 11 V on page 1, 10% tolerance without suffix on page 2 |
| Y14-1 | [Representative HC49/U](datasheets/Jauch_HC49-U_representative.pdf) | [Jauch series](https://www.jauch.com/downloadfile/57fde2a148b18_8265f01f7ead9fd068d0/hc49-u.pdf), [5.24288 MHz example](https://shop.ret.hu/en/passive-components/crystals-oscillators-ceramic-resonators/crystals/62-00-33) |
| IC14-5 | [MC14521B](datasheets/onsemi_MC14521B_Rev11.pdf) | [onsemi Rev. 11](https://www.onsemi.com/download/data-sheet/pdf/mc14521b-d.pdf) |
| IC14-6 | [MC14528B](datasheets/onsemi_MC14528B_Rev10.pdf) | [onsemi Rev. 10](https://www.onsemi.com/download/data-sheet/pdf/mc14528b-d.pdf) |

The Motorola sheets list the CP parts drawn on 80314, both in plastic
case 648. The onsemi B-series sheets support the behavioral models
and the voltage chart on printed page 4. Confirm installed suffixes
on the actual board.

The Jauch Q5,242880-S-30-30/30-FU is a 30 pF load example. The manual
specifies the frequency. The original manufacturer, case and load
capacitance remain unknown. The existing crystal model retains its
estimated parameters.
