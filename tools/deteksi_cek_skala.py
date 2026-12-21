import os
import json, numpy as np
D = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "webgis", "sel.json"))); S = D["sel"]
rng, f, nev = [], [], []
for rec in S.values():
    y = np.array([np.nan if v is None else v/100 for v in rec["seri"]])
    if np.isfinite(y).sum() < 20: continue
    rng.append(np.nanpercentile(y, 95) - np.nanpercentile(y, 5)); f.append(rec["f"]); nev.append(rec["nev"])
rng, f, nev = map(np.array, (rng, f, nev))
print("rentang p5-p95 VH relatif per sel 200 m: median %.2f dB (piksel 3x3 pada 2024: 8.35 dB)" % np.median(rng))
for lo, hi in ((0, 70), (70, 90), (90, 101)):
    m = (f >= lo) & (f < hi)
    print(f"fraksi padi {lo}-{hi}%: n={m.sum()}, rentang median {np.median(rng[m]):.2f} dB, %sel dgn >=1 event {100*np.mean(nev[m]>0):.0f}%")
for q in (10, 25, 50, 75, 90): print("persentil rentang", q, round(float(np.percentile(rng, q)), 2))
