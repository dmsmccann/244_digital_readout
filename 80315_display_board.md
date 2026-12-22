# Ten-Tec Model 244 • 80315 display board

[KiCad sheet](80315_display_board.kicad_sch) · [Main wiring](244_digital_readout.kicad_sch) ·
[Simulation](spice/studies/80315/operation/README.md) · [Bench checks](bench/80315/README.md)

The [80314 logic board](80314_logic_board.md) remembers the frequency.
80315 turns that stored number into light. Seven wires select the strokes
of a numeral and six more select which package gets power. At any instant
during the active part of a slot, just one package should be illuminated.

![Simulated front view and scan of 12.3456 MHz](spice/studies/80315/operation/display.png)

## Reading the factory drawing

Ten-Tec's [Model 244 manual](literature/Ten-Tec%20Model%20244%20Digital%20Readout.pdf)
describes the rear terminal view on printed p. 3 (PDF 4). Use the front
photo on printed p. 6 (PDF 8) to locate a dark digit. From the front,
the order is **DS15-6, 5, 4, 3, 2, 1**. The point follows DS15-5.
The green rightmost digit represents 100 Hz. The other five are red.

The factory diagram on printed p. 5 (PDF 7) is clipped along the bottom.
The tables below trace the saved root KiCad netlist. Factory Q1 is Q15-1,
R1 is R15-1 and DS1 is DS15-1. J15 numbers identify individual one-pin
terminals in KiCad. Use the signal names to find them on the unit.
Physical wire order and continuity remain unverified.

## Seven shared segment paths

A high output from IC14-3 drives the base of an MPS6514 through 15 kΩ.
The grounded-emitter transistor pulls the selected cathode down through
270 Ω. The same cathode pin on all six packages shares that path.
For example, if the top stroke is missing everywhere, follow pin 3 of
IC14-3 through J15-1 and R15-15 to Q15-2, then from its collector through
R15-12 to pin 1 of every display.

| Stroke | Location | IC14-3 pin | Terminal | Base 15 kΩ | Sink | Series 270 Ω | LED pin |
| --- | --- | ---: | --- | --- | --- | --- | ---: |
| a | Top | 3 | J15-1 | R15-15 | Q15-2 | R15-12 | 1 |
| b | Upper right | 4 | J15-2 | R15-14 | Q15-1 | R15-13 | 13 |
| c | Lower right | 5 | J15-3 | R15-18 | Q15-5 | R15-9 | 10 |
| d | Bottom | 6 | J15-4 | R15-19 | Q15-6 | R15-8 | 8 |
| e | Lower left | 7 | J15-5 | R15-20 | Q15-7 | R15-7 | 7 |
| f | Upper left | 8 | J15-6 | R15-16 | Q15-3 | R15-11 | 2 |
| g | Middle | 9 | J15-7 | R15-17 | Q15-4 | R15-10 | 11 |

## Six digit paths and the decimal point

Ten-Tec calls the enable stages Darlington pairs. Each uses an MPS6514
NPN to pull down the base of a 2N3638 PNP. The PNP emitter sits on the
switched supply. Its collector sources current into common anode pin 14.
A high strobe turns both transistors on. Their complementary arrangement
explains why the PNP base goes down as the display anode goes up.

| Strobe | IC14-3 pin | Terminal | Base 220 kΩ | NPN | PNP | Package |
| --- | ---: | --- | --- | --- | --- | --- |
| D1 | 18 | J15-8 | R15-4 | Q15-8 | Q15-14 | DS15-1 |
| D2 | 19 | J15-9 | R15-1 | Q15-9 | Q15-15 | DS15-2 |
| D3 | 20 | J15-10 | R15-5 | Q15-10 | Q15-16 | DS15-3 |
| D4 | 21 | J15-11 | R15-2 | Q15-11 | Q15-17 | DS15-4 |
| D5 | 22 | J15-12 | R15-6 | Q15-12 | Q15-18 | DS15-5 |
| D6 | 23 via S1D | J15-13 | R15-3 | Q15-13 | Q15-19 | DS15-6 |

- **J15-14, +13** connects S1.E1 through E4, C1 positive and the six
  PNP emitters to the switched rail shared with 80314.
- **J15-15, GND** returns Q15-1 through Q15-13 emitters and R15-21
  to P1 pin 1 and C1 negative.
- **Point** current flows from Q15-18 through DS15-5 pin 14, its point LED,
  pin 9 and R15-21 (330 Ω) to ground. There is no separate point strobe.
  Pin 9 is unused on the other displays. All packages leave the second
  common anode pin 3 externally open. Pin 6 is NC.
- **D4** also feeds S1.CC. **D6** reaches J16-3 and S16-1.BC on the
  programming side and S1.DC on the chassis. Only S1.D3 and S1.D4 feed
  J15-13. The saved circuit therefore blanks DS15-6 on both lower bands
  while the Mostek continues to generate D6. Program D on IC14-3 pin 11
  and segment d on pin 6 are separate signals.

## Following one reading

With the test word 123456, D6 lights b and c for the first numeral.
D5 then lights a, b, d, e and g plus the decimal point. D4 through D1
finish the reading. In the simulation each slot lasts 400 µs, including
5 µs of blanking. Each digit receives 395 µs of drive per 2.4 ms frame
(16.46%). About 83 frames pass between 200 ms counter updates.

The simulated DS15-5 top stroke carries 40.53 mA midway through its slot
and averages 6.67 mA over the frame. A shared resistor can carry current
in several slots. Its frame average cannot be assigned to one LED.
See the [study](spice/studies/80315/operation/README.md) for switching
transients, load variation and the limits of the device models.

## Parts and evidence

- [HP 5082 series](datasheets/HP_5082-7650_series.pdf), pp. 51–52,
  package B. DS15-1 uses [5082-7671](spice/models/HP5082_7671.sub).
  DS15-2 through DS15-6 use [5082-7651](spice/models/HP5082_7651.sub).
- [Motorola MPS6514](datasheets/Motorola_MPS6514_DeviceData_undated.pdf)
  and [NPN model](spice/models/MPS6514.lib).
- [2N3638](datasheets/NJS_2N3638.pdf) and
  [PN3638 simulation proxy](spice/models/PN3638.lib).
- [Mostek counter](datasheets/Mostek_MK50398_50399_1980.pdf) and
  [behavioral model](spice/models/MK50398N.sub).
  The [integration study](spice/studies/244/README.md) covers device
  checks and the discrepancy between factory presets and visible digits.
