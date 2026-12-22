# Ten-Tec Model 244 • Combined power supply study

[System studies](../README.md) · [80314 logic](../../../../80314_logic_board.md) ·
[80315 display](../../../../80315_display_board.md) ·
[Bench checks](../../../../bench/80314/README.md#check-the-loaded-power-supply) ·
[Python runner](../../../tools/run_244_power.py)

**At low input voltage, check the Mostek supply even if the TTL supply
looks normal.** With 11 V at the source, the nominal all-segments case
gave 9.77 V at IC14-3 and 5.14 V at IC14-2. The [Mostek data book](../../../../datasheets/Mostek_MK50398_50399_1980.pdf)
lists 10 V as the minimum VSS on V-26 (PDF 4). Results below 10 V show
the load demand the model imposes. The counter may behave differently
there. No hardware measurements were made.

![Display load, Zener regulation, scan ripple and startup](power.png)

## Where the current goes

P1 feeds S1E and the switched +13 net. Chassis C1 (1000 µF) and
C14-13 (100 µF) share that net. J15-14 feeds six PNP emitters directly.
+13 (C14-13 pin 1) feeds the logic board. R14-1 supplies both D14-1 and IC14-3.
IC14-4 supplies the TTL rail through R14-5. Refer to the
[main diagram](../../../../244_digital_readout.kicad_sch) and
[Ten-Tec manual](../../../../literature/Ten-Tec%20Model%20244%20Digital%20Readout.pdf),
printed pp. 2–5 (PDF 3–5 and 7).

At 13.8 V, assume 0.25 Ω total lead resistance, a 0.05 Ω closed S1E
contact and 20/25 mA Mostek/TTL package loads. Each row links to one
simulated frame. The source also supplies the logic, front end and
driver stages, so the anode column is only part of the input current.

| COUNT test word | Mean source | Peak source | Display emitter feed | Input power | Switched ripple | Mostek ripple |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [11.1111](frame_111111.csv) | 223 mA | 242 mA | 98 mA | 3.08 W | 7.60 mVpp | 2.18 mVpp |
| [00.0000](frame_000000.csv) | 379 mA | 398 mA | 255 mA | 5.23 W | 8.40 mVpp | 6.24 mVpp |
| [12.3456](frame_123456.csv) | 321 mA | 360 mA | 197 mA | 4.43 W | 30.59 mVpp | 6.88 mVpp |
| [88.8888](frame_888888.csv) | 417 mA | 437 mA | 294 mA | 5.76 W | 8.59 mVpp | 7.31 mVpp |

The eights light all seven bars in every slot and the one wired point.
They are a forced diagnostic pattern. The mixed word has greater
switched ripple because the load changes sharply between the two bars
of 1 and the five bars plus point of 2. The highest steady case tested,
14 V with 40/40 mA package loads and all eights, took 442 mA average
and 462 mA peak. This comparison with the manual's 0.5 A supply
specification cannot establish available margin on a real unit.

## Low voltage and dropout

[Thirty coupled runs](rails.csv) cover five source voltages, four words
and selected load and lead variations. Nominal package loads with
88.8888 give the following frame averages.

| Source | Switched | IC14-3 VSS | D14-1 current | IC14-2 VCC |
| ---: | ---: | ---: | ---: | ---: |
| 11 V | 10.91 V | 9.77 V | ≈0 | 5.14 V |
| 12 V | 11.90 V | 10.74 V | 0.03 mA | 5.14 V |
| 13 V | 12.89 V | 10.98 V | 15.82 mA | 5.14 V |
| 13.8 V | 13.67 V | 11.02 V | 31.89 mA | 5.14 V |
| 14 V | 13.87 V | 11.02 V | 35.95 mA | 5.14 V |

At 12 V with 40/40 mA loads, IC14-3 falls to 9.81 V. At 11 V under
that load it falls to 8.84 V. A nearly zero Zener current means there
is little reserve for additional load. Brief negative samples near
zero include junction displacement current.

The separate [DC sweep](dropout.csv) steps the **board** supply from
6 to 14 V by 25 mV. Below 11 V is a model stress test only. It uses
seven continuous base loads through 15 kΩ plus 300 Ω per segment,
with 0.7 V base drop. The first grid points meeting each threshold are
shown below. The 1 mA marker helps compare cases and is not a specified
Zener regulation limit.

| Mostek / TTL | VSS reaches 10 V | D14-1 reaches 1 mA | TTL reaches 4.75 V |
| --- | ---: | ---: | ---: |
| 10 / 15 mA | 10.675 V | 11.625 V | 8.800 V |
| 20 / 25 mA | 11.150 V | 12.100 V | 8.800 V |
| 40 / 40 mA | 12.100 V | 13.025 V | 8.800 V |

The [MC1723 envelope](../../../models/MC1723CL_envelope.sub) assumes
3 V headroom and a reference that falls below 9.5 V input. Its ideal
rejection of rail ripple in regulation makes modeled TTL ripple
effectively zero. Actual ripple rejection, dropout and transient response
require measurement. The 4.75 V threshold is a screening point.

## Reservoir and dissipation

At 13.8 V with 12.3456, increasing lead resistance from 0.05 to 0.75 Ω
raises switched ripple from 15.66 to 36.61 mVpp. At 0.25 Ω, the
[reservoir test](reservoir.csv) gives 30.59 mVpp with C1 at 1000 µF,
48.79 mVpp at 100 µF and 50.82 mVpp with C1 omitted. C14-13 stays
in circuit. Halving the nominal timestep changed the first result by
less than 0.001 mV. Capacitor ESR, aging and wiring inductance are
unmodeled.

[Frame-average losses](loss.csv) use instantaneous resistor voltage
squared divided by resistance, or the voltage-current product for
the Zener and pass stage. The highest values in the 30 cases occur
under different loads.

| Part | Highest modeled average | Condition |
| --- | ---: | --- |
| R14-1, 47 Ω | 0.179 W | 14 V, 11.1111, nominal packages |
| D14-1 | 0.505 W | 14 V, 88.8888, 10/15 mA |
| IC14-4 pass stage | 0.342 W | 14 V, 88.8888, 40/40 mA |
| R14-5, 4.7 Ω | 0.0075 W | 40 mA TTL |
| R15-9 and R15-13, each | 0.458 W | 14 V, 11.1111, nominal packages |
| R15-21, point | 0.066 W | 14 V, 11.1111, nominal packages |

**Check R15-9 and R15-13 on the unit.** The b and c bars are on for
every 1. A shared resistor can conduct almost continuously, although
each individual LED conducts for only about one sixth of a frame.
With all eights at 13.8 V, each of the seven resistors dissipates
about 0.425 W. Verify actual resistance, installed wattage and thermal
conditions. These estimates do not establish overheating or a need to
change parts.

## Power-on initialization

The [startup trace](startup.csv) uses the 3.5–7.5 setting, no RF and a
1 ms ramp to 13.8 V. A chosen 0.5 A current limit holds until about
46 ms while the two reservoirs charge. The manual specifies supply
capacity. Actual source limiting behavior is unknown.

| Modeled event | Elapsed |
| --- | ---: |
| IC14-3 reaches 10 V | 33.22 ms |
| Switched feed reaches 13 V | 42.52 ms |
| TTL reaches 4.75 V | 54.68 ms |
| TTL reaches 5.10 V | 91.16 ms |
| First imposed STORE | 110 ms |
| Preset 910000 present in live counter | By 112 ms |
| Second imposed STORE transfers 910000 to display latch | 310 ms |

R14-2 and R14-3 in parallel with respect to the reference source give
about 3.38 kΩ. With C14-3 this gives a 15.9 ms time constant after
the reference settles. The model begins with zeros. In the
[register log](initialization.csv) the first STORE transfers zeros,
then LOAD programs the counter digit by digit while the latch holds.
The next STORE transfers the preset. See the [S1D discussion](../../../../80316_mode_switch.md)
for the difference between the internal word and the visible face.

Timing is imposed to isolate supply effects. STORE goes low for
53.35 µs every 200 ms. LOAD begins 54 µs after STORE starts and lasts
5.427 ms. Neither the first pulse time nor the initial register contents
are factory guarantees. The startup fixture smooths the behavioral
counter's abrupt 2 V enable over 1.8–2.2 V to avoid numerical switching
of its own supply load. No library file is modified. Actual oscillator
startup, contact bounce and first valid reading remain bench checks.

## Reproduction and model boundaries

Run the [script](../../../tools/run_244_power.py) from the project root
with Python 3, NumPy 2, Matplotlib and KiCad 10 including ngspice.
Use KICAD_BIN for a nonstandard installation. Keep assertions enabled.

```powershell
python -B spice/tools/run_244_power.py
```

- The [display fixture](../../80315/operation/README.md) supplies the
  live exported switch and transistor network. The ideal Mostek
  supply is replaced by the 47 Ω feed, Zener and bypass. The test
  checks OFF separately and verifies each programmed word. Statistics
  use the third 2.4 ms frame of a 7.2 ms run. The anodes_mA column
  measures PNP emitter feed including base current.
- The behavioral drivers generate current internally. The study draws
  equivalent positive base currents from the Mostek rail and charges
  the switched feed for the current through R14-5. Package currents
  taper toward zero at low voltage. The 20 mA Mostek estimate excludes
  segments. TTL loads are estimates. A further assumed 5 mA covers
  regulator overhead and CMOS loads. R14-6 sees an assumed low QD
  through 15 Ω. The [idle RF bias](rf_bias.csv) is interpolated from
  a DC sweep of the exported input network.
- This is a coupled load estimate. It omits RF switching, detailed
  oscillator and one-shot current, wiring parasitics and a thermal
  model. The current sources and behavioral logic do not provide
  a complete energy balance. Do not add the separate display study's
  current to these totals.
