"""Terapkan detektor kausal (D=5 dB, terkunci dari uji 2024) pada deret sel 2025-2026 di webgis/sel.json. Eksplorasi, tidak tervalidasi."""
import os, sys, json, collections
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from deteksi_kausal import event_kausal
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(B, "webgis", "sel.json")
Dj = json.load(open(P)); m = Dj["meta"]; S = Dj["sel"]
tg = np.array(m["tgl"], dtype="datetime64[D]"); t = (tg - tg.min()).astype(int)
hari_ini = np.datetime64(m["hari_ini"])
D_PILIH = float(sys.argv[1]) if len(sys.argv) > 1 else 5.0
def kelas(h):
    if h is None: return 0
    return 1 if h <= 40 else 2 if h <= 64 else 3 if h <= 96 else 4 if h <= 130 else 5
bulan = collections.Counter(); n_ev = []; ringkas = collections.Counter(); pulih = 0
for key, rec in S.items():
    y = np.array([np.nan if v is None else v / 100.0 for v in rec["seri"]])
    ev, tt = event_kausal(t, y, D_PILIH)
    tgl_ev = [tg.min() + int(tt[i]) for i in ev]
    n_ev.append(len(ev))
    for d in tgl_ev: bulan[str(d)[:7]] += 1
    rec["k_retro"] = rec.get("k", 0)
    if tgl_ev:
        last = tgl_ev[-1]; h = int((hari_ini - last).astype(int))
        rec["ev"] = str(last); rec["evh"] = h; rec["nev"] = len(ev)
        rec["k"] = kelas(h)
    else:
        rec.pop("ev", None); rec.pop("evh", None); rec["nev"] = 0; rec["k"] = 0
    ringkas[rec["k"]] += 1
m["ringkas"] = {str(k): int(ringkas.get(k, 0)) for k in range(6)}
m["detektor"] = {"jenis": "kausal", "D": D_PILIH, "W": 36, "R": 3}
json.dump(Dj, open(P, "w"), separators=(",", ":"))
print("kelas (kausal):", dict(sorted(ringkas.items())))
print("event per sel pada ~14,5 bulan: rata-rata", round(float(np.mean(n_ev)), 2), "| distribusi 0/1/2/3+:", [int(np.sum(np.array(n_ev) == k)) for k in (0, 1, 2)], int(np.sum(np.array(n_ev) >= 3)))
print("jumlah event per bulan (semua sel):")
for b in sorted(bulan): print(" ", b, bulan[b])
