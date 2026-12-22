"""All-band transfer study. Run with python -B from the Model 244 root."""
import csv
import numpy as np
import run_244_cycles as cycles

core = cycles.core
out = core.root / "studies" / "244" / "bands"
out.mkdir(parents=True, exist_ok=True)
# Independent transfer targets in Hz, indexed by shaft position.
modes = {
    1: ("1.8–2.0", 12500000, 12700000, -10700000),
    2: ("3.5–7.5", 12500000, 16500000, -9000000),
    3: ("14–30", 5000000, 21000000, 9000000),
    4: ("COUNT", 50000, 22000000, 0),
}


def save(name, header, rows):
    with (out / (name+".csv")).open("w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow(header.split())
        w.writerows(rows)


def front_end(mhz):
    # Short settled windows at the radio endpoints and upper COUNT reference.
    body = core.deck(core.rf | {"XIC14-2", "R14-6"}) + core.ttl_inputs + f"""
Vbat bat 0 13.8
Vttl ttl 0 5.14
Vrf input 0 sin(0 {0.1*np.sqrt(2)} {mhz}Meg)
Vr reset 0 0
"""
    sig = core.run(body, f"tran {1/(40*mhz*1e6)} 60u", "time cka qd")
    t = sig["time"]*1e6
    falls = core.edges(t, sig["cka"], 1.4, False)
    rises = core.edges(t, sig["qd"], 6)
    n = sum(falls > 40)
    m = sum(rises > 40)
    assert n == round(20*mhz) and m == round(2*mhz), (mhz,n,m)
    assert np.max(abs(np.diff(rises[rises>40])*mhz-10)) < .1
    cka = sig["cka"][t>40]
    print("RF", mhz, n, m, flush=True)
    late = rises[rises>40]
    rate = 1/np.median(np.diff(late))
    ends = core.edges(t,sig["qd"],6,False)
    width = 1000*np.median(ends[np.searchsorted(ends,late[:-1])]-late[:-1])
    assert abs(rate-mhz/10)<.01 and abs(width*mhz-2000)<50
    return [mhz,round(cka.min(),4),round(cka.max(),4),n,m,round(rate,5),
            round(width,2),mhz>15,width<325]


def hardware_windows():
    presets, panel_rows, cases = {}, [], []
    for pos, (_,lo,hi,offset) in modes.items():
        word, raw = cycles.switch.simulate(pos)
        assert word == cycles.switch.words[pos]
        presets[pos] = int(word)
        # Independent check of the strobe-selected input bits.
        for i, digit in enumerate(word):
            levels = [np.interp(2600+400*i,raw["time"]*1e6,raw[k])
                      for k in cycles.switch.bits]
            assert all(v <= 2.2 or v >= 7.5 for v in levels)
            assert sum(2**j for j,v in enumerate(levels) if v>=7.5) == int(digit)
        for hz in sorted({0,lo,hi,*{1:[],2:[16000000],3:[12000000,19000000],
                                      4:[10000000]}[pos]}):
            stored = (presets[pos]+hz//100)%1000000
            face = cycles.read_panel(pos,f"{stored:06d}",panel_rows)
            if hz:
                assert float(face.replace("_","")) == (hz+offset)/1e6
            cases.append([pos,hz,word,f"{stored:06d}",face])
            print("LED",pos,hz,face,flush=True)
    save("panel","position word DS segments symbol a_mA b_mA c_mA d_mA e_mA f_mA g_mA point_mA",panel_rows)
    save("checks","position input_Hz preset stored face",cases)
    rf = [front_end(mhz) for mhz in [5,12.5,12.7,16.5,21,22]]
    save("rf","MHz CKA_min_V CKA_max_V CKA_falls QD_rises QD_MHz high_ns above_1p5_MHz below_325_ns",rf)
    return presets


def transfer(pos, preset, hz):
    # One falling edge per RF period, first at half a cycle, gate [0,100 ms).
    falls = (hz+4)//10
    pulses = (falls+2)//10  # QD rises on falls 8, 18, ...
    total = preset+pulses
    stored = total%1000000
    visible = stored%100000 if pos in (1,2) else stored
    return pulses,total//1000000,stored,visible


def sweep(presets):
    data, limits, wraps, changes, summary = [], [], [], [], []
    header = "position input_Hz QD_rises carries stored visible_Hz"
    for pos, (name,lo,hi,offset) in modes.items():
        preset = presets[pos]
        hz = np.arange(lo,hi+1,100,dtype=np.int64)
        pulses,carries,stored,face = transfer(pos,preset,hz)
        assert np.all(pulses*100==hz)
        assert np.all(stored*100==hz+offset) and np.all(face==stored)
        assert np.all(np.diff(face)==1)
        summary.append([pos,lo,hi,offset,len(hz),int(carries.sum()),
                        int((hz>15000000).sum()),int(abs(face*100-hz-offset).max())])
        print(name,len(hz),"points checked",flush=True)
        for i in range(0,len(hz),100):
            data.append([pos,hz[i],pulses[i],carries[i],f"{stored[i]:06d}",face[i]*100])
        for bound in (lo,hi):
            for x in [bound-100,bound,bound+100]:
                q,c,s,v = transfer(pos,preset,x)
                assert v*100 == x+offset
                limits.append([pos,x,q,c,f"{s:06d}",v*100,lo<=x<=hi])
        # Deliberately stress the decimal modulus even where RF cannot reach it.
        boundary = (1000000-preset)*100
        for x,target in zip([boundary-100,boundary,boundary+100],[999999,0,1]):
            q,c,s,v = transfer(pos,preset,x)
            assert s == target and c == int(x>=boundary)
            wraps.append([pos,x,q,c,f"{s:06d}",v*100])
        # Frequency change at a specified fraction of an open gate.
        for first,second in [(lo,hi),(hi,lo)]:
            for ms in (0,25,50,75,100):
                cycles_in_gate,rem = divmod(first*ms+second*(100-ms),1000)
                assert rem==0
                q = (cycles_in_gate+2)//10
                result = (preset+q)%1000000
                target = (first*ms+second*(100-ms))//100+offset
                assert result*100 == target
                changes.append([pos,first,second,ms,q,f"{result:06d}",target])
    save("sweep",header,data)
    save("edges",header+" in_range",limits)
    save("rollover",header,wraps)
    save("changes","position first_Hz second_Hz change_ms QD_rises stored indicated_Hz",changes)
    save("summary","position low_Hz high_Hz offset_Hz points carries above_rating max_error_Hz",summary)


def rollover():
    # Direct counter fixture avoids inventing a 100 MHz RF source.
    deck,_ = cycles.panel.fixture(4,"999999")
    deck = deck.replace("Vload load 0 11","Vload load 0 pulse(11 0 3m 5n 5n 2m 5m)")
    deck = deck.replace("Vclock qd 0 0","Vclock qd 0 pulse(0 11 3.5m 5n 5n 400n 1u)")
    keys = cycles.switch.digits + cycles.switch.display
    raw = core.run(deck,"tran 100n 3502u","time "+" ".join(keys))
    rows = []
    for us,want in [(3499.9,"999999"),(3500.3,"000000"),(3501.3,"000001")]:
        values = "".join(str(round(np.interp(us,raw["time"]*1e6,raw[k]))) for k in keys)
        assert values == want*2, values
        rows.append([us,values[:6],values[6:]])
    save("carry_test","us counter transparent_latch",rows)


def plot():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    table = np.genfromtxt(out/"sweep.csv",delimiter=",",names=True)
    with (out/"checks.csv").open() as f:
        marks = list(csv.DictReader(f))
    fig,axes = plt.subplots(2,2,figsize=(11,7))
    fig.subplots_adjust(left=.09,right=.97,top=.82,bottom=.12,hspace=.55,wspace=.24)
    fig.suptitle("Ten-Tec 244    /    Input frequency and panel reading",fontsize=17,
                 weight="bold",color="#19334b",y=.98)
    fig.text(.5,.909,"Dots show LED simulations. Shading flags only the 1.5 MHz rate limit. Check pulse width separately.",
             ha="center",fontsize=10)
    for ax,(pos,(name,lo,hi,offset)) in zip(axes.flat,modes.items()):
        rows = table[table["position"]==pos]
        if hi>15000000:
            ax.axvspan(15,hi/1e6, color="#ffebd3")
        ax.plot(rows["input_Hz"]/1e6,rows["visible_Hz"]/1e6,color="#126865",lw=2.4)
        for mark in marks:
            hz = int(mark["input_Hz"])
            if int(mark["position"])==pos and hz:
                ax.scatter(hz/1e6,float(mark["face"].replace("_","")),s=55,
                           color="#244a83",edgecolor="white",zorder=4)
        ax.set_title(f"{name}     /     {offset/1e6:+g} MHz",loc="left",weight="bold",size=12)
        ax.grid(alpha=.23)
        ax.set_axisbelow(True)
        ax.set_xticks([[12.5,12.55,12.6,12.65,12.7],[12.5,13.5,14.5,15.5,16.5],
                       [5,9,13,17,21],[.05,5,10,15,22]][pos-1])
        ax.set_yticks([[1.8,1.85,1.9,1.95,2],[3.5,4.5,5.5,6.5,7.5],
                       [14,18,22,26,30],[.05,5,10,15,20,22]][pos-1])
        ax.ticklabel_format(useOffset=False)
        ax.spines[["right","top"]].set_visible(False)
        ax.set(xlabel="Input (MHz)",ylabel="Reading (MHz)")
    fig.savefig(out/"bands.png",dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    sweep(hardware_windows())
    rollover()
    plot()
