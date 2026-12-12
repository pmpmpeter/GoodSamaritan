"""Original synthesized tracks for batch 2 (one distinct track per reel).
python3 music3.py OUTDIR id=seconds ..."""
import sys, os
from scipy.io import wavfile
import music as M
_ = None
TRACKS = {
 "GS01": dict(bpm=86, key="F", scale="major", prog=[0,3,4,0], lead="keys", arp=[0,_,4,_,2,_,4,_,0,_,4,_,7,_,4,_], drums="lofi", bassline="root", seed=21, swing=0.15),
 "GS02": dict(bpm=94, key="D", scale="major", prog=[0,5,3,4], lead="bell", arp=[0,2,4,_,2,4,7,_,0,2,4,_,4,2,0,_], drums="rimpop", bassline="walk", seed=22),
 "GS03": dict(bpm=102, key="E", scale="dorian", prog=[0,3,0,6], lead="pluck", arp=[0,_,3,_,4,_,3,_,0,_,3,_,6,_,4,_], drums="shake", bassline="root", seed=23),
 "GS04": dict(bpm=116, key="A", scale="major", prog=[0,4,5,3], lead="marimba", arp=[0,4,2,7,0,4,2,7,1,5,3,7,1,5,3,7], drums="drive", bassline="pulse", seed=24),
 "GS05": dict(bpm=80, key="C", scale="major", prog=[0,5,3,4], lead="keys", arp=[0,_,_,4,_,_,2,_,0,_,_,4,_,_,7,_], drums="none", bassline="root", seed=25),
 "RE06": dict(bpm=110, key="G", scale="mixo", prog=[0,6,3,0], lead="softsq", arp=[0,2,4,2,0,2,4,2,6,4,2,4,6,4,2,4], drums="four", bassline="pulse", seed=26),
 "RE07": dict(bpm=122, key="B", scale="major", prog=[0,4,5,3], lead="pluck", arp=[0,4,7,4,2,4,7,4,0,4,7,4,5,4,2,4], drums="shake", bassline="walk", seed=27),
 "RE08": dict(bpm=126, key="F#", scale="minor", prog=[0,5,6,4], lead="softsq", arp=[0,_,4,7,_,4,0,_,2,_,5,7,_,5,2,_], drums="drive", bassline="pulse", seed=28),
 "RE09": dict(bpm=98, key="D#", scale="penta", prog=[0,2,1,4], lead="marimba", arp=[0,1,2,3,_,2,1,_,0,1,2,4,_,3,2,_], drums="half", bassline="root", seed=29),
 "RE10": dict(bpm=78, key="G#", scale="major", prog=[0,3,5,4], lead="bell", arp=[0,_,_,_,2,_,_,_,4,_,_,_,2,_,_,_], drums="none", bassline="root", seed=30),
 "RE11": dict(bpm=90, key="C#", scale="mixo", prog=[0,3,6,0], lead="keys", arp=[0,_,2,4,_,2,0,_,3,_,5,7,_,5,3,_], drums="lofi", bassline="walk", seed=31, swing=0.1),
 "RE12": dict(bpm=120, key="E", scale="major", prog=[0,5,3,4], lead="marimba", arp=[0,2,4,7,4,2,0,2,4,7,9,7,4,2,0,2], drums="four", bassline="pulse", seed=32),
 "RE13": dict(bpm=106, key="A#", scale="major", prog=[0,4,3,4], lead="pluck", arp=[0,_,4,_,7,_,9,_,7,_,4,_,2,_,4,_], drums="rimpop", bassline="root", seed=33),
 "AS06": dict(bpm=114, key="C", scale="minor", prog=[0,5,6,4], lead="pluck", arp=[0,2,0,4,0,2,0,4,0,2,0,5,0,2,0,5], drums="drive", bassline="pulse", seed=34),
 "AS07": dict(bpm=100, key="G", scale="dorian", prog=[0,3,4,0], lead="softsq", arp=[0,_,2,_,4,_,6,_,4,_,2,_,0,_,2,_], drums="half", bassline="walk", seed=35),
 "AS08": dict(bpm=92, key="A", scale="major", prog=[0,3,4,5], lead="keys", arp=[0,4,_,2,4,_,0,4,_,2,4,_,7,4,_,2], drums="shake", bassline="root", seed=36),
 "AS09": dict(bpm=130, key="D", scale="minor", prog=[0,6,5,6], lead="softsq", arp=[0,2,4,2,0,2,4,2,0,2,4,2,7,4,2,4], drums="four", bassline="pulse", seed=37),
 "AS10": dict(bpm=84, key="F", scale="mixo", prog=[0,6,3,4], lead="bell", arp=[0,_,_,2,_,_,4,_,_,6,_,_,4,_,_,_], drums="lofi", bassline="root", seed=38, swing=0.14),
 "IT06": dict(bpm=118, key="E", scale="minor", prog=[0,2,5,4], lead="marimba", arp=[0,4,7,4,0,4,7,4,2,5,7,5,2,5,9,5], drums="drive", bassline="walk", seed=39),
 "IT07": dict(bpm=124, key="C", scale="mixo", prog=[0,6,3,4], lead="pluck", arp=[0,_,0,4,_,4,7,_,0,_,0,4,_,4,9,_], drums="four", bassline="pulse", seed=40),
 "IT08": dict(bpm=96, key="B", scale="major", prog=[0,5,3,4], lead="keys", arp=[0,2,4,_,4,2,0,_,0,2,4,_,7,4,2,_], drums="rimpop", bassline="root", seed=41),
 "IT09": dict(bpm=108, key="G", scale="major", prog=[0,4,5,3], lead="bell", arp=[0,_,4,_,2,_,4,_,7,_,4,_,2,_,4,_], drums="shake", bassline="walk", seed=42),
 "IT10": dict(bpm=112, key="F#", scale="minor", prog=[0,6,5,4], lead="softsq", arp=[0,_,0,_,3,_,4,_,0,_,0,_,6,_,4,_], drums="half", bassline="pulse", seed=43),
}
if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    durs = dict(a.split("=") for a in sys.argv[2:])
    for k, kw in TRACKS.items():
        wavfile.write(os.path.join(out, k + ".wav"), M.SR, M.song(float(durs.get(k, 26)) + 0.5, **kw))
        print("track", k, flush=True)
