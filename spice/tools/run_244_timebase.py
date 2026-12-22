"""Model 244 active crystal oscillator, divider and calibration study."""
import csv
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import root, brentq
import run_80314_operation as core

out = core.root / "studies" / "244" / "timebase"
F0 = 5242880.
R = 40.
Q = 80000.
Z = Q*R
CM = 1/(2*np.pi*F0*Z)
K30 = 1/(2*np.pi*Z*35e-12)
F30 = np.hypot(F0,K30/2)-K30/2
trims = [5,10,15,20,25,30,32.5,35,40,45,50,55,60]


def save(name, fields, rows):
    with (out/(name+".csv")).open("w",newline="") as f:
        writer = csv.writer(f)
        writer.writerow(fields.split())
        writer.writerows(rows)


def oscillator(pf, fs=F0, esr=R, stray=3, linear=False, clamp=50):
    # Voltages relative to half supply. Time scaled to one series period.
    # Keep L and C fixed for ESR sweeps. Z is the motional impedance scale.
    ca,cb,c0 = 82e-12,(pf+stray)*1e-12,5e-12
    k = 1/(fs*(ca*cb+c0*(ca+cb)))
    def rhs(t,y):
        x,b,u,v = y  # xt, pin 6, Z*i_motional, v_motional
        drive = -55.2*b if linear else -6.9*np.tanh(8*b)
        a = (drive/120+x/560+b/1.8e6)/(1/120+1/560+1/1.8e6)
        ix = (a-x)/560-u/Z
        ib = (a-b)/1.8e6-(b if linear else b+6.9)/1e10+u/Z
        if clamp and not linear:
            ib -= np.sign(b)*.04*np.logaddexp(0,(abs(b)-7.4)/.04)/clamp
        return [(ix*(cb+c0)+ib*c0)*k,(ib*(ca+c0)+ix*c0)*k,
                2*np.pi*(x-b-esr*u/Z-v),2*np.pi*u]
    return rhs


def mode(pf,fs=F0,esr=R,stray=3):
    A = np.array(oscillator(pf,fs,esr,stray,True)(0,np.eye(4)))
    poles,vec = np.linalg.eig(A)
    i = np.argmax(poles.imag)
    return poles[i]*fs,vec[:,i]/vec[2,i]


def orbit(pf,fs=F0,esr=R,stray=3,guess=None,clamp=50):
    rhs = oscillator(pf,fs,esr,stray,clamp=clamp)
    pole,vec = mode(pf,fs,esr,stray)
    if pole.real <= 0:
        raise ValueError("No small-signal startup")
    def period(z,trace=False):
        x,b,amps,ppm = z
        y0 = np.array([x,b,amps*Z*1e-3,0])
        sol = solve_ivp(rhs,[0,1/(1+ppm*1e-6)],y0,method="DOP853",
                        rtol=1e-10,atol=1e-11,dense_output=trace)
        assert sol.success
        if trace:
            return sol.sol(np.linspace(0,sol.t[-1],512,endpoint=False))
        return (sol.y[:,-1]-y0)/amps
    if guess is None:
        guess = [2,1,4+.25*pf if clamp else 20,6000/(pf+10)]
    ans = root(period,guess,tol=1e-9)
    if max(abs(period(ans.x)))>1e-6 or abs(ans.x[2])<1e-4:
        raise ValueError((pf,ans.x,ans.message))
    wave = period(ans.x,True)
    return fs*(1+ans.x[3]*1e-6),wave,ans.x


def setup():
    out.mkdir(parents=True,exist_ok=True)
    core.setup()
    expected = {"XY14-1":["xt","osc6","XTAL5242880"],"R14-15":["xt","osc4","560"],
                "R14-16":["osc4","osc6","1.8Meg"],"C14-14":["xt","0","82p"],
                "C14-15":["osc6","0","{Ctrim}"]}
    for key,value in expected.items():
        assert core.rows[key][1:]==value, (key,core.rows[key])
    assert core.rows["XIC14-5"][1:]==("q24 0 0 osc4 bat osc6 osc7 0 0 q18 q19 tp "
                                       "q21 q22 q23 bat MC14521B").split()
    models = core.root/"models"
    crystal = (models/"XTAL5242880.sub").read_text()
    chip = (models/"MC14521B.sub").read_text()
    assert "FREQ=5242880 RS=40 C=5p Q=80000" in crystal
    assert all(s in chip for s in ("0.5*tanh(8*", "drive out2 120","in2 vs2 10G"))


def startup(pf,step):
    deck = core.deck({"XY14-1","R14-15","R14-16","C14-14","C14-15","XIC14-5"},trim=pf)
    deck += """
.options method=trap reltol=1e-7 vntol=1e-10 abstol=1e-13
Vbat bat 0 13.8
Cstray osc6 0 3p
Iseed 0 xt pulse(0 1m 1u 1n 1n 10n 10m)
"""
    sig = core.run(deck,f"tran {step}n 250u","time osc6")
    t,v = sig["time"],sig["osc6"]
    print("bias and final range",v[0],v[t>240e-6].min(),v[t>240e-6].max(),flush=True)
    edges = core.edges(t,v,v[0])
    mid = edges[edges>30e-6]
    f = (len(mid)-1)/(mid[-1]-mid[0])
    centers = np.arange(35,250,10)
    peaks = np.array([np.ptp(v[(t>=(u-5)*1e-6)&(t<(u+5)*1e-6)])/2 for u in centers])
    growth = np.polyfit(centers*1e-6,np.log(peaks),1)[0]
    pole,_ = mode(pf)
    print("startup",pf,step,peaks[[0,-1]],growth,pole.real,f,pole.imag/(2*np.pi),flush=True)
    return [pf,step,growth,pole.real,f,pole.imag/(2*np.pi)],list(zip(centers,peaks))


def starts():
    summary,trace = [],[]
    for step in [1,.5]:
        row,peaks = startup(32.5,step)
        assert abs(row[2]/row[3]-1)<.05 and abs(row[4]-row[5])<500
        summary.append(row)
        trace.extend([step,u,v*1e6] for u,v in peaks)
    save("startup","trim_pF step_ns fit_per_s pole_per_s transient_Hz pole_Hz",summary)
    save("envelope","step_ns center_us peak_uV",trace)
    growth = []
    for p in trims:
        for esr in (20,40,60):
            pole,_ = mode(p,esr=esr)
            assert pole.real>0
            growth.append([p,esr,pole.real,pole.imag/(2*np.pi),
                           1000*np.log(10000)/pole.real])
    save("growth","trim_pF ESR_ohm per_s linear_Hz to_10mV_ms",growth)


def reading(freq,rf=10000000,preset=0):
    gate = 2**19/freq
    falls = int(np.ceil(rf*gate-.5))
    qd = (falls+2)//10
    word = (preset+qd)%1000000
    return [freq,(freq/F0-1)*1e6,freq/2**20,gate*1000,rf*(F0/freq-1),
            qd,f"{word:06d}",(qd-rf/100)*100]


fields = "Hz ppm TP_Hz gate_ms continuous_error_Hz QD word step_error_Hz"


def pulling():
    data,limits = [],[]
    for p in trims:
        f,w,z = orbit(p)
        g,v,_ = orbit(p,F30,guess=z)
        power = np.mean((w[2]/Z)**2)*R*1000
        data.append([p,f,np.ptp(w[1]),power,*reading(g)])
        print("trim",p,f,g,power,flush=True)
        if p in (5,32.5,60):
            for clamp in (0,50,200):
                h,a,_ = orbit(p,clamp=clamp) if clamp!=50 else (f,w,z)
                limits.append([p,clamp,h,6.9+a[1].min(),6.9+a[1].max(),
                               np.mean((a[2]/Z)**2)*R*1000])
    assert np.all(np.diff([r[1] for r in data])<0)
    assert np.all(np.diff([r[4] for r in data])<0)
    assert data[-1][1]>F0 and data[0][4]>F0>data[-1][4]
    save("trimmer","pF series_model_Hz pin6_Vpp drive_mW "+fields,data)
    save("limits","pF clamp_ohm Hz pin6_min_V pin6_max_V drive_mW",limits)
    center = brentq(lambda p:orbit(p,F30)[0]-F0,5,60,xtol=.0001)
    local = []
    for p in (center-1,center-.5,center,center+.5,center+1):
        freq,wave,_ = orbit(p,F30)
        local.append([p,*reading(freq)])
        if p==center:
            assert abs(freq-F0)<.01
            save("cycle","ns xt_V pin6_V motional_mA",
                 zip(np.arange(512)*1e9/(512*freq),6.9+wave[0],6.9+wave[1],wave[2]*1000/Z))
    save("calibration","pF "+fields,local)
    print("30 pF example null",center,flush=True)


def drift():
    cases = [("COUNT",5000000,0),("COUNT",10000000,0),("COUNT",21000000,0),
             ("low",12500000,893000),("mid",12500000,910000),
             ("high",5000000,90000),("high",21000000,90000)]
    rows = []
    for ppm in range(-50,51):
        for name,rf,preset in cases:
            values = reading(F0*(1+ppm*1e-6),rf,preset)
            assert abs(values[-1]-values[4])<100
            assert ppm or values[-1]==0
            assert abs(values[2]*values[3]-500)<1e-9
            rows.append([name,rf,ppm,*values])
    save("drift","mode RF_Hz imposed_ppm "+fields,rows)
    # A temperature stability specification bounds drift but does not
    # determine its sign, turnover temperature or curve.
    temp = []
    for limit,low,high in [(10,0,60),(30,-20,70),(50,-40,85)]:
        for rf in (5000000,10000000,12500000,21000000):
            fast,slow = [reading(F0*(1+s*limit/1e6),rf) for s in (1,-1)]
            temp.append([low,high,limit,rf,fast[3],slow[3],fast[4],slow[4],
                         fast[-1],slow[-1]])
    save("temperature","from_C to_C bound_ppm RF_Hz min_gate_ms max_gate_ms "
         "min_error_Hz max_error_Hz fast_step_Hz slow_step_Hz",temp)


def divider():
    rows = []
    for ppm in [-30,0,30]:
        freq = F0*(1+ppm*1e-6)
        deck = core.deck({"XIC14-5"}).rstrip()+f" FOSC={freq:.9f}\n"
        deck += "Vbat bat 0 13.8\nVin osc6 0 0\n"
        # Breakpoints around expected transitions resolve Q20 to sub-µs
        # without driving any pin of the counter.
        edges = np.arange(1,5)*2**19/freq
        knots = [f"{e+offset*1e-6:.12f} {i%2}" for e in edges
                 for i,offset in enumerate(np.arange(-2,2,.05))]
        deck += "Vgrid grid 0 pwl(0 0\n"+"\n".join(
            "+ "+" ".join(knots[i:i+6]) for i in range(0,len(knots),6))+")\n"
        sig = core.run(deck,"tran 20u 401m","time tp")
        rise = core.edges(sig["time"],sig["tp"],6.9)
        fall = core.edges(sig["time"],sig["tp"],6.9,False)
        assert len(rise)==len(fall)==2
        width = rise[1]-fall[0]
        period = rise[1]-rise[0]
        assert abs(width-edges[0])<.2e-6 and abs(period-edges[1])<.2e-6
        rows.append([ppm,freq,width*1000,period*1000,1/period,(width-edges[0])*1e9])
    save("divider","ppm oscillator_Hz low_ms period_ms TP_Hz gate_residual_ns",rows)


def plot():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    def read(name):
        return np.genfromtxt(out/(name+".csv"),delimiter=",",names=True,dtype=None,encoding="utf8")
    blue,green,red = "#244b8b","#047665","#b74517"
    fig,axes = plt.subplots(2,2,figsize=(12,8),layout="constrained")
    fig.suptitle("Ten-Tec 244    /    Time base and calibration",size=17,weight="bold")
    ax = axes[0,0]
    env = read("envelope")
    for step,color,mark in [(1,blue,"o"),(.5,green,"+")]:
        x = env[env["step_ns"]==step]
        ax.plot(x["center_us"],x["peak_uV"],mark,color=color,mfc="none",label=f"{step:g} ns step")
    ax.plot(x["center_us"],x["peak_uV"][0]*np.exp((x["center_us"]-35)*1e-6*mode(32.5)[0].real),
            color=red,label="Linear prediction",lw=1)
    ax.set(title="Initial growth at IC14-5 pin 6   /   32.5 pF",
           xlabel="Time from start (µs)",ylabel="Peak AC voltage (µV)")
    ax.legend()
    ax=axes[0,1]
    trim = read("trimmer")
    for key,label,color in [("series_model_Hz","Series reference",blue),("Hz","30 pF reference",green)]:
        ax.plot(trim["pF"],trim[key]-F0,"o-",color=color,label=label,ms=4)
    ax.axhline(0,lw=1,color="#2b343a")
    ax.set(title="Two possible crystal specifications",xlabel="C14-15 (pF)",
           ylabel="Offset from 5,242,880 Hz (Hz)")
    ax.legend()
    drift_data = read("drift")
    ax = axes[1,0]
    for freq,color in [(5,blue),(10,green),(21,red)]:
        x = drift_data[(drift_data["mode"]=="COUNT")&(drift_data["RF_Hz"]==freq*1e6)]
        ax.plot(x["ppm"],x["continuous_error_Hz"],color=color,label=f"{freq} MHz input")
    ax.axvspan(-30,30,color=blue,alpha=.07)
    ax.set(title="Before display rounding   /   shaded ±30 ppm",
           xlabel="Time-base error (ppm)",ylabel="Reading error (Hz)")
    ax.legend()
    ax = axes[1,1]
    x = drift_data[(drift_data["mode"]=="COUNT")&(drift_data["RF_Hz"]==10000000)]
    ax.plot(x["ppm"],x["continuous_error_Hz"],"--",color=red,label="Continuous")
    ax.step(x["ppm"],x["step_error_Hz"],where="mid",color=green,label="Displayed")
    ax.set(title="10 MHz reference   /   fixed input phase",
           xlabel="Time-base error (ppm)",ylabel="Reading error (Hz)")
    ax.legend()
    for ax in axes.flat:
        ax.set_axisbelow(True)
        ax.grid(alpha=.25)
        ax.spines[["right","top"]].set_visible(False)
    fig.savefig(out/"timebase.png",dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    setup()
    starts()
    pulling()
    drift()
    divider()
    plot()
