"""Model 244 RF sensitivity study. Run python -B from project root."""
import csv
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import run_80314_operation as core

out = core.root / "studies" / "244" / "sensitivity"
levels = [5,10,15,20,25,30,40,50,60,75,80,100,150,250,500]
freqs = [5,7,9,10,12.5,12.7,14,15,16.5,19,21,22]
variants = {"base":(2,0,0), "small":(.5,0,0), "large":(8,0,0),
            "probe":(2,10,0), "large_probe":(8,10,0), "cable":(2,0,100)}
header = ("case MHz source_mVrms cycles window input_mVrms pin4_Vpp pin8_Vpp "
          "CKA_min_V CKA_max_V CKA_falls missed extra QD_rises QD_high_ns "
          "QD_spacing_error_pct pass_model")


def save(name, fields, rows):
    with (out/(name+".csv")).open("w",newline="") as f:
        w = csv.writer(f)
        w.writerow(fields.split())
        w.writerows(rows)


def test(args):
    case,f,mv,long = args
    coil,probe,cable = variants[case]
    source = "generator" if cable else "input"
    body = core.deck(core.rf | {"XIC14-2","R14-6"},coil,probe)+core.ttl_inputs+f"""
Vbat bat 0 13.8
Vttl ttl 0 5.14
Vr reset 0 0
Vrf {source} 0 sin(0 {mv*.001*np.sqrt(2)} {f}Meg)
"""
    if cable:
        body += f"Rgen generator input 50\nCline input 0 {cable}p\n"
    periods = max(120,round(60*f)) if long else 100
    steps = 60 if long else 32
    sig = core.run(body,f"tran {1/(steps*f*1e6)} {periods/(f*1e6)}",
                   "time input if4 if8 cka qd")
    t = sig["time"]*f*1e6
    assert abs(t[-1]-periods)<1e-5
    window = 100 if long else 50
    start = periods-window
    tail = t>=start
    # Assign edges to RF periods using the settled phase to avoid splitting
    # a train at a source zero crossing. Include half a cycle of guard time.
    falls = core.edges(t,sig["cka"],1.4,False)
    rises = core.edges(t,sig["qd"],6)
    ends = core.edges(t,sig["qd"],6,False)
    def bins(edges):
        late = edges[edges>=start]
        if not len(late):
            return np.zeros(window,dtype=int)
        phase = np.angle(np.mean(np.exp(2j*np.pi*late)))/(2*np.pi)
        indices = np.floor(edges-start-phase+.5).astype(int)
        return np.bincount(indices[(indices>=0)&(indices<window)],minlength=window)
    per = bins(falls)
    missed = int(sum(per==0))
    extra = int(np.maximum(per-1,0).sum())
    q = rises[rises>=start]
    error = 100*np.max(abs(np.diff(q)/10-1)) if len(q)>1 else None
    widths = ends[np.searchsorted(ends,q[:-1])]-q[:-1] if len(q)>1 else []
    width = np.median(widths)*1000/f if len(widths) else None
    ok = not (missed or extra) and len(q)==window//10 and error is not None and error<1
    volts = sig["cka"][tail]
    rms = np.sqrt(np.mean(np.interp(np.linspace(start,periods,window*64,endpoint=False),
                                    t,sig["input"])**2))*1000
    if long and f in (5,10,21):
        x = np.linspace(periods-20,periods,2001)
        signals = ["input","if4","if8","cka","qd"]
        traces = np.array([np.interp(x,t,sig[k]) for k in signals])
        save(f"wave_{f:g}_{mv:g}","ns input_V pin4_V pin8_V CKA_V QD_V",
             np.vstack([(x-x[0])*1000/f,*traces]).T.round(6))
    row = [case,f,mv,periods,window,rms,np.ptp(sig["if4"][tail]),np.ptp(sig["if8"][tail]),
           volts.min(),volts.max(),int(per.sum()),missed,extra,len(q),width,error,int(ok)]
    return [round(float(x),5) if isinstance(x,(np.floating,float)) else x for x in row]


def scan(pool):
    jobs = [(case,f,v,False) for case in variants
            for f in (freqs if case=="base" else [5,10,15,21])
            for v in levels]
    rows = []
    for i,row in enumerate(pool.map(test,jobs)):
        rows.append(row)
        if (i+1)%len(levels)==0:
            passing = [r[2] for r in rows[-len(levels):] if r[-1]]
            print(row[:2],passing,flush=True)
            save("screen",header,rows)
    return rows


def confirm(pool,rows):
    # Re-evaluate the bracket independently with a finer step and a longer run.
    done = {}
    jobs = []
    for f in freqs:
        first = min(r[2] for r in rows if r[0]=="base" and r[1]==f and r[-1])
        low = levels[levels.index(first)-1]
        targets = {first,low,100}
        if f in (5,10,21):
            targets.add(500)
        jobs.extend(("base",f,v,True) for v in sorted(targets))
    while jobs:
        for row in pool.map(test,jobs):
            done[row[1],row[2]] = row
            print("long",row[1:3],row[10:14],row[-1],flush=True)
            save("confirmation",header,sorted(done.values()))
        jobs = []
        for f in freqs:
            passed = min(v for (mhz,v),r in done.items() if mhz==f and r[-1])
            # Fill any gap caused by a changed pass/fail result.
            for v in levels:
                if v>=passed or (f,v) in done:
                    continue
                if v>=min(k[1] for k in done if k[0]==f) or v==levels[levels.index(passed)-1]:
                    jobs.append(("base",f,v,True))
    return sorted(done.values())


def report(rows,extended):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    assert len(rows)==480
    thresholds = []
    for data,run in [(rows,"screen"),(extended,"long")]:
        for case in variants:
            for f in freqs:
                group = sorted((r for r in data if r[:2]==[case,f]),key=lambda r:r[2])
                if not group:
                    continue
                passing = [r for r in group if r[-1]]
                first = passing[0]
                prev = group[group.index(first)-1]
                assert not prev[-1] and levels.index(prev[2])+1==levels.index(first[2])
                assert all(r[-1] for r in group[group.index(first):])
                hundred = next(r for r in group if r[2]==100)
                thresholds.append([run,case,f,prev[2],first[2],first[5],prev[9],first[9],
                                   hundred[-1],hundred[14]])
    save("thresholds","run case MHz fail_mV pass_mV board_pass_mV fail_peak_V pass_peak_V "
         "pass_at_100mV high_ns_at_100mV",thresholds)
    long = [r for r in thresholds if r[0]=="long"]
    assert len(long)==len(freqs) and len(thresholds)==44
    blue,green,orange = "#244e89","#08796d","#b3441d"
    fig,axes = plt.subplots(2,2,figsize=(12,8),layout="constrained")
    fig.suptitle("Ten-Tec 244    /    RF sensitivity at the divide-by-ten stage",
                 weight="bold",size=16)
    ax=axes[0,0]
    x,lo,hi = np.array([r[2:5] for r in long]).T
    ax.vlines(x,lo,hi,color="#8a9faf",lw=2)
    ax.scatter(x,hi,color=green,label="Lowest pass",zorder=4)
    ax.scatter(x,lo,color=orange,marker="x",label="Adjacent failure",zorder=4)
    ax.set(title="2 µH winding   /   60 µs trials",xlabel="Input (MHz)",ylabel="Input (mV RMS)")
    ax.legend()
    ax=axes[0,1]
    for case,label,color,marker in zip(["small","base","large","probe","cable"],
                                       ["0.5 µH","2 µH","8 µH","2 µH + probe","2 µH + cable"],
                                       [orange,blue,green,"#935ca0","#94740a"],"os^x+"):
        group = [r for r in thresholds if r[:2]==["screen",case] and r[2] in (5,10,15,21)]
        shift = (list(variants).index(case)-2)*.18
        ax.scatter([r[2]+shift for r in group],[r[4] for r in group],label=label,
                   color=color,marker=marker,s=45)
    ax.set(title="Loading   /   100-cycle screen",xticks=[5,10,15,21],
           ylabel="First passing source (mV RMS)",xlabel="Input (MHz)")
    ax.legend(fontsize=8)
    ax=axes[1,0]
    for f,color in zip([5,10,21],[blue,green,orange]):
        g = [r for r in rows if r[:2]==["base",f]]
        ax.semilogx([r[2] for r in g],[r[7] for r in g],"o-",ms=3,color=color,label=f"{f} MHz")
    ax.set(title="Amplifier limiting   /   IC14-1 pin 8",xlabel="Input (mV RMS)",ylabel="Swing (V peak-to-peak)")
    ax.legend()
    ax=axes[1,1]
    for mv,color in [(75,orange),(80,green),(100,blue)]:
        wave=np.loadtxt(out/f"wave_5_{mv}.csv",delimiter=",",skiprows=1).T
        ax.plot(wave[0],wave[4],color=color,label=f"{mv} mV")
    ax.axhline(1.4,color="#303f52",ls="--",lw=1,label="Model threshold")
    ax.set(xlim=(0,600),title="5 MHz   /   IC14-2 pin 14",xlabel="Time in excerpt (ns)",ylabel="CKA (V)")
    ax.legend(ncol=2,fontsize=8,loc="lower left")
    for ax in axes.flat:
        ax.set_axisbelow(True)
        ax.grid(alpha=.2)
        ax.spines[["top","right"]].set_visible(False)
    fig.savefig(out/"sensitivity.png",dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    out.mkdir(parents=True,exist_ok=True)
    with ProcessPoolExecutor(max_workers=4,initializer=core.setup) as pool:
        rows = scan(pool)
        extended = confirm(pool,rows)
    report(rows,extended)
