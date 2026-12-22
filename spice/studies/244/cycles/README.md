# Ten-Tec Model 244 • Three consecutive readings

[System study](../README.md) · [Logic](../../../../80314_logic_board.md) ·
[Display](../../../../80315_display_board.md) · [Switch](../../../../80316_mode_switch.md)

The readout accumulates pulses for 100 ms, copies the result to the
display and reloads the counter. It repeats every 200 ms. **Changing
frequency halfway through an open gate gives a reading halfway between
the two frequencies.** Changing it while the prescaler is held in reset
leaves the displayed number alone until the next transfer.

## COUNT

![COUNT from RF frequency to the lit panel](cycles4.png)

Follow the green bands down the plot. The input stays at 100 mV RMS.
At 150 ms the frequency changes during reset. The panel keeps showing
10.0000 until the second gate closes at 300 ms. At 450 ms the input
changes again, this time during a measurement.

| Gate interval | Input MHz | QD rising edges | Panel after STORE |
| --- | --- | ---: | ---: |
| 0–100 ms | 10 | 100000 | 10.0000 |
| 200–300 ms | 12.5 | 125000 | 12.5000 |
| 400–500 ms | 12.5 then 10 | 112500 | 11.2500 |

The third gate admits 62500 divided pulses in its first half and
50000 in its second. Each pulse represents 100 Hz. At 500 ms the
instantaneous input is already 10 MHz. The 11.2500 reading represents
the entire open interval. There is no extra averaging across readings.

## 3.5–7.5 position

![Band preset, rollover and held readings](cycles2.png)

| Gate interval | Input MHz | QD rising edges | Stored word | Panel after STORE |
| --- | --- | ---: | --- | ---: |
| 0–100 ms | 12.5 | 125000 | 035000 | 3.5000 |
| 200–300 ms | 14 | 140000 | 050000 | 5.0000 |
| 400–500 ms | 14 then 12.5 | 132500 | 042500 | 4.2500 |

The counter starts at 910000. At 12.5 MHz, it takes 90000 divided
pulses to wrap through zero, about 72 ms. Another 35000 arrive before
reset. The steep fall **inside** each green band is decimal rollover.
The return to 910000 **after** the band is the next preset.

In the [first reload](events2.csv), the latch stays at 035000 while
the live counter goes through 935000, 915000 and 910000 as D6, D5
and D4 finish. The shaft setting leaves S1D open, so DS15-6 is dark.
The initial latch is the previous no-signal preset. The panel snapshots
show stable frames after transfer, with the point on DS15-5.

## Zoom in on the handoff

![Analog RF division and one-shot timing](detail.png)

The top two rows show a separate 10 MHz analog excerpt. QA divides by
two. QD rises once per ten falling CKA edges. The bottom rows use the
first gate closure as their origin. They expand the narrow pulses that
look like vertical lines on the 600 ms plots.

| Event | First cycle, approximately | Effect |
| --- | ---: | --- |
| TP14-1 rises | 100.000 ms | IC14-2 pin 2 resets the prescaler. QD stops clocking IC14-3 pin 25. |
| STORE goes low | 100.000 ms | IC14-6 pin 7 drives IC14-3 pin 10. The latch follows the finished count. |
| STORE returns high | 100.053 ms | The panel retains the result. |
| LOAD goes high | 100.053 ms | IC14-6 pin 10 drives IC14-3 pin 24. Selected strobes load BCD decades. |
| LOAD returns low | 105.481 ms | All six decades have received the next preset. |
| Reset releases | 200.000 ms | A fresh measurement starts with the previous reading still visible. |

The three STORE pulses were about 53.35 µs wide and LOAD about 5.427 ms.
The [80314 short timing study](../../80314/operation/README.md) gave
53.27 µs and 5.424 ms. The small differences reflect different solver
steps. Both studies use the same one-shot models. Do not interpret
nanosecond differences between threshold crossings as device delays.

## Reproduce the study

Run the [script](../../../tools/run_244_cycles.py) from the project root
with Python 3, NumPy 2, Matplotlib and KiCad 10 including ngspice.
Use KICAD_BIN for a nonstandard installation. Keep assertions enabled.

```powershell
python -B spice/tools/run_244_cycles.py
```

The runner exports the live hierarchy through the [244 fixture](../../../tools/run_244.py).
It combines several simulations to cover both RF and display time scales.

1. **Gate and pulses.** Run the extracted 80314 divider, reset network
   and both one-shots continuously for 600 ms at 13.8 V, with a 5.14 V
   TTL load fixture. The divider uses its nominal 5.24288 MHz phase model.
   An isolated PWL source adds 40 ns solver breakpoints near expected
   gate and STORE edges so the 220 ns trigger circuits are resolved.
   It drives no board net. Measure reset at 1.4 V and TP, STORE and LOAD
   at 6.9 V. The first gate starts open at time zero.
2. **RF.** Run 60 µs ngspice transients through Q14-1, IC14-1 and
   IC14-2 for each input. Assume L14-1 = 2 µH and the existing TTL
   loading. Check CKA falling crossings at 1.4 V against QD rising
   crossings at 6 V over the last 20 µs. Verify the first rise in
   each decade corresponds to falling edge 8 and the spacing is ten.
3. **Counting.** Generate individual QD events over the measured gate
   intervals using the verified ratio, with the first CKA fall half a
   cycle after release. Carry RF phase through an in-gate frequency
   change. Reset clears the divider between gates. Each rising edge adds
   one modulo 1000000. Copy the result on STORE low, then hold it.
4. **Reload.** Obtain six BCD digits from a fresh
   [80316 simulation](../../80316/operation/README.md) for each position.
   Use D6 through D1 at 400 µs per slot with 5 µs blanking, continuous
   across gates. A strobe rising at least 2 µs after LOAD starts and
   before it ends commits its digit at its falling edge. A final selected
   digit can finish after LOAD falls. Check that every decade reloads.
5. **Read the panel.** Replay each held word through the
   [80315 fixture](../../80315/operation/README.md) with ideal program
   sources for that word and the actual switch position. Decode each
   numeral from cathode currents above 10 mA at second-frame slot centers.
   Check the point, blanking and decoded value independently.

This is a hybrid behavioral study. The RF stages, switch and display
are simulated in separate windows. Frequency steps assume immediate
settling and no dropped edges. The display replay verifies the electrical
pattern for each word. It does not measure optical brightness or recreate
the first partially updated scan. The initialized first reading excludes
power-up. No continuous RF-level simulation of the entire instrument or
physical measurement is claimed. The inferred S1A wiring and lower-band
blanking still need the [switch checks](../../../../bench/80316/README.md).

## Data

- [Readings](readings.csv) and [LED currents](panel.csv) cover six
  transfers and 36 digit slots. An underscore marks a dark package.
- [Timing](timing.csv) lists absolute crossings in µs.
  [COUNT events](events4.csv) and [band events](events2.csv) show
  counter and latch contents at each control or digit event.
- [COUNT timeline](timeline4.csv) and [band timeline](timeline2.csv)
  use 50 µs samples plus control edges. Gate, STORE_low and LOAD_high
  are 1 when active. The admitted-edge column resets outside the gate.
  QD_MHz is the gated rate. The plots invert STORE_low for pin polarity.
- [10 MHz](rf_10.csv), [12.5 MHz](rf_12.5.csv) and [14 MHz](rf_14.csv)
  contain the last 4 µs of each RF transient, interpolated at 1 ns.
  The first two columns give time in µs and input voltage. IF8, CKA,
  QA and QD are in volts.
