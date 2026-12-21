"""Pada sel padi murni (>=90%), seberapa banyak event kausal (tiap D) berdekatan dengan minimum retrospektif? (bukan kebenaran lapangan)"""
import os, sys, json
import numpy as np
from scipy.signal import find_peaks
sys.path.insert(0, os.path.dirname(__file__))
from deteksi_kausal import event_kausal
Dj = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "webgis", "sel.json"))); S = Dj["sel"]; m = Dj["meta"]
tg = np.array(m["tgl"], dtype="datetime64[D]"); t = (tg - tg.min()).astype(int)
GRID = np.arange(t.min(), t.max() + 1, 6)
sel = [np.array([np.nan if v is None else v / 100.0 for v in r["seri"]]) for r in S.values() if r["f"] >= 90]
rng = np.random.default_rng(3); sel = [sel[i] for i in rng.permutation(len(sel))[:1500]]
def retro(y, prom):
    v = np.isfinite(y)
    if v.sum() < 15: return []
    x = t[v]; yy = y[v]; ys = np.array([np.median(yy[max(0, i - 1):i + 2]) for i in range(len(yy))])
    g = np.interp(GRID, x, ys); pk, _ = find_peaks(-g, prominence=prom, distance=8)
    return [int(GRID[q]) for q in pk if 2 <= q <= len(GRID) - 3]
for prom in (3, 4):
    RM = [retro(y, prom) for y in sel]
    print(f"\nminimum retrospektif prominensi {prom} dB: rata-rata {np.mean([len(r) for r in RM]):.2f} per sel")
    print("D | event/sel | % event dekat minimum [-60,+30] | % minimum yang punya event | median selisih (event-min)")
    for D in (2, 3, 4, 5, 6):
        ne = 0; ok = 0; nm = 0; got = 0; lat = []
        for y, rm in zip(sel, RM):
            ev, tt = event_kausal(t, y, D); te = [int(tt[i]) for i in ev]
            ne += len(te); nm += len(rm)
            for e in te:
                if any(-60 <= e - r <= 30 for r in rm): ok += 1
            for r in rm:
                c = [e - r for e in te if -60 <= e - r <= 30]
                if c: got += 1; lat.append(min(c, key=abs))
        print(f"{D} | {ne/len(sel):.2f} | {100*ok/max(ne,1):.0f}% | {100*got/max(nm,1):.0f}% | {np.median(lat):.0f}")
