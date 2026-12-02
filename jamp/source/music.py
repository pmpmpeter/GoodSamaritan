"""Original synthesized background tracks, one distinct track per reel.
python3 music.py OUTDIR  -> writes <id>.wav for every entry in TRACKS"""
import sys, os, numpy as np
from scipy.io import wavfile
from scipy.signal import lfilter

SR = 44100
NOTE = {n: i for i, n in enumerate("C C# D D# E F F# G G# A A# B".split())}
SCALES = {"major": [0,2,4,5,7,9,11], "minor": [0,2,3,5,7,8,10], "dorian": [0,2,3,5,7,9,10],
          "mixo": [0,2,4,5,7,9,10], "penta": [0,2,4,7,9,12,14]}

def hz(m): return 440.0 * 2 ** ((m - 69) / 12)
def env(n, a, d, sus=0.0, r=0.05):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * (sus + (1 - sus) * np.exp(-t / max(d, 1e-4)))
    rr = int(r * SR)
    if rr and n > rr: e[-rr:] *= np.linspace(1, 0, rr)
    return e
def lp(x, cut):
    a = np.exp(-2 * np.pi * cut / SR); return lfilter([1 - a], [1, -a], x)
def hp(x, cut): return x - lp(x, cut)

# ---------- instruments ----------
def pluck(f, n):  # Karplus-Strong
    p = max(2, int(SR / f)); buf = np.random.uniform(-1, 1, p); out = np.empty(n)
    for i in range(n):
        j = i % p; out[i] = buf[j]; buf[j] = 0.5 * (buf[j] + buf[(j + 1) % p]) * 0.996
    return out * env(n, 0.002, 2.0)
def bell(f, n):
    t = np.arange(n) / SR; m = np.sin(2*np.pi*f*3.5*t) * 2.0 * np.exp(-t*3)
    return np.sin(2*np.pi*f*t + m) * env(n, 0.003, 1.2)
def keys(f, n):
    t = np.arange(n) / SR
    s = sum(np.sin(2*np.pi*f*k*t) * (0.6 ** (k-1)) for k in range(1, 6))
    return s * env(n, 0.004, 0.9) * 0.5
def marimba(f, n):
    t = np.arange(n) / SR
    return (np.sin(2*np.pi*f*t) + 0.3*np.sin(2*np.pi*f*4*t)*np.exp(-t*20)) * env(n, 0.002, 0.35)
def saw(f, n, det=0.0):
    t = np.arange(n) / SR; ph = (f * (1 + det) * t) % 1.0; return 2 * ph - 1
def pad(f, n):
    s = saw(f, n, -0.004) + saw(f, n, 0.004) + 0.5 * saw(f / 2, n)
    return lp(s, 900) * env(n, 0.8, 99, 1.0, 0.8) * 0.25
def softsq(f, n):
    t = np.arange(n) / SR; s = np.tanh(3 * np.sin(2*np.pi*f*t))
    return lp(s, 2500) * env(n, 0.01, 0.4, 0.3, 0.1) * 0.35
def bass(f, n):
    t = np.arange(n) / SR; s = np.tanh(1.5 * np.sin(2*np.pi*f*t))
    return s * env(n, 0.005, 0.5, 0.5, 0.06)
def kick(n=8000):
    t = np.arange(n) / SR; f = 40 + 90 * np.exp(-t * 30)
    return np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-t * 9)
def snare(n=7000):
    t = np.arange(n) / SR; return (hp(np.random.uniform(-1,1,n), 1500) * 0.8 + 0.3*np.sin(2*np.pi*190*t)) * np.exp(-t * 22)
def clap(n=6000):
    t = np.arange(n) / SR; e = np.exp(-t*30) + 0.6*np.exp(-np.abs(t-0.012)*400)
    return hp(np.random.uniform(-1,1,n), 900) * e
def hat(n=2500):
    t = np.arange(n) / SR; return hp(np.random.uniform(-1,1,n), 7000) * np.exp(-t * 60)
def shaker(n=3500):
    t = np.arange(n) / SR; return hp(np.random.uniform(-1,1,n), 5000) * np.sin(np.pi * t / t[-1]) * 0.6
def rim(n=1500):
    t = np.arange(n) / SR; return np.sin(2*np.pi*1700*t) * np.exp(-t*80)
INSTR = dict(pluck=pluck, bell=bell, keys=keys, marimba=marimba, softsq=softsq)
DRUMS = {  # 16-step patterns per bar
 "none": {},
 "lofi": {"kick":"x.....x...x.....","snare":"....x.......x...","hat":"x.x.x.x.x.x.x.x."},
 "four": {"kick":"x...x...x...x...","clap":"....x.......x...","hat":"..x...x...x...x."},
 "shake": {"shaker":"x.xxx.xxx.xxx.xx","kick":"x.......x......."},
 "rimpop": {"kick":"x.....x.x.......","rim":"..x..x....x..x..","hat":"xxxxxxxxxxxxxxxx"},
 "half": {"kick":"x...............","snare":"........x.......","hat":"x...x...x...x..."},
 "drive": {"kick":"x.x.x.x.x.x.x.x.","snare":"....x.......x...","hat":"xxxxxxxxxxxxxxxx"},
}
DFN = dict(kick=kick, snare=snare, clap=clap, hat=hat, shaker=shaker, rim=rim)
DVOL = dict(kick=0.9, snare=0.35, clap=0.35, hat=0.12, shaker=0.12, rim=0.18)

def song(dur, bpm, key, scale, prog, lead, arp, drums, padon=True, bassline="root", seed=0, swing=0.0):
    np.random.seed(seed)
    n = int(dur * SR); mix = np.zeros(n + SR * 3)
    step = 60 / bpm / 4; bar = step * 16
    root = 48 + NOTE[key]; sc = SCALES[scale]
    def deg(d, octv=0):
        o, i = divmod(d, len(sc)); return root + sc[i] + 12 * (o + octv)
    def add(sig, t0, vol):
        i = int(t0 * SR); m = min(len(sig), len(mix) - i)
        if m > 0: mix[i:i+m] += sig[:m] * vol
    nb = int(np.ceil(dur / bar))
    for b in range(nb):
        chord_deg = prog[b % len(prog)]; t0 = b * bar
        chord = [deg(chord_deg), deg(chord_deg + 2), deg(chord_deg + 4)]
        if padon:
            for m in chord: add(pad(hz(m + 12), int(bar * SR)), t0, 0.22)
        # bass
        if bassline == "root":
            for s in (0, 8): add(bass(hz(chord[0] - 12), int(step * 7 * SR)), t0 + s * step, 0.35)
        elif bassline == "walk":
            for k, s in enumerate((0, 4, 8, 12)): add(bass(hz([chord[0], chord[1], chord[2], chord[1]][k] - 12), int(step * 3.5 * SR)), t0 + s * step, 0.32)
        elif bassline == "pulse":
            for s in range(0, 16, 2): add(bass(hz(chord[0] - 12), int(step * 1.6 * SR)), t0 + s * step, 0.28)
        # arpeggio / lead
        fn = INSTR[lead]
        for s, d in enumerate(arp):
            if d is None: continue
            sw = swing * step if s % 2 else 0
            m = deg(chord_deg + d, 1)
            add(fn(hz(m), int(min(1.5, step * 6) * SR)), t0 + s * step + sw, 0.22)
        for name, pat in DRUMS[drums].items():
            for s, c in enumerate(pat):
                if c == "x": add(DFN[name](), t0 + s * step + (swing * step if s % 2 else 0), DVOL[name])
    mix = mix[:n]
    mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.85
    fi, fo = int(0.6 * SR), int(2.0 * SR)
    mix[:fi] *= np.linspace(0, 1, fi); mix[-fo:] *= np.linspace(1, 0, fo)
    st = np.stack([mix, np.roll(mix, 300) * 0.96], 1)  # light stereo width
    return (st * 32767).astype(np.int16)

_ = None
TRACKS = {  # id: kwargs (duration added by caller)
 "RE01": dict(bpm=118, key="D", scale="major", prog=[0,4,5,3], lead="marimba", arp=[0,2,4,2,7,4,2,4,0,2,4,2,7,4,2,4], drums="shake", bassline="root", seed=1),
 "RE02": dict(bpm=92, key="F", scale="major", prog=[0,5,3,4], lead="keys", arp=[0,_,4,_,2,_,4,_,0,_,4,_,2,_,7,_], drums="half", bassline="root", seed=2),
 "RE03": dict(bpm=104, key="A", scale="mixo", prog=[0,6,3,0], lead="pluck", arp=[0,_,2,4,_,2,0,_,4,_,2,4,_,7,4,_], drums="lofi", bassline="walk", seed=3, swing=0.12),
 "RE04": dict(bpm=84, key="E", scale="major", prog=[0,3,5,4], lead="bell", arp=[0,_,_,4,_,_,7,_,_,4,_,_,2,_,_,_], drums="none", bassline="root", seed=4),
 "RE05": dict(bpm=124, key="G", scale="major", prog=[0,0,3,4], lead="softsq", arp=[0,4,7,4,0,4,7,4,2,5,7,5,2,5,7,5], drums="four", bassline="pulse", seed=5),
 "AS01": dict(bpm=96, key="C", scale="dorian", prog=[0,3,0,4], lead="keys", arp=[0,2,4,_,0,2,4,_,1,3,5,_,1,3,5,_], drums="rimpop", bassline="walk", seed=6),
 "AS02": dict(bpm=112, key="B", scale="minor", prog=[0,5,2,6], lead="pluck", arp=[0,4,2,4,0,4,2,4,0,4,2,4,0,4,2,4], drums="drive", bassline="pulse", seed=7),
 "AS03": dict(bpm=88, key="G#", scale="major", prog=[0,4,5,3], lead="marimba", arp=[0,_,2,_,4,_,2,_,0,_,2,_,4,_,7,_], drums="lofi", bassline="root", seed=8, swing=0.18),
 "AS04": dict(bpm=76, key="D#", scale="major", prog=[0,5,3,4], lead="keys", arp=[0,_,_,_,4,_,_,_,2,_,_,_,4,_,_,_], drums="none", bassline="root", seed=9),
 "AS05": dict(bpm=100, key="F#", scale="penta", prog=[0,2,4,1], lead="bell", arp=[0,1,2,_,3,2,1,_,0,1,2,_,4,3,2,_], drums="shake", bassline="walk", seed=10),
 "IT01": dict(bpm=128, key="A", scale="minor", prog=[0,5,2,6], lead="softsq", arp=[0,2,4,7,4,2,0,2,4,7,4,2,0,2,4,7], drums="four", bassline="pulse", seed=11),
 "IT02": dict(bpm=98, key="C#", scale="minor", prog=[0,5,3,4], lead="bell", arp=[0,_,4,_,7,_,4,_,0,_,4,_,9,_,7,_], drums="half", bassline="root", seed=12),
 "IT03": dict(bpm=90, key="E", scale="minor", prog=[0,0,5,6], lead="pluck", arp=[0,_,_,2,_,_,4,_,0,_,_,2,_,_,4,7], drums="rimpop", bassline="root", seed=13),
 "IT04": dict(bpm=120, key="F", scale="mixo", prog=[0,6,3,4], lead="marimba", arp=[0,4,2,4,7,4,2,4,0,4,2,4,7,9,7,4], drums="drive", bassline="walk", seed=14),
 "IT05": dict(bpm=108, key="D", scale="minor", prog=[0,6,5,4], lead="softsq", arp=[0,_,0,_,4,_,3,_,0,_,0,_,6,_,4,_], drums="lofi", bassline="pulse", seed=15),
}

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    durs = dict(a.split("=") for a in sys.argv[2:])  # id=seconds
    for k, kw in TRACKS.items():
        d = float(durs.get(k, 26))
        wavfile.write(os.path.join(out, k + ".wav"), SR, song(d + 0.5, **kw))
        print("track", k, flush=True)
