"""Model 244 coupled display and supply study. Run from the project root."""
import csv
import numpy as np
import run_80315_operation as panel

system = panel.system
core = system.core
out = core.root / "studies" / "244" / "power"
out.mkdir(parents=True,exist_ok=True)
rails = (core.group("R",1,2,3,4,5) | core.group("C",1,3,4,5,13,16) |
         {"XD14-1","XIC14-4"})
words = ["111111","000000","123456","888888"]


def save(name,header,rows):
    with (out/(name+".csv")).open("w",newline="") as f:
        w = csv.writer(f)
        w.writerow(header.split())
        for row in rows:
            w.writerow([round(float(x),7) if isinstance(x,(float,np.floating)) else x for x in row])


def power_parts(mk,ttl):
    # Reconcile the internally powered pass source with the external supply.
    lines = [" ".join(core.rows[ref]) for ref in sorted(rails)]
    lines[lines.index("XD14-1 0 z DI_1N4741A")] = "XD14-1 0 cath DI_1N4741A"
    lines += ["Vdiode z cath 0",
              "Bpassfeed bat 0 I=max(0,v(pass,ttl)/4.7)",
              f"Bmk z 0 I={mk*.001}*min(1,max(0,v(z)/5))",
              f"Bttl ttl 0 I={ttl*.001}*min(1,max(0,v(ttl)/3))",
              "Baux bat 0 I=0.005*min(1,max(0,v(bat)/10))",
              "Rpull bat 0 695"]
    return lines


def rf_bias():
    # Use an operating-point sweep for the idle input network.
    body = core.deck(core.rf)+core.ttl_inputs+"""
Vbat bat 0 13.8
Vttl ttl 0 5.14
Vinput input 0 0
"""
    data = core.run(body,"dc vbat 0 15 0.5","bat vbat#branch")
    current = -data["vbat#branch"]
    save("rf_bias","bat_V idle_mA",zip(data["bat"],1000*current))
    return "Brf bat 0 I=pwl(v(bat),"+",".join(
        f"{v},{i:.9g}" for v,i in zip(data["bat"],current))+")"


def combined(word,v,mk,ttl,wire,rf,position=4):
    lines = panel.fixture(position,word)[0].splitlines()
    lines.remove("Vrail z 0 11")
    lines.remove("Vbat Net-_P1-JUMPER_ 0 13.8")
    lines += power_parts(mk,ttl)+[rf,f"Vsource src 0 {v}",
             f"Rlead src Net-_P1-JUMPER_ {wire}","Vdisplay bat disp 0"]
    for i,line in enumerate(lines):
        if line.startswith("Q15-") and " bat PN3638" in line:
            lines[i] = line.replace(" bat PN3638"," disp PN3638")
    assert sum(" disp PN3638" in line for line in lines)==6
    # IC14-3 behavioral strobes and segments source current internally.
    # Charge the positive base-drive resistor currents to the Zener rail.
    for n in [1,2,3,4,5,6,*range(14,21)]:
        _,a,b,r = system.rows[f"R15-{n}"]
        if n in [4,5,6] or n>=14:
            a,b = b,a
        lines.append(f"Bbase{n} z 0 I=max(0,v({a},{b})/{r})")
    return "\n".join(lines)


def measure(case,rf):
    v,word,mk,ttl,wire = case
    resistors = [system.rows[f"R15-{n}"] for n in [*range(7,14),21]]
    nodes = sorted({x for r in resistors for x in r[1:3]}-{"0"})
    digits = [f"xic14-3.disp{n}" for n in panel.order]
    keys = "time bat ttl z pass vsource#branch vdiode#branch vdisplay#branch "
    sig = core.run(combined(word,v,mk,ttl,wire,rf),"tran 2u 7.2m",
                   keys+" ".join(nodes+digits))
    assert "".join(str(round(sig[d][-1])) for d in digits)==word
    t = sig["time"]
    assert t[-1]>=.00719999
    x = np.r_[.0048,t[t>.0048]]
    def get(key):
        return np.interp(x,t,sig[key]) if key!="0" else np.zeros_like(x)
    def avg(y):
        return np.trapezoid(y,x)/np.ptp(x)
    bat,z,rail,p = map(get,["bat","z","ttl","pass"])
    source = -get("vsource#branch")
    led = get("vdisplay#branch")
    iz = get("vdiode#branch")
    ip = (p-rail)/4.7
    loss = [avg((get(a)-get(b))**2/float(r)) for _,a,b,r in resistors]
    stats = [*case,1000*avg(source),1000*source.max(),1000*avg(led),v*avg(source)]
    for y in (bat,z,rail):
        stats.extend([avg(y),min(y),1000*np.ptp(y)])
    stats.extend([1000*avg(iz),1000*min(iz),1000*avg(ip)])
    heat = [*case,avg((bat-z)**2/47),avg(z*iz),avg((bat-p)*ip),avg(ip**2*4.7),
            avg(source**2)*wire,avg(source**2)*.05,*loss]
    print(case, "mA",round(stats[5],2),"bat/z/ttl",*[round(stats[i],4) for i in (9,12,15)],flush=True)
    if v==13.8 and mk==20 and wire==.25:
        grid = np.linspace(.0048,.0072,2401)
        waves = [np.interp(grid,x,y) for y in [bat,z,rail,1000*source,1000*led,1000*iz]]
        save("frame_"+word,"us bat_V mostek_V ttl_V source_mA anodes_mA zener_mA",
             np.vstack([(grid-.0048)*1e6,*waves]).T)
    return stats,heat


def startup(rf):
    # Powered-on switch, supply applied at t=0. Limit the source to 0.5 A.
    deck = combined("910000",13.8,20,25,.25,rf,2)
    # Avoid chatter when the idealized 2 V enable switches its own rail load.
    # Smooth only the startup fixture, leaving the installed model untouched.
    chip = (core.root/"models"/"MK50398N.sub").read_text()
    chip = chip.replace("(v(setn,vdd)>0.5*v(vss,vdd) && v(vss,vdd)>2)",
                        "min(1,max(0,(v(vss,vdd)-1.8)/0.4))")
    chip = chip.replace("v(en,vdd)>0.5 &&","v(en,vdd)>0 &&").replace(
        "/300) : 0","/300)*v(en,vdd) : 0")
    include = next(line for line in deck.splitlines() if "MK50398N.sub" in line)
    deck = deck.replace(include,chip)
    deck = deck.replace("Vsource src 0 13.8","Vsource src 0 PWL(0 0 1m 13.8)")
    deck = deck.replace("Rlead src Net-_P1-JUMPER_ 0.25",
                        "Blead src Net-_P1-JUMPER_ I=min(.5,v(src,Net-_P1-JUMPER_)/.25)")
    deck = deck.replace("Vstore store 0 0","Vstore store 0 pulse(11 0 110m 5n 5n 53.35u 200m)")
    deck = deck.replace("Vload load 0 11","Vload load 0 pulse(0 11 110.054m 5n 5n 5.427m 200m)")
    digits = [f"xic14-3.xdec{i}.val" for i in panel.order]
    latch = [f"xic14-3.disp{i}" for i in panel.order]
    sig = core.run(deck,"tran 10u 312m","time src bat z ttl refdiv vsource#branch store load "
                   +" ".join(digits+latch))
    t = sig["time"]*1000
    assert t[-1]>311.99
    def word(keys,x):
        return "".join(str(round(np.interp(x,t,sig[k]))) for k in keys)
    samples = [0,1,5,10,20,50,100,110.02,110.1,111,112,113,116,210,309,310.02,311.9]
    states = [[x,word(digits,x),word(latch,x)] for x in samples]
    save("initialization","ms counter latch",states)
    print(states,flush=True)
    assert word(digits,116)=="910000" and word(latch,309)=="000000"
    assert word(latch,311.9)=="910000"
    grid = np.unique(np.round(np.r_[np.arange(0,312,.02),samples],7))
    traces = [np.interp(grid,t,sig[k]) for k in ("src","bat","z","ttl","refdiv","store","load")]
    save("startup","ms input_V bat_V mostek_V ttl_V refdiv_V store_V load_V source_mA",
         np.vstack([grid,*traces,-1000*np.interp(grid,t,sig["vsource#branch"])]).T)


def sweep(rf):
    system.power_off()
    cases = [(v,w,20,25,.25) for v in (11,12,13,13.8,14) for w in words]
    cases += [(v,"888888",mk,ttl,.25) for v in (11,12,13.8,14)
              for mk,ttl in [(10,15),(40,40)]]
    cases += [(13.8,"123456",20,25,r) for r in (.05,.75)]
    prefix = "source_V word MK_mA TTL_mA lead_ohm "
    results,heat = [],[]
    for case in cases:
        row,powers = measure(case,rf)
        assert 4.75<row[16]<5.25
        assert abs(row[9]+row[5]*(case[-1]+.05)*.001-case[0])<.001
        assert abs(row[-1]-case[3])<.1
        results.append(row)
        heat.append(powers)
        save("rails",prefix+"source_mA peak_mA anodes_mA input_W bat_V bat_min_V bat_mVpp "
             "MK_V MK_min_V MK_mVpp TTL_V TTL_min_V TTL_mVpp Iz_mA Iz_min_mA pass_mA",results)
        save("loss",prefix+"R14_1_W D14_1_W pass_W R14_5_W lead_W S1E_W "+
             " ".join(f"R15_{n}_W" for n in [*range(7,14),21]),heat)
    assert all(results[i][5]<results[i+3][5] for i in range(0,20,4))


def dropout():
    rows = []
    for mk,ttl in [(10,15),(20,25),(40,40)]:
        deck = "\n".join(system.includes+power_parts(mk,ttl)+[
            ".temp 25","Vboard bat 0 13.8",
            "Bsegments z 0 I=7*max(0,v(z)-0.7)/15300"])
        data = core.run(deck,"dc vboard 6 14 .025","bat z ttl pass vdiode#branch")
        for v,z,t,p,i in zip(*(data[k] for k in ["bat","z","ttl","pass","vdiode#branch"])):
            rows.append([mk,ttl,v,z,t,i*1000,v-p,(v-z)**2/47,z*i,(v-p)*(p-t)/4.7])
        for k,threshold in [("z",10),("ttl",4.75),("vdiode#branch",.001)]:
            j = np.flatnonzero(data[k]>=threshold)[0]
            print("DC",mk,ttl,k,round(data["bat"][j],3),flush=True)
    save("dropout","MK_mA TTL_mA board_V MK_V TTL_V Iz_mA headroom_V R14_1_W D14_1_W pass_W",rows)


def reservoir(rf):
    # Compare reservoir loss with an unchanged board capacitor and load.
    template = combined("123456",13.8,20,25,.25,rf)
    assert "C1 bat 0 1000u" in template
    rows = []
    for uF,step in [(1000,2),(1000,1),(100,1),(0,1)]:
        deck = template.replace("C1 bat 0 1000u",f"C1 bat 0 {uF}u" if uF else "")
        data = core.run(deck,f"tran {step}u 7.2m","time bat z vsource#branch")
        t = data["time"]
        mask = t>=.0048
        rows.append([uF,step,1000*np.ptp(data["bat"][mask]),1000*np.ptp(data["z"][mask]),
                     -1000*data["vsource#branch"][mask].min()])
        print("C1",rows[-1],flush=True)
    assert abs(rows[0][2]-rows[1][2])<.5
    assert rows[1][2]<rows[2][2]<rows[3][2]
    save("reservoir","C1_uF step_us bat_mVpp MK_mVpp peak_mA",rows)


def plot():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    def read(name):
        return np.genfromtxt(out/(name+".csv"),delimiter=",",names=True)
    blue,green,orange,gray = "#245493","#08796d","#b7461c","#65558d"
    colors = [blue,green,gray,orange]
    fig,axes = plt.subplots(2,2,figsize=(12,8),layout="constrained")
    fig.suptitle("Ten-Tec 244    /    Supply current and rail voltages",weight="bold",size=17)
    ax=axes[0,0]
    r=read("rails")
    nominal=r[(r["MK_mA"]==20)&(r["lead_ohm"]==.25)]
    for word,c in zip(words,colors):
        g=nominal[nominal["word"]==int(word)]
        ax.plot(g["source_V"],g["source_mA"],"o-",color=c,label=word[:2]+"."+word[2:])
    ax.set(xlabel="Source (V)",ylabel="Mean input current (mA)",title="COUNT patterns   /   20 mA Mostek, 25 mA TTL")
    ax.legend(ncol=2)
    ax=axes[0,1]
    dc=read("dropout")
    for mk,c in zip([10,20,40],[blue,green,orange]):
        g=dc[(dc["MK_mA"]==mk)&(dc["board_V"]>=10)]
        ax.plot(g["board_V"],g["MK_V"],color=c,label=f"{mk} mA")
    ax.axhline(10,ls="--",color="gray",label="10 V minimum")
    ax.set(xlabel="Board supply after switch (V)",ylabel="Mostek supply (V)",
           title="47 Ω feed and Zener   /   seven segments driven")
    ax.legend(ncol=2,loc="lower right")
    ax=axes[1,0]
    g=read("frame_123456")
    for key,label,c in [("bat_V","Switched rail",blue),("mostek_V","Mostek",green)]:
        y=g[key]
        ax.plot(g["us"]/1000,1000*(y-y.mean()),color=c,label=label)
    ax.set(xlabel="Frame time (ms)",xticks=np.arange(7)*.4,ylabel="Deviation from mean (mV)",
           title="12.3456   /   13.8 V source, 0.25 Ω leads")
    ax.legend()
    ax=axes[1,1]
    s=read("startup")
    mask=s["ms"]<110
    for key,c,label in [("bat_V",blue,"Switched rail"),("mostek_V",green,"Mostek"),("ttl_V",orange,"TTL")]:
        ax.plot(s["ms"][mask],s[key][mask],color=c,label=label)
    ax.axvspan(0,s["ms"][s["source_mA"]>=499.9][-1],color=gray,alpha=.08)
    ax.set(xlabel="Time after power application (ms)",ylabel="Voltage (V)",
           title="Startup   /   shaded while source current is limited")
    ax.legend(loc="lower right")
    for ax in axes.flat:
        ax.set_axisbelow(True)
        ax.grid(alpha=.22)
        ax.spines[["top","right"]].set_visible(False)
    fig.savefig(out/"power.png",dpi=150)
    plt.close(fig)


if __name__=="__main__":
    rf = rf_bias()
    sweep(rf)
    dropout()
    reservoir(rf)
    startup(rf)
    plot()
