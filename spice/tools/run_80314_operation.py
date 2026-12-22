"""80314 service study. Run from the Model 244 project root using Python 3."""
import csv
import ctypes as c
import re
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import uuid

import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from validate_80314 import ng, capture, log, k, root

output = root / "studies" / "80314" / "operation"


class Vector(c.Structure):
    _fields_ = [("name", c.c_char_p), ("kind", c.c_int), ("flags", c.c_short),
                ("real", c.POINTER(c.c_double)), ("complex", c.POINTER(c.c_double)),
                ("length", c.c_int)]


def vector(name):
    ptr = ng.ngGet_Vec_Info(name.lower().encode())
    if not ptr:
        raise RuntimeError(f"Missing {name}: {log[-12:]}")
    v = ptr.contents
    if v.real:
        return np.ctypeslib.as_array(v.real, (v.length,)).copy()
    return np.ctypeslib.as_array(v.complex, (v.length * 2,)).copy().view(complex)


def run(body, analysis, signals):
    log.clear()
    lines = ("80314 study\n.options method=gear\n" + body + "\n.end").splitlines()
    ng.ngSpice_Circ((c.c_char_p * (len(lines)+1))(*[s.encode() for s in lines], None))
    ng.ngSpice_Command(analysis.encode())
    if any(any(tag in s.lower() for tag in ("error", "aborted", "too small", "failed"))
           for s in log if "stderr" in s):
        raise RuntimeError("\n".join(log[-25:]))
    data = {name: vector(name) for name in signals.split()}
    if not all(np.isfinite(v).all() for v in data.values()):
        raise ValueError("Non-finite simulation result")
    ng.ngSpice_Command(b"destroy all")
    ng.ngSpice_Command(b"remcirc")
    return data


def export(whole=False):
    path = Path(tempfile.gettempdir()) / f"study80314-{uuid.uuid4()}.cir"
    try:
        cli = k / "kicad-cli.exe" if os.name == "nt" else "kicad-cli"
        subprocess.run([cli, "sch", "export", "netlist", "--format", "spice", "-o",
                        path, root.parent / "244_digital_readout.kicad_sch"],
                       check=True, capture_output=True)
        text = path.read_text(encoding="utf8")
    finally:
        path.unlink(missing_ok=True)
    names = {}
    rows = {}
    includes = []
    for line in text.splitlines():
        if line.startswith(".include"):
            includes.append(line)
        elif line and not line.startswith("."):
            fields = line.split()
            rows[fields[0]] = fields
    def alias(ref, labels):
        for token, label in zip(rows[ref][1:], labels.split()):
            if label == "-":
                continue
            if token in names and names[token] != label:
                raise ValueError((ref, token, label, names[token]))
            names[token] = label
    alias("JQ14-1", "bat gate src")
    alias("C14-12", "gate input")
    alias("C14-14", "xt 0")
    alias("XIC14-1", "if1 if2 0 if4 if5 if6 0 if8")
    alias("XIC14-2", "reset ttl 0 0 cka qa qa qb qc qd ttl 0")
    alias("XIC14-3", "z z sa sb sc sd se sf sg store pd pc pb pa 0 scan 0 d1 d2 d3 d4 d5 d6 load qd 0 - up")
    alias("XIC14-4", "pass ttl fb refdiv ref 0 pass bat bat comp")
    alias("XIC14-5", "q24 0 0 osc4 bat osc6 osc7 0 0 q18 q19 tp q21 q22 q23")
    alias("XIC14-6", "0 rc1 logic tp logic q1 store 0 nq2 load q1 0 logic rc2 0 logic")
    if len(includes) != 16 or len(set(names.values())) != len(names):
        raise ValueError("Recheck pin mapping after schematic change")
    # Studies supply their own sources and TTL load, including reset-only tests.
    supply = rows.pop("V1")
    signal = rows.pop("V2")
    assert supply[1:3] == [rows["XS1"][13], "GND"]
    assert signal[1:3] == rows["C14-12"][2:3] + ["GND"]
    names[supply[1]] = "Net-_P1-JUMPER_"  # existing chassis fixture node
    assert rows["XIC14-2"][-1] == "SN7490A"
    rows["XIC14-2"][-1] = "SN7490A_CORE"
    assert rows["L14-1"][3] == "{Lcoil}" and rows["C14-15"][3] == "{Ctrim}"
    for fields in rows.values():
        for i in range(1, len(fields)-1):
            fields[i] = names.get(fields[i], fields[i])
    if not whole:
        rows = {r: f for r, f in rows.items() if re.match(r"^[A-Z]+14-", r)}
    return includes, rows


def deck(selected=None, coil=2, probe=0, trim=32.5):
    lines = includes.copy()
    for ref, fields in rows.items():
        if selected is not None and ref not in selected:
            continue
        if ref == "L14-1":
            a, b = fields[1:3]
            lines += [f"L14-1 {a} winding {coil}u", f"Rw winding {b} 0.5",
                      f"Cw {a} {b} 2p", f"Cttl cka 0 {5+probe}p"]
        elif ref == "C14-15":
            lines.append(f"C14-15 osc6 0 {trim}p")
        else:
            lines.append(" ".join(fields))
    return "\n".join(lines) + "\n"


def save(name, fields, data):
    with (output / (name + ".csv")).open("w", newline="", encoding="utf8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(fields.split())
        for row in data:
            writer.writerow([f"{x:.8g}" if isinstance(x, (float, np.floating)) else x for x in row])


def group(prefix, *nums):
    return {f"{prefix}14-{n}" for n in nums}


rf = (group("R", 7, 8, 9, 10, 11, 12, 13, 14) | group("C", *range(6, 13)) |
      {"L14-1", "JQ14-1", "XIC14-1"})


def setup():
    global includes, rows
    output.mkdir(parents=True, exist_ok=True)
    ng.ngSpice_Init(capture, None, None, None, None, None, None)
    ng.ngGet_Vec_Info.restype = c.POINTER(Vector)
    includes, rows = export()


# TI SDLS940A p.4 standard TTL input topology. Junction data estimated.
ttl_inputs = """
Xclock cka ttl ttlpin
"""


def bias():
    signals = "bat gate src if1 if2 if4 if5 if6 if8 z up ttl pass refdiv fb ref comp osc4 osc6 logic"
    data = []
    for supply in [11, 12, 13, 13.8, 14]:
        for iz, ittl in [(10, 15), (20, 25), (40, 40)]:
            body = deck() + ttl_inputs + f"""
Vbat bat 0 {supply}
Vrf input 0 0
Iz z 0 {iz}m
Ittl ttl 0 {ittl}m
"""
            dc = run(body, "op", signals)
            data.append([iz, ittl] + [dc[n][0] for n in signals.split()] +
                        [1000*(supply-dc["z"][0])/47-iz])
    save("bias", "mostek_mA ttl_mA " + signals + " diode_mA", data)


def response():
    sweep, detail = [], []
    for coil in [0.5, 2, 8, 20, 50]:
        for probe in [0, 10]:
            body = deck(rf, coil, probe) + ttl_inputs + """
Vbat bat 0 13.8
Vttl ttl 0 5.14
Vrf input 0 dc 0 ac 1
"""
            ac = run(body, "ac lin 211 1Meg 22Meg", "frequency src if4 if8 cka")
            for j, f in enumerate(ac["frequency"].real):
                sweep.append([coil, probe, f/1e6] + [abs(ac[n][j]) for n in ("src", "if4", "if8", "cka")])
            if coil not in (2, 8, 20):
                continue
            for f in (5, 10, 21):
                tran = run(body.replace("dc 0 ac 1", f"sin(0 {0.1*np.sqrt(2)} {f}Meg)"),
                           f"tran {1/(80*f*1e6)} {40/(f*1e6)}", "time src if4 if8 cka")
                # Compare the last ten periods, excluding the startup edge.
                tail = tran["time"] >= 30/(f*1e6)
                waves = [tran[n][tail] for n in ("src", "if4", "if8", "cka")]
                detail.append([coil, probe, f] + [np.ptp(v) for v in waves] +
                              [min(waves[-1]), max(waves[-1])])
    save("ac", "coil_uH probe_pF MHz src_gain pin4_gain pin8_gain cka_gain", sweep)
    save("rf", "coil_uH probe_pF MHz src_Vpp pin4_Vpp pin8_Vpp cka_Vpp cka_min_V cka_max_V", detail)


def resonance():
    data = []
    for trim in (5, 15, 25, 32.5, 40, 50, 60):
        # Passive load seen across the crystal with both grounding arms.
        body = deck({"XY14-1", "C14-14", "C14-15"}, trim=trim) + """
Itest osc6 xt AC 1
Bdiff diff 0 V=v(xt,osc6)
Cstray xt osc6 3p
Rdc1 xt 0 1G
Rdc2 osc6 0 1G
"""
        v = run(body, "ac lin 3001 5.24288Meg 5.24588Meg", "frequency diff")
        peak = int(np.argmax(abs(v["diff"])))
        assert 0 < peak < len(v["diff"])-1
        data.append([trim, v["frequency"][peak].real])
    mid = data[3][1]
    save("trim", "pF loaded_peak_Hz delta_from_mid_Hz change_ppm",
         [[t, f, f-mid, (f/mid-1)*1e6] for t, f in data])



def chain(f, coil=2, level=100):
    body = deck(rf | {"XIC14-2", "R14-6"}, coil) + ttl_inputs + f"""
Vbat bat 0 13.8
Vttl ttl 0 5.14
Vrf input 0 sin(0 {level*0.001*np.sqrt(2)} {f}Meg)
Vr reset 0 0
"""
    sig = run(body, f"tran {1/(40*f*1e6)} 60u", "time src if4 if8 cka qa qd")
    t = sig["time"]
    sel = t > 50e-6
    def rate(node, threshold):
        wave = sig[node][sel]
        rising = t[sel][1:][(wave[:-1] < threshold) & (wave[1:] >= threshold)]
        if len(rising) < 2:
            return 0
        return 1e-6/np.median(np.diff(rising))
    if f == 10:
        keep = t > 57.9e-6
        save("prescaler", "us cka_V qa_V qd_V",
             zip((t[keep]-58e-6)*1e6, *(sig[n][keep] for n in ("cka", "qa", "qd"))))
    return [f, *[np.ptp(sig[n][sel]) for n in ("src", "if4", "if8", "cka")],
            sig["cka"][sel].min(), sig["cka"][sel].max(),
            rate("cka", 1.4), rate("qa", 2), rate("qd", 6)]


def edges(t, x, threshold, rising=True):
    high = x > threshold
    if not rising:
        high = ~high
    i = np.flatnonzero(~high[:-1] & high[1:])
    return t[i] + (threshold-x[i])*(t[i+1]-t[i])/(x[i+1]-x[i])


def timing(supply, scale=1):
    selected = (group("R", 15, 16, 17, 18, 20, 21) | group("C", *range(14, 20)) |
                {"L14-2", "XIC14-5", "XIC14-6", "XY14-1"})
    body = deck(selected) + ttl_inputs.replace("Xclock cka ttl ttlpin", "Xreset reset ttl ttlpin req=6k") + f"""
Vbat bat 0 {supply}
Vttl ttl 0 5.14
.ic v(xic14-5.phase)=0.0999
"""
    for part in ["C14-18", "C14-19"]:
        body = re.sub(rf"(?m)^({part} \S+ 0 )([\d.]+)u$", lambda m:
                      m[1] + str(float(m[2])*scale) + "u", body)
    sig = run(body, "tran 100n 8m", "time tp reset store load rc1 rc2")
    t = sig["time"]
    def edge(node, rising):
        return edges(t, sig[node], supply/2, rising)[0]
    start = edge("tp", True)
    a, b = edge("store", False), edge("store", True)
    c1, d = edge("load", True), edge("load", False)
    if supply == 13.8 and scale == 1:
        sample = np.arange(0, 0.0062, 0.5e-6)
        save("pulse", "us tp_V reset_V store_V load_V rc1_V rc2_V",
             zip((sample-start)*1e6, *(np.interp(sample, t, sig[n])
                 for n in ("tp", "reset", "store", "load", "rc1", "rc2"))))
    return [supply, scale, sig["reset"][0], sig["reset"][-1], (b-a)*1e6,
            (c1-start)*1e6, (d-c1)*1e3]


def study():
    setup()
    bias()
    resonance()
    response()
    print("Analog front end and crystal sweeps complete", flush=True)
    results = [chain(f) for f in (5, 10, 21)]
    if any(abs(row[-1]*10/row[0]-1) > 0.01 for row in results):
        raise RuntimeError("Prescaler did not divide by ten")
    save("chain", "MHz src_Vpp pin4_Vpp pin8_Vpp cka_Vpp cka_min_V cka_max_V cka_MHz qa_MHz qd_MHz", results)
    print("Prescaler chain complete", flush=True)
    pulses = [timing(v, s) for v, s in [(11, 1), (12, 1), (13.8, 1), (14, 1), (13.8, .8), (13.8, 1.2)]]
    if any(not (0 < row[4] < row[5]+0.2 < row[6]*1000) for row in pulses):
        raise RuntimeError("Check STORE and LOAD pulse order")
    save("timing", "supply_V C_scale reset_low_V reset_high_V store_us load_start_us load_ms", pulses)
    plot_results()
    print("80314 measurements and plots saved in", output)


def plot_results():
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    from matplotlib.ticker import MaxNLocator

    def read(name):
        return np.genfromtxt(output / (name + ".csv"), delimiter=",", names=True)

    def panel(ax, title, x, y):
        ax.set_title(title, loc="left", weight="bold", fontsize=12, pad=10)
        ax.set_ylabel(y)
        ax.set_xlabel(x)
        ax.grid(axis="y", color="#dce4ea", linewidth=.7)
        ax.yaxis.set_major_locator(MaxNLocator(5))
        ax.margins(x=.01)

    def save_plot(fig, name):
        fig.savefig(output / (name + ".png"), dpi=150, bbox_inches="tight")
        plt.close(fig)

    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": "#93a5b2", "text.color": "#1a3347",
                         "axes.labelcolor": "#1a3347", "axes.titlecolor": "#1a3347",
                         "legend.frameon": False, "font.size": 10})
    blue, orange, green, purple = "#175691", "#be4e18", "#007768", "#714698"
    fig, axes = plt.subplots(2, 2, figsize=(12, 7), layout="constrained")
    fig.set_constrained_layout_pads(wspace=.05, hspace=.08)
    fig.suptitle("80314   |   Simulated scope traces at 13.8 V", fontsize=16, weight="bold")
    rfdata = read("prescaler")
    for ax, signal, name, color, duration in [
        (axes[0, 0], "cka_V", "IC14-2 pin 14   ·   10 MHz clock", blue, .5),
        (axes[1, 0], "qd_V", "IC14-2 pin 11   ·   1 MHz output", green, 2)]:
        panel(ax, name, "Time from 58 µs (µs)", "Voltage (V)")
        ax.plot(rfdata["us"], rfdata[signal], color=color, lw=1.6)
        ax.set_xlim(0, duration)
    data = read("pulse")
    for ax, signal, name, color, scale, limits in [
        (axes[0, 1], "store_V", "IC14-6 pin 7   ·   STORE active low", orange, 1, (-15, 100)),
        (axes[1, 1], "load_V", "IC14-6 pin 10   ·   LOAD active high", purple, 1000, (-.1, 6))]:
        panel(ax, name, "Time from TP14-1 rising edge (" + ("µs" if scale == 1 else "ms") + ")", "Voltage (V)")
        ax.plot(data["us"]/scale, data[signal], lw=1.8, color=color)
        ax.set_xlim(*limits)
        ax.set_ylim(-1, 15)
    save_plot(fig, "scope")

    fig, axes = plt.subplots(1, 2, figsize=(12, 3.8), layout="constrained")
    fig.set_constrained_layout_pads(wspace=.05)
    ac = read("ac")
    panel(axes[0], "L14-1 sweep   ·   Small-signal clock gain", "Input frequency (MHz)", "IC14-2 pin 14 / INPUT (V/V)")
    for l, color in [(0.5, purple), (2, blue), (8, green), (20, orange), (50, "#686868")]:
        sel = (ac["coil_uH"] == l) & (ac["probe_pF"] == 0)
        axes[0].plot(ac["MHz"][sel], ac["cka_gain"][sel], color=color, label=f"{l} µH")
    axes[0].legend(ncol=5, fontsize=8, loc='upper center', columnspacing=1.2)
    axes[0].set_ylim(0, 4.65)
    trim = read("trim")
    panel(axes[1], "C14-15 sweep   ·   Passive crystal network", "Trimmer (pF)", "Peak shift from midpoint (Hz)")
    axes[1].axhline(0, color="#93a5b2", lw=1)
    axes[1].plot(trim["pF"], trim["delta_from_mid_Hz"], "o-", color=blue)
    save_plot(fig, "sweeps")


if __name__ == "__main__":
    study()

