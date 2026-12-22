"""Check the 80314 functional models with KiCad's ngspice DLL.

Run from the project root with Python 3. Set KICAD_BIN for another install.
The root smoke test uses the schematic sources and transient settings.
"""
import ctypes as c
import os
from pathlib import Path
import re
import subprocess
import tempfile
import uuid

root = Path(__file__).resolve().parent
k = Path(os.environ.get("KICAD_BIN", "C:/Program Files/KiCad/10.0/bin"))
if os.name == "nt":
    dll_dir = os.add_dll_directory(str(k))
ng = c.CDLL(str(k / "ngspice.dll") if os.name == "nt" else "libngspice.so")
log = []


@c.CFUNCTYPE(c.c_int, c.c_char_p, c.c_int, c.c_void_p)
def capture(line, ident, data):
    log.append(line.decode("latin1"))
    return 0


def models(*names):
    return "\n".join((root / "models" / (n + ".sub")).read_text() for n in names)


def run(title, deck, analysis, tests):
    """Each test is a measurement, target and absolute tolerance."""
    print(title, flush=True)
    log.clear()
    lines = (title + "\n.options method=gear\n" + deck + "\n.end").splitlines()
    ng.ngSpice_Circ((c.c_char_p * (len(lines) + 1))(*[l.encode() for l in lines], None))
    ng.ngSpice_Command(analysis.encode())
    mode = analysis.split()[0]
    for name, (measure, target, tolerance) in tests.items():
        ng.ngSpice_Command(f"meas {mode} {name} {measure}".encode())
        match = re.search(rf"\b{name}\s*=\s*([+0-9.eE-]+)", "\n".join(log))
        if not match or not abs(float(match[1]) - target) <= tolerance:
            raise RuntimeError(f"{name}: expected {target} +/- {tolerance}\n" +
                               "\n".join(log[-20:]))
        print(f"  {name} = {match[1]}")
    if any(re.search("error|aborted|timestep too small|singular matrix", s, re.I)
           for s in log if "stderr" in s):
        raise RuntimeError("\n".join(s for s in log if "stderr" in s))
    ng.ngSpice_Command(b"destroy all")
    ng.ngSpice_Command(b"remcirc")


def check_export():
    path = Path(tempfile.gettempdir()) / f"80314-{uuid.uuid4()}.cir"
    try:
        cli = k / "kicad-cli.exe" if os.name == "nt" else "kicad-cli"
        subprocess.run([cli, "sch", "export", "netlist", "--format", "spice",
                        "-o", path, root.parent / "244_digital_readout.kicad_sch"],
                       capture_output=True, check=True)
        deck = path.read_text(encoding="utf8")
    finally:
        path.unlink(missing_ok=True)
    if "__" in deck or deck.count(".include") != 16:
        raise ValueError("Unexpected model export")
    mk = next(l.split() for l in deck.splitlines() if l.startswith("XIC14-3 "))
    if set(n.lower() for n in mk[3:10]) & set(n.lower() for n in mk[11:15]):
        raise ValueError("Program and segment nets alias in SPICE")
    analysis = next(line[1:] for line in deck.splitlines() if line.startswith(".tran "))
    run("Model 244 schematic stimulus", deck.split("\n", 1)[1].rsplit(".end", 1)[0], analysis, {
        "qd_period": ("trig v(net-_ic14-2-qd_) val=5 rise=1 targ v(net-_ic14-2-qd_) val=5 rise=2", 2e-6, 2e-8),
        "zener": ("find v(net-_d14-1-k_) at=2u", 11, 0.5),
        "reg": ("find v(net-_ic14-2-r02_) at=2u", 5.1, 0.25),
    })


def check_parts():
    run("Crystal series resonance", models("XTAL5242880") + """
Vac drive 0 ac 1
Xxtal drive 0 XTAL5242880
""", "ac lin 201 5242780 5242980", {
        "peak_hz": ("min_at i(vac)", 5242880, 2),
    })
    run("7490A divide by ten and reset", models("SN7490A") + """
V5 vcc 0 5
Vin in 0 pulse(0 4 10n 1n 1n 48n 100n)
Vrst reset 0 pulse(0 3 1.85u 1n 1n 100n 10u)
Xctr reset vcc 0 0 in qa qa qb qc qd vcc 0 SN7490A
V13 p 0 13
Rpull p qd 680
""", "tran 1n 2u", {
        "eighth_edge": ("when v(qd)=6 rise=1", 759e-9, 4e-9),
        "ten_cycles": ("trig v(qd) val=6 rise=1 targ v(qd) val=6 rise=2", 1e-6, 5e-9),
        "async_reset": ("find v(qd) at=1.9u", 0, 0.4),
    })
    divider = """
Vs p 0 13
Xdiv q24 0 0 out p in osc 0 0 q18 q19 q20 q21 q22 q23 p MC14521B
R16 in out 1.8Meg
"""
    run("MC14521B nominal time base", models("MC14521B") + divider,
        "tran 10u 310m", {
            "window": ("trig v(q20) val=6 rise=1 targ v(q20) val=6 fall=1", 0.1, 2e-5),
            "period": ("trig v(q20) val=6 rise=1 targ v(q20) val=6 rise=2", 0.2, 2e-5),
        })
    run("External clock and reset", models("MC14521B") +
        divider.replace("q24 0", "q24 rst").replace("p MC14521B", "p MC14521B EDGE=1") + """
Vclk in 0 pulse(0 13 100n 2n 2n 90n 200n)
Vr rst 0 pulse(0 13 950n 2n 2n 100n 2u)
""", "tran 1n 1.1u", {
        "falling_edges": ("find v(xdiv.ticks) at=900n", 4, 0.01),
        "cleared": ("find v(xdiv.ticks) at=1u", 0, 0.01),
    })
    # Start 100 us before the first Q20 rising edge to resolve the short pulses.
    run("MC14521B into both MC14528B halves", models("MC14521B", "MC14528B") +
        divider + """
.ic v(xdiv.phase)=0.0999
R17 p rc1 10k
C18 rc1 0 10n
R18 p rc2 47k
C19 rc2 0 220n
Xtim 0 rc1 p q20 p q1 store 0 nq2 load q1 0 p rc2 0 p MC14528B
""", "tran 100n 6m", {
        "store_low": ("trig v(store) val=6 fall=1 targ v(store) val=6 rise=1", 51.3e-6, 1e-6),
        "load_high": ("trig v(load) val=6 rise=1 targ v(load) val=6 fall=1", 5.304e-3, 20e-6),
        "order": ("trig v(store) val=6 rise=1 targ v(load) val=6 rise=1", 0, 3e-7),
    })


def check_mostek():
    chip = """
Vss p 0 11
Vclk clk 0 pulse(0 11 10u 1n 1n 2u 10u)
Vstore store 0 pulse(0 11 45u 1n 1n 20u 10m)
Vload load 0 pulse(0 11 80u 1n 1n 2.57m 10m)
Xmk p p a b c d e f g store p 0 0 p 0 scan 0 d1 d2 d3 d4 d5 d6 load clk 0 carry p MK50398N
"""
    run("MK50398N count, hold, preset 999999 and wrap", models("MK50398N") + chip,
        "tran 1u 3.1m", {
            "live": ("find v(xmk.disp1) at=44u", 4, 0.01),
            "stored": ("find v(xmk.disp1) at=61u", 4, 0.01),
            "count": ("find v(xmk.xdec1.val) at=61u", 6, 0.01),
            "scan_period": ("trig v(d6) val=5 rise=1 targ v(d6) val=5 rise=2", 2.4e-3, 1e-6),
            "blank": ("find v(d6) at=2u", 0, 0.01),
            **{f"preset{i}": (f"find v(xmk.disp{i}) at=2.7m", 9, 0.01) for i in range(1, 7)},
            "wrap_carry": ("find v(carry) at=2.811m", 11, 0.01),
        "wrap_low": ("find v(xmk.disp1) at=2.815m", 0, 0.01),
        "wrap_high": ("find v(xmk.disp6) at=2.815m", 0, 0.01),
        "segment_a": ("find v(a) at=2.7m", 11, 0.1),
            "segment_e": ("find v(e) at=2.7m", 0, 0.1),
        })
    run("MK50398N down, inhibit and asynchronous clear", models("MK50398N") +
        chip.replace("carry p MK", "carry 0 MK").replace("clk 0 carry", "clk block carry")
            .replace("p 0 scan", "p clr scan") + """
Vblock block 0 pulse(0 11 15u 1n 1n 10u 1m)
Vclr clr 0 pulse(0 11 35u 1n 1n 2u 1m)
""", "tran 50n 39u", {
        "borrow": ("find v(carry) at=11u", 11, 0.01),
        "inhibit": ("find v(xmk.disp1) at=23u", 9, 0.01),
        "down": ("find v(xmk.disp1) at=33u", 8, 0.01),
        "clear": ("find v(xmk.disp1) at=38u", 0, 0.01),
    })


def check_chain():
    # Exercise the actual interstage polarities, pull-up and QA-to-CKB link.
    run("5 MHz prescaler to Mostek, 12 complete decades",
        models("SN7490A", "MK50398N") + """
Vttl vcc 0 5
Vbat bat 0 13
Vss p 0 11
Vin in 0 pulse(0 4 10n 2n 2n 96n 200n)
Xctr 0 vcc 0 0 in qa qa qb qc qd vcc 0 SN7490A
R6 bat qd 680
Xmk p p a b c d e f g 0 0 0 0 0 0 scan 0 d1 d2 d3 d4 d5 d6 0 qd 0 carry p MK50398N
""", "tran 2n 24u", {
        "units": ("find v(xmk.disp1) at=23.99u", 2, 0.01),
        "tens": ("find v(xmk.disp2) at=23.99u", 1, 0.01),
    })


def check_presets():
    # Emulate program diodes with ideal strobe-controlled sources.
    for digits in ("893000", "910000", "090000"):
        lines = ["Vss p 0 11",
                 "Xmk p p a b c d e f g 0 pd pc pb pa 0 scan 0 d1 d2 d3 d4 d5 d6 p 0 0 carry p MK50398N"]
        for bit, letter in enumerate("abcd"):
            sources = [f"v(d{6-i})" for i, digit in enumerate(digits)
                       if int(digit) & (1 << bit)]
            lines.append(f"B{letter} p{letter} 0 V=" + ("+".join(sources) or "0"))
        run("Programmed BCD " + digits, models("MK50398N") + "\n".join(lines),
            "tran 2u 2.5m", {
                f"digit{6-i}": (f"find v(xmk.disp{6-i}) at=2.45m", int(digit), 0.01)
                for i, digit in enumerate(digits)
            })


if __name__ == "__main__":
    ng.ngSpice_Init(capture, None, None, None, None, None, None)
    ng.ngSpice_Command(b"set numdgt=12")
    check_export()
    check_parts()
    check_mostek()
    check_chain()
    check_presets()
    print("All 80314 checks passed.")

