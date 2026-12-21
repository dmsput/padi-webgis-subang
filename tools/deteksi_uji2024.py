"""Uji detektor kausal pada data eksplorasi 2024 (data_sementara/vh_2024.npz): laju palsu pada kontrol, jumlah event pada padi, dan kecocokan dengan minimum retrospektif (BUKAN kebenaran lapangan)."""
import os, sys
import numpy as np
from scipy.signal import find_peaks
sys.path.insert(0, os.path.dirname(__file__))
from deteksi_kausal import event_kausal

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = np.load(os.path.join(BASE, "data_sementara", "vh_2024.npz"), allow_pickle=True)
tgl, orb, M, label = d["tgl"], d["orb"], d["M"], d["label"]
t = np.array([np.datetime64(x) for x in tgl]).astype("datetime64[D]").astype(int); t0 = t.min(); t = t - t0
DB = 10 * np.log10(M)
REL = np.full_like(DB, np.nan)
for o in sorted(set(orb)):
    i = np.where(orb == o)[0]
    with np.errstate(all="ignore"):
        REL[i] = DB[i] - np.nanmedian(DB[i], axis=0)
tahun = (t.max() - t.min()) / 365.0

# minimum retrospektif (prominensi 3 dB; sama dengan vh_analisis.py) sebagai pembanding kecocokan
GRID = np.arange(t.min(), t.max() + 1, 6)
def retro(p):
    v = np.isfinite(REL[:, p])
    if v.sum() < 10: return []
    x = t[v]; y = REL[v, p]
    ys = np.array([np.median(y[max(0, i - 1):i + 2]) for i in range(len(y))])
    g = np.interp(GRID, x, ys)
    pk, _ = find_peaks(-g, prominence=3, distance=8)
    return [int(GRID[q]) for q in pk]

print(f"periode {tahun:.2f} tahun, {len(t)} pengamatan")
print("\nD | jenis | % piksel dengan >=1 event | event per piksel-tahun | n")
res = {}
for D in (3, 4, 5, 6, 8):
    for j in ("hutan", "kota", "padi"):
        idx = np.where(label == j)[0]
        ne = []
        for p in idx:
            ev, tt = event_kausal(t, REL[:, p], D)
            ne.append(len(ev))
        ne = np.array(ne)
        res[(D, j)] = ne
        print(f"{D} | {j:5s} | {100*np.mean(ne>0):5.1f}% | {ne.mean()/tahun:.2f} | {len(ne)}")

# aturan terkunci: D terkecil dengan laju piksel-berevent pada kontrol (hutan DAN kota) <= 10%
pilih = None
for D in (3, 4, 5, 6, 8):
    if all(np.mean(res[(D, j)] > 0) <= 0.10 for j in ("hutan", "kota")):
        pilih = D; break
print("\nD terpilih menurut aturan (kontrol <=10%):", pilih)
if pilih is None:
    sys.exit()

# latensi dan kecocokan pada padi
D = pilih
lat, cocok_ev, tot_ev, tot_min, dapat_min = [], 0, 0, 0, 0
for p in np.where(label == "padi")[0]:
    ev, tt = event_kausal(t, REL[:, p], D)
    tev = [int(tt[i]) for i in ev]
    rm = retro(p)
    tot_ev += len(tev); tot_min += len(rm)
    for m_ in rm:
        c = [e - m_ for e in tev if -60 <= e - m_ <= 30]
        if c:
            dapat_min += 1; lat.append(min(c, key=abs))
    for e in tev:
        if any(-60 <= e - m_ <= 30 for m_ in rm): cocok_ev += 1
lat = np.array(lat)
print(f"\nPadi (D={D}): event total {tot_ev}, minimum retrospektif {tot_min}")
print(f"minimum retrospektif yang punya event kausal dalam [-60,+30] hari: {100*dapat_min/max(tot_min,1):.0f}%")
print(f"event kausal yang cocok dengan minimum retrospektif: {100*cocok_ev/max(tot_ev,1):.0f}%")
if len(lat):
    print("selisih (tanggal event - tanggal minimum retrospektif), hari: p10/p25/median/p75/p90 =", np.percentile(lat, [10, 25, 50, 75, 90]).round(0))
    print("fraksi event sebelum minimum (<= -6 hari):", round(float(np.mean(lat <= -6)), 2), "| setelah (>= +6):", round(float(np.mean(lat >= 6)), 2))
