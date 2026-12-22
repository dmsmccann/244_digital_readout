# Ten-Tec Model 244 • 80316 mode switch

[80316 schematic](80316_mode_switch.kicad_sch) · [Chassis wiring](244_digital_readout.kicad_sch) ·
[Programming study](spice/studies/80316/operation/README.md) · [Bench checklist](bench/80316/README.md)

The Model 244 uses the same digit strobes to light the display and to
program a frequency offset. On 80316, S1A and S1B steer two strobes
through six 1N4154 diodes. Two more diodes on the chassis supply the
third programmed digit. The remaining three digits always start at zero.

**Restoration uncertainty.** The S1A markings are faint in Ten-Tec's
[Model 244 manual](literature/Ten-Tec%20Model%20244%20Digital%20Readout.pdf),
printed p. 5 (PDF 7). The saved drawing joins A1 and A3 to the same
diode pair to reproduce the presets on printed p. 4 (PDF 5). Those
presets cannot independently confirm that physical link. Check the
pattern side for a common trace between A1, A3 and the anodes of
D16-5 and D16-6. The tables describe the saved KiCad hierarchy.

## Five sections on one shaft

S16-1 units A and B on 80316 and S1 units C, D and E on the chassis
share a shaft. Both sheets show OFF. In KiCad, AC means the common
contact of section A. The numeral after a section letter identifies
the selected throw. For example, B2 is selected on 3.5–7.5.

| Position | MODE | S1A from D5 | S1B from D6 | S1C from D4 | S1D to DS15-6 | S1E |
| ---: | --- | --- | --- | --- | --- | --- |
| 0 | OFF | Open | Open | Open | Open | Off |
| 1 | 1.8–2.0 | A1 → 9 | B1 → 8 | C1 → 3 | Open | On |
| 2 | 3.5–7.5 | A2 → 1 | B2 → 9 | Open | Open | On |
| 3 | 14–30 | A3 → 9 | Open | Open | D3 passes D6 | On |
| 4 | COUNT | Open | Open | Open | D4 passes D6 | On |

Open means the selected throw has no outgoing circuit. S1.EC comes
from the P1 pins 2 and 5 net in this drawing. E1 through E4 feed +13,
including C1 positive and J15-14. Check installation and plug variants
against the manual before using this drawing for an accessory cable.

## All five terminals

Each J16 reference is a single terminal, pin 1. The factory main wiring
shows 80316 from the pattern side. Factory D1 on the board becomes
D16-1. Chassis D1 and D2 keep their original names.

| Terminal | Signal | Local connection | Other endpoints |
| --- | --- | --- | --- |
| J16-1 | PGM_A, weight 1 | D16-3, D16-4, D16-5 cathodes | Chassis D2 cathode, C14-23.1, IC14-3.14 |
| J16-2 | PGM_B, weight 2 | Tie point only | Chassis D1 cathode, C14-22.1, IC14-3.13 |
| J16-3 | D6 strobe | S16-1.BC | IC14-3.23 and S1.DC |
| J16-4 | PGM_D, weight 8 | D16-1, D16-2, D16-6 cathodes | C14-21.1, IC14-3.11 |
| J16-5 | D5 strobe | S16-1.AC | IC14-3.22, J15-12 and R15-6.2 |

Program C (weight 4) stays on 80314 at IC14-3 pin 12 and C14-20.1.
None of the required digits uses that bit. The manual's text on printed
p. 3 (PDF 4) mentions four inputs but lists only pins 12–14. The
[Mostek pinout](datasheets/Mostek_MK50398_50399_1980.pdf) and netlist
put the fourth input, D, on pin 11. All four 150 pF capacitors return
to +13. There is no dedicated power or ground terminal on 80316.

D4 at IC14-3 pin 21 branches to J15-11, R15-2.1 and S1.CC.
On 1.8–2.0, S1.C1 sends D4 to both chassis diode anodes. Separately,
S1.D3 and S1.D4 join J15-13 and R15-3.1. Opening S1D suppresses the
leftmost display digit while **D6 still programs the counter** at J16-3.
See the [80315 display paths](80315_display_board.md).

## Diode matrix

A high strobe drives the selected anode (pin 2). Current flows toward
the program input through the cathode (pin 1). Internal pull-downs
return undriven inputs low. The diodes isolate the shared inputs from
other strobe lines.

| Diode | Anode contact | Cathode | Contribution |
| --- | --- | --- | --- |
| D16-1 | S16-1.B1 | D | 8 at D6 |
| D16-2 | S16-1.B2 | D | 8 at D6 |
| D16-3 | S16-1.B2 | A | 1 at D6 |
| D16-4 | S16-1.A2 | A | 1 at D5 |
| D16-5 | S16-1.A1 and A3 | A | 1 at D5 |
| D16-6 | S16-1.A1 and A3 | D | 8 at D5 |
| Chassis D1 | S1.C1 | B | 2 at D4 |
| Chassis D2 | S1.C1 | A | 1 at D4 |

## From strobes to frequency

Read each binary-coded decimal group in **D C B A** order, weights
8, 4, 2, 1. D6 is the most significant decade. D3, D2 and D1 each
receive 0000 in every operating position.

| MODE | D6 | D5 | D4 | Internal preset | Predicted no-input face |
| --- | --- | --- | --- | --- | --- |
| 1.8–2.0 | 1000 | 1001 | 0011 | 893000 | 9.3000 |
| 3.5–7.5 | 1001 | 0001 | 0000 | 910000 | 1.0000 |
| 14–30 | 0000 | 1001 | 0000 | 090000 | 09.0000 |
| COUNT | 0000 | 0000 | 0000 | 000000 | 00.0000 |

Ten-Tec prints 89.3000 and 91.0000 for the lower bands. The saved S1D
wiring hides the first digit of each. Record the actual behavior before
changing any wiring. The manual allows variation in the last two digits.

The [80314 logic board](80314_logic_board.md) counts upward in 100 Hz
units. After adding the input count, keep the last six decimal digits.
At 12.500 MHz, 125000 counts plus 893000 gives 1018000. Rollover leaves
018000, so the panel reads 1.8000 MHz. With 910000 the same input gives
3.5000 MHz. At 5 MHz, adding 090000 gives 14.0000 MHz. COUNT adds zero.
These are arithmetic examples. The study below tests preset loading.

![Digit selection and diode currents for the 893000 preset](spice/studies/80316/operation/programming.png)

During LOAD, read each program group near the end of its strobe.
For example, as D5 gives way to D4, program D takes time to discharge.
A scope trace taken too early can suggest the wrong digit. The
[study](spice/studies/80316/operation/README.md) shows the transition
and the expected results of opening individual diodes.
