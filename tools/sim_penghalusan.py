"""Simulasi sintetis (BUKAN data nyata): seberapa jauh penghalusan menggeser tanggal minimum (proksi tanam) dan puncak EVI padi.

Kurva sebenarnya (hari setelah tanam, HST): EVI dasar 0,12 saat penggenangan, naik ke 0,72 pada HST 65, turun ke 0,25 pada HST 105.
Pengamatan: tiap 5 hari (Sentinel-2), sebagian hilang acak (awan), noise galat 0,03, bias negatif tambahan (awan tipis) pada sebagian titik.
Metode: interpolasi linear (tanpa penghalusan), Savitzky-Golay (jendela 5 dan 9 titik, orde 2), Whittaker (lambda 1, 10, 100, berbobot).
Hasil: median dan persentil 90 galat absolut tanggal minimum dan puncak (hari), per fraksi data hilang.
Pemakaian: python -I sim_penghalusan.py
"""
import numpy as np
from scipy.signal import savgol_filter

rng = np.random.default_rng(42)
P0 = 40  # hari tanam sebenarnya pada sumbu waktu (ada fase bera sebelum tanam)
T = np.arange(0, 41 + 121)  # hari 0..161


def kurva(t):
    # bera 0,28 -> penggenangan (minimum 0,12 pada P0) -> puncak 0,72 pada P0+65 -> 0,25 pada P0+105; kosinus (halus)
    y = np.empty_like(t, dtype=float)
    a = t < P0
    y[a] = 0.12 + (0.28 - 0.12) * (1 + np.cos(np.pi * np.clip(t[a] / P0, 0, 1))) / 2 * 0 + 0.12 * 0
    # turun dari 0,28 (hari 0) ke 0,12 (P0) secara halus
    y[a] = 0.28 - (0.28 - 0.12) * (1 - np.cos(np.pi * t[a] / P0)) / 2
    b = (t >= P0) & (t <= P0 + 65)
    y[b] = 0.12 + (0.72 - 0.12) * (1 - np.cos(np.pi * (t[b] - P0) / 65)) / 2
    c = (t > P0 + 65) & (t <= P0 + 105)
    y[c] = 0.72 - (0.72 - 0.25) * (1 - np.cos(np.pi * (t[c] - P0 - 65) / 40)) / 2
    y[t > P0 + 105] = 0.25
    return y


TRUE = kurva(T)
T_MIN = P0            # tanggal minimum benar
T_MAX = P0 + 65       # puncak benar
JMIN = (10, 75)       # jendela pencarian minimum (tidak di tepi)


def whittaker(y, w, lam):
    n = len(y)
    D = np.diff(np.eye(n), 2, axis=0)
    A = np.diag(w) + lam * D.T @ D
    return np.linalg.solve(A, w * y)


def jalankan(frac_hilang, n=400):
    hasil = {k: ([], []) for k in ("linear", "SG5", "SG9", "W1", "W10", "W100")}
    for _ in range(n):
        offset = rng.integers(0, 5)
        idx = np.arange(offset, len(T), 5)
        ada = rng.random(len(idx)) > frac_hilang
        if ada.sum() < 5:
            continue
        ti = idx[ada]
        y = TRUE[ti] + rng.normal(0, 0.03, len(ti))
        tipis = rng.random(len(ti)) < 0.25
        y[tipis] -= rng.uniform(0.03, 0.12, tipis.sum())  # bias negatif awan tipis
        # grid 5 harian untuk SG; harian untuk linear dan Whittaker
        yl = np.interp(T, ti, y)
        cand = {"linear": yl}
        g5 = np.arange(0, len(T), 5)
        y5 = np.interp(g5, ti, y)
        for nama, w in (("SG5", 5), ("SG9", 9)):
            s = savgol_filter(y5, w, 2)
            cand[nama] = np.interp(T, g5, s)
        wd = np.zeros(len(T)); wd[ti] = 1.0
        yd = np.zeros(len(T)); yd[ti] = y
        for nama, lam in (("W1", 1), ("W10", 10), ("W100", 100)):
            cand[nama] = whittaker(yd, wd, lam * 25)  # lambda dalam satuan grid harian
        for k, v in cand.items():
            hasil[k][0].append(abs(int(T[JMIN[0] + np.argmin(v[JMIN[0]:JMIN[1]])]) - T_MIN))
            hasil[k][1].append(abs(int(T[np.argmax(v)]) - T_MAX))
    return hasil


print("Galat absolut tanggal (hari): median / persentil-90")
print("fraksi_hilang metode   minimum(tanam)   puncak")
for fh in (0.2, 0.5, 0.7, 0.85):
    h = jalankan(fh)
    for k, (mn, mx) in h.items():
        print(f"{fh:13.2f} {k:8s} {np.median(mn):6.1f} / {np.percentile(mn, 90):5.1f}   {np.median(mx):6.1f} / {np.percentile(mx, 90):5.1f}")
    print()
