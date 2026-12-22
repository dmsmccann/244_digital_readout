"""Model 244 integration study using the live KiCad hierarchy."""
import csv
import numpy as np
import run_80314_operation as core

core.setup()
includes, rows = core.export(whole=True)
rows["C1"][3:] = ["1000u"]
out = core.root / "studies" / "244"
out.mkdir(parents=True, exist_ok=True)


def save(name, header, results):
    with (out / (name + ".csv")).open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header.split())
        writer.writerows(results)


def devices():
    results = []
    for ic,vc in [(10,10),(50,1),(300,2)]:
        test = f"""
.temp 25
Ve e 0 12
Vc c 0 {12-vc}
Ibase b 0 1u
Qtest c b e PN3638
"""
        values = core.run("\n".join(includes)+test, "dc ibase 1u 12m 10u", "vc#branch i-sweep")
        gain = ic/1000/np.interp(ic/1000,values["vc#branch"],values["i-sweep"])
        minimum = {10:20, 50:30, 300:20}[ic]
        assert gain >= minimum
        results.append(["gain", ic, vc, round(gain, 3), "min", minimum])
    for ic,ib in [(50,2.5),(300,30)]:
        test = f"""
.temp 25
Ve e 0 12
Ic c 0 {ic}m
Ibase b 0 {ib}m
Qtest c b e PN3638
"""
        drop = 12-core.run("\n".join(includes)+test,"op","c")["c"][0]
        limit = 0.25 if ic == 50 else 1
        assert 0 < drop <= limit
        results.append(["VEC_sat", ic, ib, round(drop, 3), "max", limit])
    for name, currents, targets in [("7651", (5,20,60), (1.7,2,2.8)),
                                    ("7671", (10,20,60), (1.9,2.2,2.9))]:
        for current, target in zip(currents, targets):
            test = f"""
.temp 25
Iled 0 anode {current}m
Xled 0 f ca nc e d dp c g b anode HP5082_{name}
"""
            vf = core.run("\n".join(includes)+test, "op", "anode")["anode"][0]
            assert abs(vf-target) < .09
            results.append([name+"_Vf", current, "", round(vf,3), "typ", target])
    save("devices", "test current_mA VEC_V_or_IB_mA result criterion datasheet", results)


def power_off():
    contacts = " ".join(rows["XS1"]) + " POS=0"
    test = "\n".join(includes+[contacts, "Vbat Net-_P1-JUMPER_ 0 13.8", "Rload bat 0 100"])
    test += "\n" + "\n".join(f"Rbleed{i} {n} 0 1G" for i,n in enumerate(rows["XS1"][1:13]))
    assert abs(core.run(test, "op", "bat")["bat"][0]) < 1e-6


def fixture(pos):
    lines = includes + [".temp 25", "Vbat Net-_P1-JUMPER_ 0 13.8",
                        "Vrail z 0 11", "Vstore store 0 0", "Vload load 0 11",
                        "Vclock qd 0 0"]
    for ref, parts in rows.items():
        if "14-" in ref and ref not in ("XIC14-3", "R14-19", "C14-20", "C14-21",
                                         "C14-22", "C14-23", "C14-2"):
            continue
        line = " ".join(parts)
        if ref in ("XS1", "XS16-1"):
            line += f" POS={pos}"
        lines.append(line)
    return "\n".join(lines)



def scans():
    results = []
    digits = [f"xic14-3.disp{i}" for i in range(6, 0, -1)]
    resistors = [rows[f"R15-{n}"] for n in (12, 13, 9, 8, 7, 11, 10, 21)]
    nodes = sorted({node for r in resistors for node in r[1:3]} - {"0"})
    enables = [f"d{i}" for i in range(6, 0, -1)]
    display6 = rows["R15-3"][1]
    assert rows["XS1"][7] == "d6" and display6 not in ("pd", "d6")
    assert rows["XS1"][11:13] == [display6, display6]
    for pos in range(1, 5):
        data = core.run(fixture(pos), "tran 1u 4.8m",
                        "time bat vbat#branch " + " ".join(digits + enables + nodes))
        t = data["time"]
        actual = "".join(str(round(data[d][-1])) for d in digits)
        expected = ["", "893000", "910000", "090000", "000000"][pos]
        label = "saved"
        print(label, pos, actual, "expected", expected, flush=True)
        assert actual == expected
        frame = t >= 2.4e-3
        mean = -1000 * np.trapezoid(data["vbat#branch"][frame], t[frame]) / np.ptp(t[frame])
        data["0"] = np.zeros_like(t)
        for j, digit in enumerate(actual):
            k = np.searchsorted(t, (2600+400*j)*1e-6)
            assert [n for n in enables if data[n][k] > 5] == [enables[j]]
            ma = [1000*(data[a][k]-data[b][k])/float(r) for _, a, b, r in resistors]
            lit = "".join(c for c, current in zip("abcdefg", ma) if current > 10)
            if j == 0 and pos < 3:
                assert max(map(abs, ma)) < 0.1, ma
                lit = "blank"
            else:
                assert lit == {"0":"abcdef", "1":"bc", "3":"abcdg", "8":"abcdefg", "9":"abcdfg"}[digit], (digit, lit, ma)
            assert (ma[-1] > 10) == (j == 1)
            results.append([label, pos, actual, expected, 6-j, digit, lit,
                            *[round(x, 3) for x in ma], round(mean, 3)])
    save("scan", "wiring position preset target DS digit lit a_mA b_mA c_mA d_mA e_mA f_mA g_mA dp_mA frame_supply_mA", results)

def burst():
    core.includes, core.rows = includes, rows
    body = core.deck() + core.ttl_inputs + """
Vbat Net-_P1-JUMPER_ 0 13.8
Vrf input 0 sin(0 0.141421356 10Meg)
Iz z 0 20m
Ittl ttl 0 25m
.ic v(xic14-5.phase)=0.09998
"""
    data = core.run(body, "tran 2n 35u", "time bat ttl z qd store vbat#branch xic14-3.disp1 xic14-3.disp2")
    t = data["time"]
    pulses = core.edges(t, data["qd"], 6)
    count = sum(round(data[f"xic14-3.disp{i}"][-1])*10**(i-1) for i in (1,2))
    assert count == len(pulses) == 20 and data["store"][-1] < 1
    print("10 MHz burst, stored count", count)
    save("burst", "time_us supply_mA switched_V ttl_V zener_V captured_low_pair",
         [[round(t[i]*1e6, 4), round(-1000*data["vbat#branch"][i], 3),
           *[round(data[n][i], 5) for n in ("bat", "ttl", "z")],
           count if i == len(t)-1 else ""] for i in np.searchsorted(t, np.linspace(0, t[-1], 36))])


if __name__ == "__main__":
    devices()
    power_off()
    scans()
    burst()

