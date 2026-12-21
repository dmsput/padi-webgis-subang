"""Analisis eksplorasi deret VH 2024 (BUKAN validasi): kerapatan sampel gabungan orbit, rentang dinamis, dan jumlah minimum (siklus) per tahun,
padi (masker SEA-Rice sementara) vs kontrol hutan dan permukiman. Ambang prominensi 2, 3, 4 dB ditetapkan sebelum melihat hasil.
"""
import os
import numpy as np
from scipy.signal import find_peaks

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = np.load(os.path.join(BASE, "data_sementara", "vh_2024.npz"), allow_pickle=True)
tgl, orb, M, label, blok = d["tgl"], d["orb"], d["M"], d["label"], d["blok"]
t = np.array([np.datetime64(x) for x in tgl]).astype("datetime64[D]").astype(int)  # hari
t = t - t.min()
DB = 10 * np.log10(M)
print("item:", len(t), "| orbit:", {o: int((orb == o).sum()) for o in sorted(set(orb))})
print("piksel:", {j: int((label == j).sum()) for j in sorted(set(label))})

# 1. offset orbit mentah pada kontrol hutan
print("\n[1] median VH (dB) per orbit pada kontrol hutan dan permukiman (offset geometri antar-orbit):")
for j in ("hutan", "kota"):
    row = {}
    for o in sorted(set(orb)):
        v = DB[orb == o][:, label == j]
        row[o] = round(float(np.nanmedian(v)), 2) if np.isfinite(v).any() else None
    print(" ", j, row)

# normalisasi: kurangi median per (piksel, orbit)
REL = np.full_like(DB, np.nan)
for o in sorted(set(orb)):
    idx = np.where(orb == o)[0]
    med = np.nanmedian(DB[idx], axis=0)
    REL[idx] = DB[idx] - med


def deret(j, rel=REL):
    return rel[:, j]


def gap_stat(valid_t):
    if len(valid_t) < 2:
        return np.nan, np.nan, np.nan
    g = np.diff(valid_t)
    return np.median(g), np.percentile(g, 90), g.max()


# 2. kerapatan sampel
print("\n[2] jarak antar pengamatan (hari) per piksel: median / p90 / maks, dirata-ratakan antar piksel")
for j in ("padi", "hutan", "kota"):
    idx = np.where(label == j)[0]
    comb, one = [], []
    for p in idx:
        v = np.isfinite(REL[:, p])
        if v.sum() < 10:
            continue
        comb.append(gap_stat(t[v]))
        best = max(set(orb), key=lambda o: np.isfinite(REL[orb == o][:, p]).sum())
        vv = np.isfinite(REL[:, p]) & (orb == best)
        one.append(gap_stat(t[vv]))
    comb = np.nanmean(np.array(comb), axis=0); one = np.nanmean(np.array(one), axis=0)
    print(f"  {j}: gabungan {comb[0]:.1f} / {comb[1]:.1f} / {comb[2]:.1f} | satu orbit terbaik {one[0]:.1f} / {one[1]:.1f} / {one[2]:.1f}")

# 3. rentang dinamis
print("\n[3] rentang p5-p95 VH relatif (dB), median antar piksel")
for j in ("padi", "hutan", "kota"):
    idx = np.where(label == j)[0]
    rg = [np.nanpercentile(REL[:, p], 95) - np.nanpercentile(REL[:, p], 5) for p in idx if np.isfinite(REL[:, p]).sum() >= 10]
    print(f"  {j}: {np.median(rg):.2f} dB (n={len(rg)})")

# 4. minimum (siklus) per tahun
GRID = np.arange(t.min(), t.max() + 1, 6)


def interp_grid(p, mask):
    v = np.isfinite(REL[:, p]) & mask
    if v.sum() < 10:
        return None
    # median bergulir 3 pengamatan
    x = t[v]; y = REL[v, p]
    ys = y.copy()
    for i in range(len(y)):
        ys[i] = np.median(y[max(0, i - 1):i + 2])
    return np.interp(GRID, x, ys)


def hitung_minimum(g, prom):
    pk, pr = find_peaks(-g, prominence=prom, distance=8)  # jarak >= 48 hari
    return pk


print("\n[4] jumlah minimum per tahun (prominensi 2/3/4 dB; deret gabungan orbit, rolling-median 3, grid 6 hari)")
print("   jenis | prom | % piksel dengan 0 / 1 / 2 / >=3 minimum | rata-rata")
hasil_gab = {}
for j in ("padi", "hutan", "kota"):
    idx = np.where(label == j)[0]
    gs = [(p, interp_grid(p, np.ones(len(t), bool))) for p in idx]
    gs = [(p, g) for p, g in gs if g is not None]
    hasil_gab[j] = gs
    for prom in (2, 3, 4):
        n = np.array([len(hitung_minimum(g, prom)) for _, g in gs])
        f = [np.mean(n == 0), np.mean(n == 1), np.mean(n == 2), np.mean(n >= 3)]
        print(f"   {j:6s}| {prom} dB | " + " / ".join(f"{100*x:4.0f}%" for x in f) + f" | {n.mean():.2f} (n={len(n)})")

print("\n[5] sama, tetapi hanya satu orbit (orbit dengan pengamatan terbanyak per piksel), prominensi 3 dB")
for j in ("padi", "hutan", "kota"):
    idx = np.where(label == j)[0]
    n = []
    for p in idx:
        best = max(set(orb), key=lambda o: np.isfinite(REL[orb == o][:, p]).sum())
        g = interp_grid(p, orb == best)
        if g is not None:
            n.append(len(hitung_minimum(g, 3)))
    n = np.array(n)
    f = [np.mean(n == 0), np.mean(n == 1), np.mean(n == 2), np.mean(n >= 3)]
    print(f"   {j:6s}| " + " / ".join(f"{100*x:4.0f}%" for x in f) + f" | {n.mean():.2f} (n={len(n)})")

# 6. keseragaman tanggal minimum dalam blok padi
print("\n[6] blok padi: tanggal minimum (hari ke-n sejak awal Jan 2024), prominensi 3 dB; median dan IQR antar piksel, urut minimum ke-1 dan ke-2")
base = np.datetime64("2024-01-01")
for b in sorted(set(blok[label == "padi"])):
    idx = np.where((label == "padi") & (blok == b))[0]
    m1, m2, cnt = [], [], 0
    for p in idx:
        g = interp_grid(p, np.ones(len(t), bool))
        if g is None:
            continue
        pk = hitung_minimum(g, 3)
        cnt += 1
        if len(pk) >= 1: m1.append(GRID[pk[0]] + (t.min() * 0))
        if len(pk) >= 2: m2.append(GRID[pk[1]])
    def st(x):
        if len(x) < 5:
            return "n<5"
        q = np.percentile(x, [25, 50, 75])
        return f"med {q[1]:.0f} (IQR {q[0]:.0f}-{q[2]:.0f}), n={len(x)}"
    print(f"   blok {b}: piksel {cnt} | min-1: {st(m1)} | min-2: {st(m2)}")
