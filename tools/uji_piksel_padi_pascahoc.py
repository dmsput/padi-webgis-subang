"""PASCA-HASIL (eksploratif): setelah kriteria K2/K4 gagal, di jumlah piksel padi berapa metode piksel-padi mulai andal?
Per kelompok jumlah piksel padi pada sel yang BELUM tampil: laju berpenanda dan presisi event vs minimum retrospektif.
Bukan kriteria terkunci; hanya untuk memahami kegagalan dan menentukan langkah berikutnya."""
import os, sys, json
import numpy as np
from scipy.signal import find_peaks
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deteksi_kausal import event_kausal
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = np.load(os.path.join(ROOT, "data_sementara", "uji_piksel_padi.npz"))
tgl, orb, S, C, npd = d["tgl"], d["orb"], d["S"], d["C"], d["n_padi"]
NO, NR, NC = S.shape[0], S.shape[2], S.shape[3]
tg = np.array(tgl, dtype="datetime64[D]"); t = (tg - tg.min()).astype(int)
SJ = json.load(open(os.path.join(ROOT, "webgis", "sel.json")))["sel"]
shown = {int(k) for k, r in SJ.items() if r["f"] >= 90 and r["b"] <= 10 and r["t"] <= 10}
with np.errstate(all="ignore"):
    mean = S[:, 0] / np.maximum(C[:, 0], 1); ok = C[:, 0] >= np.maximum(0.5 * npd[None], 1)
    db = np.where(ok, 10 * np.log10(mean), np.nan); REL = np.full_like(db, np.nan)
    for o in sorted(set(orb)):
        i = np.where(orb == o)[0]; REL[i] = db[i] - np.nanmedian(db[i], axis=0)
GRID = np.arange(t.min(), t.max() + 1, 6)
def retro(y, prom=4):
    v = np.isfinite(y)
    if v.sum() < 15: return []
    x = t[v]; yy = y[v]; ys = np.array([np.median(yy[max(0, i - 1):i + 2]) for i in range(len(yy))])
    g = np.interp(GRID, x, ys); pk, _ = find_peaks(-g, prominence=prom, distance=8)
    return [int(GRID[q]) for q in pk if 2 <= q <= len(GRID) - 3]
rng = np.random.default_rng(9)
print("kelompok px padi | sel baru | % berpenanda | event/sel | presisi vs min.retro | min.retro yg punya event | rentang dinamis median")
for lo, hi in [(60, 120), (120, 180), (180, 240), (240, 300), (300, 360), (360, 401)]:
    ids = [int(p) for p in np.flatnonzero(((npd >= lo) & (npd < hi)).ravel()) if int(p) not in shown]
    n_all = len(ids); ids = [ids[i] for i in rng.permutation(len(ids))[:700]]
    ne = ok_ = nm = got = nb = 0; rg = []
    for p in ids:
        y = REL[:, p // NC, p % NC]
        if np.isfinite(y).sum() < 15: continue
        ev, tt = event_kausal(t, y, 4.0); te = [int(tt[i]) for i in ev]; rm = retro(y)
        nb += len(te) > 0; ne += len(te); nm += len(rm)
        ok_ += sum(any(-60 <= e - r <= 30 for r in rm) for e in te); got += sum(any(-60 <= e - r <= 30 for e in te) for r in rm)
        rg.append(np.nanpercentile(y, 95) - np.nanpercentile(y, 5))
    print(f"  {lo:3d}-{hi-1:3d}        | {n_all:5d}    | {100*nb/len(ids):4.0f}%        | {ne/len(ids):.2f}      | {100*ok_/max(ne,1):4.0f}%                | {100*got/max(nm,1):4.0f}%                    | {np.median(rg):.1f} dB")
