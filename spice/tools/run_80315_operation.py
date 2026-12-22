"""80315 display study. Run from project root with python -B."""
import csv
import numpy as np
import run_244 as system

out = system.core.root / "studies" / "80315" / "operation"
out.mkdir(parents=True, exist_ok=True)
segments = "abcdefg."
glyph = ["abcdef", "bc", "abdeg", "abcdg", "bcfg", "acdfg",
         "acdefg", "abc", "abcdefg", "abcdfg"]
order = range(6, 0, -1)
cases = [(1, "893000"), (2, "910000"), (3, "090000"), (4, "000000"),
         (4, "123456"), (4, "789012"), (4, "111111"), (4, "888888")]


def fixture(pos, word):
    deck = system.fixture(pos).splitlines()
    if word != cases[pos-1][1]:
        # Override only the Mostek program inputs for diagnostic patterns.
        for i, line in enumerate(deck):
            if line.startswith("XIC14-3 "):
                fields = line.split()
                assert fields[11:15] == ["pd", "pc", "pb", "pa"]
                fields[11:15] = ["test" + c for c in "dcba"]
                deck[i] = " ".join(fields)
        for bit, c in enumerate("abcd"):
            deck.append(f"Rterm{c} p{c} 0 100k")  # retain the input pull-down
            terms = [f"v(d{n})" for n, d in zip(order, word) if int(d) & (1 << bit)]
            deck.append(f"B{c} test{c} 0 V=" + ("+".join(terms) or "0"))
    # Zero-volt ammeters in individual cathodes, including the wired DP.
    names = []
    for i, line in enumerate(deck.copy()):
        if not line.startswith("XDS15-"):
            continue
        fields = line.split()
        n = fields[0][-1]
        for c, pin in zip("abcdefgp", (1, 10, 8, 6, 5, 2, 9, 7)):
            if c == "p" and n != "5":
                continue
            name = "led" + n + c
            deck.append(f"V{name} {name} {fields[pin]} 0")
            fields[pin] = name
            names.append("v" + name + "#branch")
        deck[i] = " ".join(fields)
    assert len(names) == 43
    return "\n".join(deck), names


def save(file, header, rows):
    with (out / (file + ".csv")).open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header.split())
        writer.writerows(rows)


def measure(pos, word, summary, leds, slots, step=0.5):
    deck, names = fixture(pos, word)
    strobes = [f"d{i}" for i in order]
    drives = ["s" + c for c in "abcdefg"]
    signals = ["time", "vbat#branch"] + strobes + drives + names
    raw = system.core.run(deck, f"tran {step}u 4.8m", " ".join(signals))
    assert raw["time"][-1] >= .00479999
    t = np.unique(np.r_[.0024, raw["time"][raw["time"] > .0024]])
    def read(key):
        return np.interp(t, raw["time"], raw[key])
    def avg(y):
        return np.trapezoid(y, t) / np.ptp(t)
    us = (t-.0024)*1e6
    feed = -1000*read("vbat#branch")
    currents = np.zeros((6, 8, len(t)))
    for key in names:
        currents[6-int(key[4]), "abcdefgp".index(key[5])] = 1000*read(key)
    total = currents.sum(axis=1)
    drive = np.array([read(key) for key in strobes + drives])
    for j, (n, digit) in enumerate(zip(order, word)):
        center = np.searchsorted(us, 400*j+200)
        width = avg((drive[j] > 5.5).astype(float))*2400
        assert abs(width-395) < 1
        assert np.flatnonzero(drive[:6, center] > 5.5).tolist() == [j]
        expected = "" if n == 6 and pos < 3 else glyph[int(digit)]
        if n == 5:
            expected += "."
        lit = "".join(c for c, x in zip(segments, currents[j, :, center]) if x > 10)
        assert lit == expected, (word, n, lit, expected)
        assert np.max(np.delete(total[:, center], j)) < .1
        slots.append([pos, word, n, lit or "blank", round(width, 3),
                      round(total[j, center], 3), round(feed[center], 3)])
        for c, y in zip(segments, currents[j]):
            if c == "." and n != 5:
                continue
            leds.append([pos, word, n, c, round(y[center], 4), round(y.max(), 4),
                         round(avg(y), 4)])
    overlap = (total > 1).sum(axis=0) > 1
    tail_peak = np.where(drive[:6] > 5.5, 0, total).max()
    row = [pos, word, round(avg(feed), 3), round(feed.max(), 3),
           round(avg(overlap.astype(float))*2400, 5), round(tail_peak, 3)]
    print(*row, flush=True)
    summary.append(row)
    if word == "123456":
        second = np.sort(total, axis=0)[-2]
        peak = us[second.argmax()]
        print("Overlap peak at", peak, "us", second.max(), "mA")
        mask = abs(us-peak) < 1
        save(f"overlap_{step}", "us DS6 DS5 DS4 DS3 DS2 DS1",
             np.vstack((us,total))[:,mask].T.round(8))
        if step != 0.5:
            return
        grid = np.arange(2401)
        traces = np.array([np.interp(grid, us, y) for y in [*drive, *total, currents[1,7], feed]])
        labels = strobes + drives + [f"DS{n}_mA" for n in order] + ["DP_mA", "feed_mA"]
        save("scan", "us " + " ".join(labels), np.c_[grid, traces.T].round(4))
        window = (us >= 795) & (us <= 820)
        save("transition", "us d5 d4 DS5_mA DS4_mA DP_mA",
             np.array([us-800, drive[1], drive[2], total[1], total[2], currents[1,7]])[:, window].T.round(7))


def plot():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle
    scan = np.loadtxt(out / "scan.csv", skiprows=1, delimiter=",").T
    edge = np.loadtxt(out / "transition.csv", skiprows=1, delimiter=",").T
    fig = plt.figure(figsize=(11, 10), layout="constrained")
    grid = fig.add_gridspec(4, 2, height_ratios=[1.2, 2, 2.3, 1.6])
    fig.suptitle("Ten-Tec 244   /   80315 display board     •     One simulated scan", weight="bold")
    face = fig.add_subplot(grid[0, :])
    face.set(xlim=(0, 12), ylim=(0, 2), facecolor="#172331", xticks=[], yticks=[])
    bars = [(0, 1.6, 1, 1.6), (1, 1.5, 1, .95), (1, .75, 1, .2),
            (0, .1, 1, .1), (0, .75, 0, .2), (0, 1.5, 0, .95), (0, .85, 1, .85)]
    with (out / "slots.csv").open(newline="") as f:
        lit = {int(r["DS"]): r["illuminated"] for r in csv.DictReader(f) if r["word"] == "123456"}
    for j, n in enumerate(order):
        x = j*2+.35
        color = "#70ed99" if n == 1 else "#ff655a"
        face.text(x+.5, 1.83, f"DS15-{n}", ha="center", color="white", size=9)
        for c, (a,b,d,e) in zip(segments, bars):
            on = c in lit[n]
            face.plot([x+a,x+d], [b,e], lw=5, solid_capstyle="round",
                      color=color if on else "#283748")
        if scan[-2, j*400+200] > 10:
            face.add_patch(Circle((x+1.39,.12), .065, color=color))
    for row, labels, traces, color, title in [
        (1, [f"D{n}" for n in order], scan[1:7], "#00796f", "Digit strobes"),
        (2, list("abcdefg"), scan[7:14], "#285ca5", "Shared segment drives")]:
        ax = fig.add_subplot(grid[row, :])
        for j, v in enumerate(traces):
            ax.plot(scan[0]/1000, -j+v/15, color=color, lw=1.4)
        ax.set(yticks=-np.arange(len(labels))+.35, yticklabels=labels, xlim=(0,2.4),
               xticks=np.arange(7)*.4, xlabel="Frame time (ms)")
        ax.set_title(title+"   /   0 to 11 V per row", loc="left", fontsize=11)
        ax.grid(axis="x", alpha=.35)
    ax = fig.add_subplot(grid[3,0])
    ax.plot(scan[0]/1000, scan[-1], color="#285ca5", label="Switched feed")
    ax.plot(scan[0]/1000, scan[-2], color="#cf542e", label="Decimal point")
    ax.set(xlabel="Frame time (ms)", ylabel="Current (mA)", xticks=np.arange(7)*.4)
    ax.legend(loc="upper left", fontsize=8)
    ax = fig.add_subplot(grid[3,1])
    for v, label, color in zip(edge[3:], ["DS15-5", "DS15-4", "Point"], ["#00796f","#285ca5","#cf542e"]):
        ax.plot(edge[0], v, label=label, color=color)
    ax.set(xlim=(-2, 9), xlabel="Time from D5 falling edge (µs)", ylabel="LED current (mA)")
    ax.legend(fontsize=8, loc="center")
    fig.savefig(out / "display.png", dpi=150)
    plt.close(fig)



if __name__ == "__main__":
    summary, leds, slots = [], [], []
    for pos, word in cases:
        measure(pos, word, summary, leds, slots)
    fine = []
    measure(4, "123456", fine, [], [], step=0.1)
    assert abs(fine[0][2] - summary[4][2]) < 0.1
    assert abs(fine[0][4] - summary[4][4]) < 0.1
    assert summary[-1][2] > summary[-2][2]
    save("resolution", "position word mean_mA peak_mA overlap_us unstrobed_peak_mA", fine)
    save("loading", "position word mean_mA peak_mA overlap_us unstrobed_peak_mA", summary)
    save("leds", "position word DS segment center_mA peak_mA mean_mA", leds)
    save("slots", "position word DS illuminated strobe_us digit_center_mA feed_center_mA", slots)
    plot()
