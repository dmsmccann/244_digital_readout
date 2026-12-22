"""Hybrid three-cycle Model 244 study. Run from project root with python -B."""
import csv
import numpy as np
import run_244 as system
import run_80315_operation as panel
import run_80316_operation as switch

core = system.core
out = core.root / "studies" / "244" / "cycles"
out.mkdir(parents=True, exist_ok=True)


def save(name, header, rows):
    with (out / (name+".csv")).open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header.split())
        writer.writerows(rows)


def timing():
    selected = (core.group("R", 15, 16, 17, 18, 20, 21) |
                core.group("C", *range(14, 20)) |
                {"L14-2", "XIC14-5", "XIC14-6", "XY14-1"})
    body = core.deck(selected) + core.ttl_inputs.replace(
        "Xclock cka ttl ttlpin", "Xreset reset ttl ttlpin req=6k") + """
Vbat bat 0 13.8
Vttl ttl 0 5.14
"""
    # Independent source forces solver breakpoints around the divider edges.
    # No connection to the circuit. The one-shot detector has a 220 ns RC.
    boundaries = list(range(100000,600000,100000))
    boundaries.extend(x+53 for x in boundaries[::2])
    points = [f"{edge+offset:.3f}u {i%2}" for edge in sorted(boundaries)
              for i, offset in enumerate(np.arange(-4,4,.04))]
    body += "Vgrid grid 0 PWL(0 0\n" + "\n".join(
        "+ "+" ".join(points[i:i+8]) for i in range(0,len(points),8)) + ")\n"
    sig = core.run(body, "tran 5u 600m", "time tp reset store load")
    t = sig["time"]
    def edges(key, rising):
        threshold = 1.4 if key == "reset" else 6.9
        return core.edges(t, sig[key], threshold, rising)*1e6
    markers = [edges(k, rising) for k, rising in [
        ("tp", True), ("reset", True), ("store", False), ("store", True),
        ("load", True), ("load", False)]]
    print("Timing (us)", markers, flush=True)
    assert all(len(v) == 3 for v in markers)
    release = edges("reset", False)
    assert len(release) == 2
    times = np.column_stack([np.r_[0, release], *markers])
    assert np.all(abs(times[:,2]-times[:,0]-100000) < .05)
    assert np.all(abs(times[:,4]-times[:,3]-53.27) < .5)
    assert np.all(abs(times[:,6]-times[:,5]-5424.48) < 10)
    assert np.all(times[:,5] > times[:,4])
    save("timing", "open_us TP_us reset_us STORE_low_us STORE_high_us LOAD_high_us LOAD_low_us",
         times.round(6))
    return times


def front_end(mhz):
    body = core.deck(core.rf | {"XIC14-2", "R14-6"}) + core.ttl_inputs + f"""
Vbat bat 0 13.8
Vttl ttl 0 5.14
Vrf input 0 sin(0 {0.1*np.sqrt(2)} {mhz}Meg)
Vr reset 0 0
"""
    sig = core.run(body, f"tran {1/(40*mhz*1e6)} 60u", "time input if8 cka qa qd")
    t = sig["time"]*1e6
    falls = core.edges(t, sig["cka"], 1.4, False)
    rises = core.edges(t, sig["qd"], 6)
    idx = np.searchsorted((falls[:-1]+falls[1:])/2, rises[rises > 40])+1
    print(mhz, len(falls), len(rises), idx[:5], flush=True)
    assert np.all(np.diff(idx) == 10) and len(idx) >= mhz*1.9
    assert np.all(idx % 10 == 8)
    assert abs(np.median(np.diff(falls[falls > 40]))*mhz-1) < .01
    grid = np.linspace(56,60,4001)
    save(f"rf_{mhz}", "us input_V IF8_V CKA_V QA_V QD_V",
         np.vstack([grid]+[np.interp(grid,t,sig[k]) for k in
                          ("input","if8","cka","qa","qd")]).T.round(6))
    return int(np.median(np.diff(idx)))



def read_panel(pos, word, rows):
    # Replay the held word on the actual transistor/LED network.
    deck, names = panel.fixture(pos, word)
    raw = core.run(deck, "tran 1u 4.8m", " ".join(["time"]+names))
    face = ""
    for j, (n, char) in enumerate(zip(panel.order, word)):
        at = (2600+400*j)*1e-6
        currents = []
        for letter in "abcdefgp":
            key = f"vled{n}{letter}#branch"
            currents.append(1000*np.interp(at, raw["time"], raw[key]) if key in raw else 0)
        lit = "".join(c for c,y in zip("abcdefg", currents) if y > 10)
        symbol = str(panel.glyph.index(lit)) if lit else "_"
        assert symbol == ("_" if n == 6 and pos in (1, 2) else char)
        assert (currents[-1] > 10) == (n == 5)
        face += symbol + ("." if currents[-1] > 10 else "")
        rows.append([pos,word,n,lit or "blank",symbol,*np.round(currents,3)])
    return face


def cycles(pos, low, high, ratios, timing_data, summary, leds):
    preset, program = switch.simulate(pos)
    assert preset == switch.words[pos]
    # Extract each active digit's BCD from the second scan of the matrix.
    pt = program["time"]*1e6
    slots = []
    for j in range(6):
        at = 2600+400*j
        assert np.interp(at,pt,program[switch.strobes[j]]) > 5.5
        bits = [np.interp(at,pt,program[key]) for key in switch.bits]
        assert all(v < 2.2 or v > 7.5 for v in bits)
        slots.append(sum(2**i for i,v in enumerate(bits) if v > 7.5))
    assert "".join(map(str,slots)) == preset
    # RF changes once with reset asserted and once in the middle of a gate.
    def frequency(t):
        return np.where((t >= 150000) & (t < 450000), high, low)
    grid = np.unique(np.r_[np.arange(0,600001,50),timing_data.ravel(),
                           np.arange(400,600001,400)])
    gate, store, load, qd_rate, qd_count, counter, display = np.zeros((7,len(grid)))
    history = []
    state = held = int(preset)
    display.fill(held)  # previous no-signal reading before the first gate
    for cycle, (start,tp,stop,a,b,c,d) in enumerate(timing_data,1):
        assert state == int(preset) and stop < a < b < c < d
        active = (grid >= start) & (grid < stop)
        gate[active] = 1
        store[(grid >= a) & (grid < b)] = 1
        load[(grid >= c) & (grid < d)] = 1
        # A half-period phase offset keeps RF edges clear of coincident gate edges.
        # Integrate phase at each frequency change, preserving the /10 remainder.
        cuts = [start]+[x for x in (150000,450000) if start < x < stop]+[stop]
        phase = 0.
        events = []
        for left,right in zip(cuts,cuts[1:]):
            f = float(frequency(left))
            ratio = ratios[f]
            qd_rate[(grid >= left) & (grid < right)] = f/ratio
            end = phase+(right-left)*f
            # After reset, QD first rises on CKA fall 8, then 18, 28, ...
            first = 7.5 + ratio*np.ceil((phase-7.5)/ratio)
            events.extend(left+(np.arange(first,end,ratio)-phase)/f)
            phase = end
        edges = np.array(events)
        assert np.all(np.diff(edges)>0) and start < edges[0] < edges[-1] < stop
        num = len(edges)
        expected = [low, high, (low+high)/2][cycle-1]
        assert num == round(expected*10000)
        sampled = np.searchsorted(edges,grid[active],side="right")
        qd_count[active] = sampled
        counter[active] = (state+sampled)%1000000
        state = (state+num)%1000000
        assert state == round((expected-(9 if pos == 2 else 0))*10000)
        history.append([round(start,6),"open",f"{int(preset):06d}",f"{held:06d}"])
        history.append([round(stop,6),"reset",f"{state:06d}",f"{held:06d}"])
        before = held
        held = state  # STORE transparent low, prescaler already reset
        display[grid >= a] = held
        counter[grid >= stop] = state
        history.extend([[round(a,6),"STORE low",f"{state:06d}",f"{held:06d}"],
                        [round(b,6),"STORE high",f"{state:06d}",f"{held:06d}"],
                        [round(c,6),"LOAD high",f"{state:06d}",f"{held:06d}"]])
        loaded = set()
        for k in range(int(c//400),int(d//400)+1):
            rise, fall = k*400+5, (k+1)*400
            if c+2 <= rise < d:
                j = k%6
                place = 10**(5-j)
                state += (slots[j]-state//place%10)*place
                counter[grid >= fall] = state
                loaded.add(j)
                history.append([fall,f"D{6-j}",f"{state:06d}",f"{held:06d}"])
        at_end = int(counter[np.searchsorted(grid,d)])
        history.append([round(d,6),"LOAD low",f"{at_end:06d}",f"{held:06d}"])
        assert len(loaded)==6 and state==at_end==int(preset)
        assert np.all(display[(grid>=start)&(grid<a)]==before)
        assert np.all(display[grid>=b]==held)
        face = read_panel(pos,f"{held:06d}",leds)
        assert float(face.replace("_","")) == held/10000
        print(pos, cycle, num, face, flush=True)
        summary.append([pos,cycle,preset,round(phase),num,f"{before:06d}",
                        f"{held:06d}",face,f"{state:06d}",round(edges[0],5),round(edges[-1],5)])
    save(f"events{pos}", "us event counter latch", sorted(history))
    save(f"timeline{pos}", "us MHz rms_mV gate QD_MHz admitted_edges STORE_low LOAD_high counter latch",
         np.array([grid,frequency(grid),np.full_like(grid,100),gate,qd_rate,qd_count,
                   store,load,counter,display]).T.round(6))


def study():
    times = timing()
    ratios = {mhz:front_end(mhz) for mhz in (10,12.5,14)}
    summary, leds = [], []
    for pos, low, high in [(4,10,12.5),(2,12.5,14)]:
        cycles(pos,low,high,ratios,times,summary,leds)
    save("readings","position cycle preset CKA_falls QD_rises previous stored face reloaded first_QD_us last_QD_us",summary)
    save("panel","position word DS segments symbol a_mA b_mA c_mA d_mA e_mA f_mA g_mA point_mA",leds)


def plots():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter

    def read(name):
        return np.loadtxt(out/(name+".csv"), delimiter=",", skiprows=1).T

    blue, green, orange, ink = "#28589a","#08796d","#bc4b19","#223447"
    plt.rcParams.update({"axes.spines.top":False, "axes.spines.right":False,
                         "axes.labelcolor":ink, "text.color":ink, "font.size":10})
    times = read("timing")
    with (out/"readings.csv").open() as f:
        readings = list(csv.DictReader(f))
    with (out/"panel.csv").open() as f:
        lamps = list(csv.DictReader(f))
    for pos, mode in [(4,"COUNT"), (2,"3.5–7.5 MHz")]:
        t, rf, rms, gate, qd, pulses, store, load, count, latch = read(f"timeline{pos}")
        t = t/1000
        fig, axes = plt.subplots(8, 1, figsize=(11,11), sharex=True, layout="constrained",
                                 gridspec_kw={"height_ratios":[1,.65,1,1.3,.65,.65,1.4,.9]})
        fig.suptitle(f"Ten-Tec 244    /    {mode}     •     Three measurement cycles",
                     weight="bold", fontsize=15)
        for ax, data, label, color in zip(axes,
                [rf,gate,qd,count,1-store,load,latch],
                ["RF input\nMHz","Gate","QD rate\nMHz","Counter","STORE","LOAD","Latch"],
                [blue,green,blue,ink,orange,green,blue]):
            for start in [0,200,400]:
                ax.axvspan(start,start+100,color="#e8f4f0")
            ax.step(t,data,where="post",color=color,lw=1.7)
            ax.set_ylabel(label,rotation=0,ha="right",va="center",labelpad=15)
            ax.set_xlim(0,600)
            ax.set_xticks(np.arange(0,601,50))
            ax.grid(axis="x",alpha=.25)
        axes[0].set_title(f"Constant {rms[0]:.0f} mV RMS envelope    •    Shading marks the open gate    •    Pulse widths enlarged in the detail figure",
                          fontsize=10,loc="left")
        axes[0].set_yticks(np.unique(rf))
        axes[2].set_yticks([0,max(qd)])
        for i in [1,4,5]:
            axes[i].set(ylim=(-.2,1.2),yticks=[0,1],yticklabels=["shut","open"] if i==1 else ["L","H"])
        for ax in (axes[3],axes[6]):
            ax.yaxis.set_major_formatter(FuncFormatter(lambda x,_: f"{x:,.0f}"))
        if pos==2:
            axes[3].set_yticks([0,500000,999999])
            axes[6].set_yticks([0,910000])
        else:
            axes[6].set_yticks([0,100000,125000])
        for row in readings:
            if int(row["position"])==pos:
                x = 150+200*(int(row["cycle"])-1)
                axes[6].text(x,.48,row["face"].replace("_","")+" MHz",
                             transform=axes[6].get_xaxis_transform(),ha="center",
                             weight="bold",color=blue,bbox=dict(fc="white",ec="none",pad=3))
        face = axes[7]
        face.set(ylim=(0,1),yticks=[],facecolor="#172331",ylabel="Panel")
        bars = [(0,2,1,2),(1,2,1,1),(1,1,1,0),(0,0,1,0),
                (0,1,0,0),(0,2,0,1),(0,1,1,1)]
        for row in readings:
            if int(row["position"]) != pos:
                continue
            center = 150+200*(int(row["cycle"])-1)
            for lamp in lamps:
                if lamp["position"] != str(pos) or lamp["word"] != row["stored"]:
                    continue
                n = int(lamp["DS"])
                x = center - 42 + (6-n)*14 + (4 if n < 5 else 0)
                for letter,(x1,y1,x2,y2) in zip("abcdefg",bars):
                    on = float(lamp[letter+"_mA"]) > 10
                    color = ("#78e699" if n==1 else "#ff695e") if on else "#283948"
                    face.plot([x+9*x1,x+9*x2],[.18+.32*y1,.18+.32*y2],color=color,lw=2.6)
                if float(lamp["point_mA"]) > 10:
                    face.plot(x+13,.18,"o",color="#ff695e",ms=4)
        face.set_xlabel("Elapsed time (ms)    /    Panel snapshots after each STORE")
        fig.savefig(out/f"cycles{pos}.png",dpi=145)
        plt.close(fig)

    fig, axes = plt.subplots(4,1,figsize=(11,8),layout="constrained")
    fig.suptitle("Ten-Tec 244    /    From RF edges to the next preset",weight="bold")
    t,rf,amp,cka,qa,qd = read("rf_10")
    axes[0].plot(t-56,rf*1000,color=blue)
    axes[0].set(xlim=(0,2.2),ylabel="Input (mV)")
    axes[0].set_title("10 MHz   /   Analog excerpt after settling",loc="left",size=11)
    for i,(y,scale,color) in enumerate([(cka,2,blue),(qa,5,green),(qd,14,orange)]):
        axes[1].plot(t-56,y/scale*0.8-i,color=color)
    axes[1].set(xlim=(0,2.2),yticks=[.4,-.6,-1.6],yticklabels=["CKA","QA","QD"],
                xlabel="Time in RF excerpt (µs)   /   Rows scaled separately")
    start,tp,reset,a,b,c,d = times[:,0]
    for ax, left,right,scale,unit in [(axes[2],-12,80,1,"µs"),(axes[3],-200,6000,1000,"ms")]:
        for i,(lo,hi,pol,color) in enumerate([(tp,1e6,1,blue),(a,b,0,orange),(c,d,1,green)]):
            x = np.array([tp+left,lo,hi,tp+right])
            x = np.unique(x.clip(tp+left,tp+right))
            level = np.where((x>=lo)&(x<hi),pol,1-pol)
            ax.step((x-tp)/scale,level*.7-i,where="post",color=color,lw=2)
        ax.set(yticks=[.35,-.65,-1.65],yticklabels=["TP14-1","STORE","LOAD"],
               xlabel=f"Time from first TP14-1 rising edge ({unit})")
        ax.grid(axis="x",alpha=.3)
    axes[2].set_title(f"Threshold crossings   /   STORE low {b-a:.2f} µs    •    LOAD high {(d-c)/1000:.3f} ms",
                      loc="left",size=11)
    fig.savefig(out/"detail.png",dpi=145)
    plt.close(fig)


if __name__ == "__main__":
    study()
    plots()
