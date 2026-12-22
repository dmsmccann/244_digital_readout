"""Model 244 single-fault fixtures. Run from the project root with python -B."""
import csv
import numpy as np
import run_80315_operation as panel
import run_80316_operation as switch
import run_244_power as power

system = panel.system
core = system.core
out = core.root / "studies" / "244" / "faults"
out.mkdir(parents=True, exist_ok=True)


def save(name, header, rows):
    with (out/(name+".csv")).open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header.split())
        w.writerows(rows)


def change(deck, old, new):
    assert deck.count(old)==1,old
    return deck.replace(old,new)


def disconnect(deck, ref, pin=1):
    # SPICE field index, e.g. field 1 is the BJT collector.
    line, = [s for s in deck.splitlines() if s.startswith(ref+" ")]
    fields = line.split()
    old = fields[pin]
    fields[pin] = "broken"
    return change(deck,line," ".join(fields))+f"\nRbreak broken {old} 1T"


faces = [
    ("normal","188888","18.8888"),
    ("Q15-4_open","188888","10.0000"),
    ("DS15-4_g_open","188888","18.0888"),
    ("Q15-17_open","188888","18._888"),
    ("S1D_open","188888","_8.8888"),
    ("R15-21_open","188888","188888"),
    ("zero_control","000000","00.0000"),
    ("Q15-4_CE_short","000000","88.8888"),
]


def displays():
    results,slots = [],[]
    for fault,word,target in faces:
        deck,names = panel.fixture(4,word)
        if fault in ("Q15-4_open","Q15-17_open","R15-21_open"):
            deck = disconnect(deck,fault.split("_")[0])
        elif fault=="DS15-4_g_open":
            deck = disconnect(deck,"XDS15-4",9)
        elif fault=="Q15-4_CE_short":
            deck += "\nRshort "+system.rows["Q15-4"][1]+" 0 0.1"
        elif fault=="S1D_open":
            # D4 throw of S1D is the COUNT contact. D3 remains connected.
            deck = disconnect(deck,"XS1",12)
        d6out = system.rows["R15-3"][1]
        raw = core.run(deck,"tran 1u 4.8m"," ".join(
            ["time","sg","d4","d6",d6out]+names+switch.display))
        actual = "".join(str(round(raw[k][-1])) for k in switch.display)
        assert actual==word
        face = ""
        for j,n in enumerate(panel.order):
            at = (2600+400*j)*1e-6
            def sample(key):
                return np.interp(at,raw["time"],raw[key])
            currents = [1000*sample(f"vled{n}{c}#branch") for c in "abcdefg"]
            point = 1000*sample("vled5p#branch") if n==5 else 0
            lit = "".join(c for c,x in zip("abcdefg",currents) if x>10)
            symbol = str(panel.glyph.index(lit)) if lit else "_"
            face += symbol+("." if point>10 else "")
            slots.append([fault,n,lit or "_",symbol,*np.round([*currents,point,
                          sample("sg"),sample("d4"),sample("d6"),sample(d6out)],4)])
        print(fault,word,face,flush=True)
        assert face==target
        results.append([fault,word,face])
    save("display","case latch face",results)
    save("segments","case DS strokes symbol a_mA b_mA c_mA d_mA e_mA f_mA g_mA "
         "point_mA IC3_9_V IC3_21_V IC3_23_V J15_13_V",slots)


def pulses(node,high,intervals):
    points = [f"0 {high}"]
    for a,b in intervals:
        points += [f"{a}u {high} {a+.005}u {11-high} {b}u {11-high} {b+.005}u {high}"]
    return f"V{node} {node} 0 PWL("+" ".join(points)+")"


def transfers():
    rows,logs = [],[]
    # Establish a good first reading. Introduce faults after its STORE.
    # The last two cases hold TP fixed after the first completed reload.
    for fault,reload,n,store in [
            ("normal",True,23,True),("no_STORE",True,23,False),
            ("no_LOAD",False,23,True),("no_QD",True,0,True),
            ("TP_low",True,23,False),("TP_high",True,0,False)]:
        deck = system.fixture(2)
        clock = [(3000+i,3000+i+.4) for i in range(12)]
        clock += [(6000+i,6000+i+.4) for i in range(n)]
        deck = change(deck,"Vclock qd 0 0",pulses("qd",0,clock))
        stores = [(3050,3103)]+([(6050,6103)] if store else [])
        loads = [(50,2650)]+([(3120,5720)] if reload else [])
        deck = change(deck,"Vstore store 0 0",pulses("store",11,stores))
        deck = change(deck,"Vload load 0 11",pulses("load",0,loads))
        raw = core.run(deck,"tran 1u 6120u"," ".join(
            ["time","qd","store","load"]+switch.digits+switch.display))
        t = raw["time"]*1e6
        def word(keys,us):
            return "".join(str(round(np.interp(us,t,raw[k]))) for k in keys)
        for x in [2900,3040,3110,5900,6040,6110]:
            logs.append([fault,x,word(switch.digits,x),word(switch.display,x)])
        assert word(switch.digits,2900)=="910000"
        assert word(switch.display,3110)==word(switch.display,6040)=="910012"
        assert word(switch.digits,5900)==("910000" if reload else "910012")
        count = word(switch.digits,6110)
        latch = word(switch.display,6110)
        assert int(count)==910000+(0 if reload else 12)+n
        assert latch==(count if store else "910012")
        assert len(core.edges(t,raw["qd"],5.5))==12+n
        assert len(core.edges(t,raw["store"],5.5,False))==len(stores)
        assert len(core.edges(t,raw["load"],5.5))==len(loads)
        print(fault,count,latch,flush=True)
        # Full gate arithmetic for 12.5 MHz then 14 MHz on 3.5–7.5.
        first = (910000+125000)%1000000
        second = ((910000 if reload else first)+(140000 if n else 0))%1000000
        visible = (second if store else first)%100000
        rows.append([fault,int(reload),n,int(store),count,latch,f"{visible/10000:.4f}"])
    save("transfers","case reload second_edges store counter latch example_MHz",rows)
    save("registers","case us counter latch",logs)


def gates():
    rows = []
    parts = (core.group("R",17,18,20,21) | core.group("C",18,19) | {"XIC14-6"})
    for fault,drive in [("normal","pulse(0 13.8 100u 10n 10n 10m 20m)"),
                        ("TP_low","0"),("TP_high","13.8")]:
        deck = core.deck(parts)+core.ttl_inputs.replace(
            "Xclock cka ttl ttlpin","Xreset reset ttl ttlpin req=6k")
        deck += f"Vlogic logic 0 13.8\nVttl ttl 0 5.14\nVtp tp 0 {drive}"
        sig = core.run(deck,"tran 100n 6m","time tp reset store load")
        t = sig["time"]*1e6
        def width(key,high):
            start = core.edges(t,sig[key],6.9,high)
            end = core.edges(t,sig[key],6.9,not high)
            assert len(start)==len(end)==int(fault=="normal")
            return round(end[0]-start[0],4) if len(start) else 0
        a,b = width("store",False),width("load",True)
        if fault=="normal":
            assert 45<a<60 and 4800<b<6100
        assert (sig["reset"][-1]>1.4)==(fault!="TP_low")
        rows.append([fault,round(sig["reset"][0],4),round(sig["reset"][-1],4),a,b])
    save("gates","case reset_start_V reset_end_V STORE_low_us LOAD_high_us",rows)


def rf_chain():
    rows = []
    for fault in ["normal","no_RF","C14-7_open","reset_high"]:
        body = core.deck(core.rf | {"XIC14-2","R14-6"})+core.ttl_inputs
        body += "Vbat bat 0 13.8\nVttl ttl 0 5.14\n"
        body += "Vrf input 0 "+("0" if fault=="no_RF" else "sin(0 .141421356 10Meg)")+"\n"
        body += "Vr reset 0 "+("3.15" if fault=="reset_high" else "0.505")
        if fault=="C14-7_open":
            body = disconnect(body,"C14-7")
        sig = core.run(body,"tran 2n 30u","time input if4 if8 cka qd reset")
        t = sig["time"]
        k = t>20e-6
        levels = [round(np.ptp(sig[node][k]),5) for node in ("input","if4","if8","cka")]
        falls = sum(core.edges(t,sig["cka"],1.4,False)>20e-6)
        rises = sum(core.edges(t,sig["qd"],6)>20e-6)
        print(fault,levels,falls,rises,flush=True)
        assert falls==(100 if fault in ("normal","reset_high") else 0)
        assert rises==(10 if fault=="normal" else 0)
        rows.append([fault,*levels,round(sig["reset"][-1],4),falls,rises])
    save("rf","case input_Vpp pin4_Vpp pin8_Vpp CKA_Vpp reset_V CKA_falls QD_rises",rows)


def offsets():
    rows = []
    for opened,want in [(None,"910000"),("D16-4","900000"),("D16-3","810000")]:
        preset,sig = switch.simulate(2,opened)
        assert preset==want
        t = sig["time"]*1e6
        bits = [round(np.interp(x,t,sig["pa"]),4) for x in [2600,3000]]
        assert [v>7.5 for v in bits]==[opened!="D16-3",opened!="D16-4"]
        word = (int(preset)+125000)%1000000
        rows.append([opened or "normal",*bits,preset,f"{word:06d}",f"{word%100000/10000:.4f}"])
    save("presets","case D6_A_V D5_A_V preset word_at_12p5MHz face_MHz",rows)


def supply():
    rows = []
    # Interpolate front-end bias without rewriting the separate power study.
    with (power.out/"rf_bias.csv").open() as f:
        rf = "Brf bat 0 I=pwl(v(bat),"+",".join(
            f"{r['bat_V']},{float(r['idle_mA'])/1000}" for r in csv.DictReader(f))+")"
    for fault,v in [("normal",13.8),("low_supply",11),("C1_open",13.8)]:
        deck = power.combined("123456",v,20,25,.25,rf)
        if fault=="C1_open":
            deck = change(deck,"C1 bat 0 1000u","")
        raw = core.run(deck,"tran 1u 7.2m","time bat z ttl vdiode#branch")
        k = raw["time"]>=.0048
        bat,z,ttl,iz = [raw[n][k] for n in ("bat","z","ttl","vdiode#branch")]
        assert (min(z)<10)==(fault=="low_supply") and min(ttl)>4.75
        rows.append([fault,v,*np.round([min(bat),np.ptp(bat)*1000,min(z),
                                        np.ptp(z)*1000,min(ttl),max(iz)*1000],5)])
    assert rows[2][3]>rows[0][3]*1.4
    save("supply","case source_V bat_min_V bat_mVpp MK_min_V MK_mVpp TTL_min_V Iz_peak_mA",rows)


def plot():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    with (out/"segments.csv").open() as f:
        lamps = list(csv.DictReader(f))
    fig,ax = plt.subplots(figsize=(11,8))
    ax.set(xlim=(0,20),ylim=(0,16))
    ax.axis("off")
    fig.subplots_adjust(left=.02,right=.98,top=.98,bottom=.02)
    def text(x,y,s,size=11,color="#173652",weight="normal"):
        ax.text(x,y,s,va="center",fontsize=size,color=color,weight=weight)
    text(.4,15.4,"Ten-Tec 244    /    Display fault comparisons",17,weight="bold")
    text(.4,14.75,"COUNT    •    Each row shows the simulated LED currents decoded at the center of each digit slot.",10)
    text(.4,13.92,"Condition",weight="bold")
    text(8,13.92,"Latch",weight="bold")
    text(11.2,13.92,"Panel viewed from the front",weight="bold")
    labels = ["Healthy","Q15-4 collector open","DS15-4 middle bar open",
              "Q15-17 collector open","S1D COUNT contact open","R15-21 open",
              "Healthy with no RF","Q15-4 collector to emitter short"]
    bars = [(0,2,1,2),(1,2,1,1),(1,1,1,0),(0,0,1,0),
            (0,1,0,0),(0,2,0,1),(0,1,1,1)]
    for i,(case,word,face) in enumerate(faces):
        y = 12.85-i*1.55-(.35 if i>=6 else 0)
        control = i in (0,6)
        text(.4,y,labels[i],color="#00776a" if control else "#173652",
             weight="bold" if control else "normal")
        text(8,y,word)
        ax.add_patch(Rectangle((11.2,y-.7),8.2,1.4,color="#132333"))
        for lamp in lamps:
            if lamp["case"]!=case:
                continue
            n = int(lamp["DS"])
            x = 11.65+(6-n)*1.28+(.25 if n<5 else 0)
            color = "#75ee9b" if n==1 else "#ff695c"
            for c,(x1,y1,x2,y2) in zip("abcdefg",bars):
                on = float(lamp[c+"_mA"])>10
                ax.plot([x+.7*x1,x+.7*x2],[y+.49*(y1-1),y+.49*(y2-1)],
                        lw=3.6,color=color if on else "#283b4d",solid_capstyle="round")
            if float(lamp["point_mA"])>10:
                ax.plot(x+1.03,y-.49,"o",ms=4,color=color)
    text(.4,.45,"Dark positions are blank. The point belongs to DS15-5. The rightmost digit is DS15-1.",10)
    fig.savefig(out/"faults.png",dpi=150)
    plt.close(fig)


if __name__=="__main__":
    displays()
    transfers()
    gates()
    rf_chain()
    offsets()
    supply()
    plot()
