"""Ten-Tec 80316 switch matrix, driven by the exported MK50398N model."""
import csv
import numpy as np
import run_244 as system

out = system.core.root / "studies" / "80316" / "operation"
out.mkdir(parents=True, exist_ok=True)
words = {1: "893000", 2: "910000", 3: "090000", 4: "000000"}
diodes = [f"D16-{n}" for n in range(1, 7)] + ["D1", "D2"]
strobes = [f"d{n}" for n in range(6, 0, -1)]
bits = ["pa", "pb", "pc", "pd"]
digits = [f"xic14-3.xdec{n}.val" for n in range(6, 0, -1)]
display = [f"xic14-3.disp{n}" for n in range(6, 0, -1)]
# Slot index from left, BCD weight, conducting positions.
paths = [(0,8,[1]), (0,8,[2]), (0,1,[2]), (1,1,[2]),
         (1,1,[1,3]), (1,8,[1,3]), (2,2,[1]), (2,1,[1])]


def save(name, header, rows):
    with (out / (name+".csv")).open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header.split())
        writer.writerows(rows)


def simulate(pos, opened=None):
    deck = system.fixture(pos).splitlines()
    deck[deck.index("Vload load 0 11")] = "Vload load 0 pulse(0 11 100u 5n 5n 5.42m 10m)"
    deck[deck.index("Vstore store 0 0")] = "Vstore store 0 pulse(11 0 6m 5n 5n 53u 10m)"
    sensors = []
    for i, line in enumerate(deck.copy()):
        fields = line.split()
        if not fields or fields[0] not in diodes:
            continue
        index = diodes.index(fields[0])
        node = f"sense{index}"
        if fields[0] == opened:
            deck.append(f"Ropen {fields[1]} {node} 1T")
        else:
            deck.append(f"Vi{index} {fields[1]} {node} 0")
            sensors.append(f"vi{index}#branch")
        fields[1] = node
        deck[i] = " ".join(fields)
    signals = ["time", "load", "store"] + strobes + bits + digits + display + sensors
    raw = system.core.run("\n".join(deck), "tran 1u 6.1m", " ".join(signals))
    t = raw["time"]*1e6
    assert t[-1] >= 6099.99
    def word(keys, us):
        return "".join(str(round(np.interp(us, t, raw[key]))) for key in keys)
    result = word(digits, 5900)
    assert word(display, 5900) == "000000"
    assert word(display, 6090) == result
    print(pos, opened or "normal", result, flush=True)
    return result, raw


def analyze(pos, raw, samples, margins):
    t = raw["time"]*1e6-2400
    matrix = np.array([raw[key] for key in bits])
    amps = np.array([raw[f"vi{i}#branch"]*1e6 for i in range(8)])
    for j, char in enumerate(words[pos]):
        edge = 400*j
        mid = np.searchsorted(t, edge+200)
        assert [s for s in strobes if raw[s][mid] > 5.5] == [strobes[j]]
        assert raw["load"][mid] > 10 and raw["store"][mid] > 10
        actual = sum(1 << b for b, v in enumerate(matrix[:,mid]) if v > 5.5)
        held = round(np.interp(edge+401, t, raw[digits[j]]))
        assert actual == held == int(char)
        live = [i for i, (slot, _, modes) in enumerate(paths) if slot == j and pos in modes]
        assert np.flatnonzero(amps[:,mid] > 10).tolist() == live
        samples.append([pos, 6-j, actual, held, *matrix[:,mid].round(5), *amps[:,mid].round(4)])
        # Use the last solver point before the digit strobe falls.
        k = np.flatnonzero((t >= edge) & (t < edge+401) & (raw[strobes[j]] > 5.5))
        for b, key in enumerate(bits):
            high = (actual >> b) & 1
            volts = matrix[b,k]
            margin = volts-7.5 if high else 2.2-volts
            bad = np.flatnonzero(margin < 0)
            first = bad[-1]+1 if bad.size else 0
            assert first < len(k) and margin[-1] > 0
            settled = t[k[first]]-t[k[0]]
            margins.append([pos, 6-j, key, high, round(volts[0], 5), round(volts[-1], 5),
                            round(margin[-1], 5), round(settled, 5)])
    grid = np.arange(2401)
    wave = [np.interp(grid, t, y) for y in [*[raw[s] for s in strobes], *matrix, *amps]]
    save(f"frame{pos}", "us "+" ".join(strobes+bits+[d+"_uA" for d in diodes]),
         np.vstack([grid, *wave]).T.round(5))
    if pos == 1:
        select = (t >= 785) & (t <= 860)
        save("handoff", "us D5 D4 A B C D", np.vstack(
            [t-800, raw["d5"], raw["d4"], *matrix])[:,select].T.round(7))
        grid = np.arange(6101)
        wave = [np.interp(grid, t+2400, raw[s]) for s in ["load","store"]+digits+display]
        save("sequence", "us LOAD STORE count6 count5 count4 count3 count2 count1 "
             "disp6 disp5 disp4 disp3 disp2 disp1", np.vstack([grid,*wave]).T.round(4))


def study():
    system.power_off()
    samples, margins, faults = [], [], []
    for pos, target in words.items():
        actual, raw = simulate(pos)
        assert actual == target
        analyze(pos, raw, samples, margins)
    save("slots", "position digit decoded held A_V B_V C_V D_V "+
         " ".join(d+"_uA" for d in diodes), samples)
    save("margins", "position digit line expected first_V last_V margin_V settle_us", margins)
    for diode, (slot, weight, positions) in zip(diodes, paths):
        for pos in positions:
            result, _ = simulate(pos, diode)
            expected = int(words[pos])-weight*10**(5-slot)
            assert result == f"{expected:06d}"
            faults.append([diode, pos, words[pos], result, 6-slot, weight])
    save("opens", "open position normal simulated digit lost_weight", faults)


def plot():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    def read(name):
        return np.loadtxt(out / (name+".csv"), delimiter=",", skiprows=1).T

    fig = plt.figure(figsize=(11, 9), layout="constrained")
    grid = fig.add_gridspec(3, 2, height_ratios=[1.35, 1, 1.1])
    fig.suptitle("Ten-Tec 244    /    80316 programming sequence    •    1.8–2.0 MHz",
                 weight="bold")
    frame = read("frame1")
    for row, (labels, traces, title, color) in enumerate([
            (strobes, frame[1:7], "Digit strobes at IC14-3", "#126960"),
            (list("ABCD"), frame[7:11], "BCD inputs at IC14-3", "#205398")]):
        ax = fig.add_subplot(grid[row, :])
        for i, y in enumerate(traces):
            ax.plot(frame[0]/1000, -i+y/15, lw=1.6, color=color)
        ax.set(yticks=-np.arange(len(labels))+.35,
               yticklabels=[s.upper() for s in labels], xlim=(0, 2.4),
               xticks=np.arange(7)*.4, xlabel="Time in second frame (ms)")
        ax.grid(axis="x", alpha=.4)
        ax.set_title(title+"    /    0–11 V per row", loc="left", size=11)
        if row:
            ax.set_ylim(-3.2, 1.6)
            for j, value in enumerate(frame[7:11,200::400].T):
                ax.text(.2+.4*j, 1.03, str(int((value > 5.5) @ [1,2,4,8])),
                        ha="center", weight="bold")
    ax = fig.add_subplot(grid[2,0])
    for i, label in [(0,"D16-1"), (4,"D16-5 and D16-6"), (6,"D1 and D2")]:
        ax.plot(frame[0]/1000, frame[11+i], label=label, lw=2)
    ax.set(xlim=(0,1.6), ylim=(-5,130), xlabel="Frame time (ms)", ylabel="Per diode (µA)")
    ax.set_title("Current through one diode of each active path", loc="left", size=10)
    ax.legend(fontsize=8, loc="lower left")
    ax = fig.add_subplot(grid[2,1])
    edge = read("handoff")
    ax.axvspan(0,5,color="#ebeff4")
    ax.axhspan(2.2,7.5,color="#f9e8cf",alpha=.6)
    for i, color in enumerate(["#007666","#3156aa","#8a8398","#ba4423"]):
        ax.plot(edge[0],edge[3+i],color=color,label="ABCD"[i],lw=2,
                linestyle="--" if i == 1 else "-")
    ax.set(xlim=(-10,55), ylim=(-.5,12), xlabel="Time from end of D5 slot (µs)",
           ylabel="Program input (V)", yticks=[0,2.2,5.5,7.5,11])
    ax.set_title("D5 → D4  /  shaded band is undefined", loc="left", size=10)
    ax.legend(ncol=4,fontsize=8,loc="center right")
    fig.savefig(out / "programming.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    study()
    plot()
