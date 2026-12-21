"""Pendeteksi penggenangan/pengolahan KAUSAL (eksplorasi, BUKAN validasi): pada hari t hanya memakai pengamatan <= t.

Aturan (ditetapkan sebelum melihat hasil):
  1. VH relatif per orbit (dB), dihaluskan dengan median 3 pengamatan TERAKHIR (kausal).
  2. Acuan = maksimum VH halus dalam W hari sebelum t (W=36).
  3. EVENT bila acuan - VH halus(t) >= D dB.  D dipilih dari {3,4,5,6,8}: yang terkecil dengan laju
     piksel-dengan-event pada kontrol non-padi <= 10% per tahun (aturan dikunci sebelum angka dilihat).
  4. Setelah event, tidak ada event baru sampai VH halus naik >= R=3 dB dari minimum sejak event ("pemulihan").
Keluaran: daftar tanggal event per piksel.
Catatan: normalisasi per-orbit memakai median seluruh deret (sedikit tidak kausal); dalam operasi nyata dipakai median jendela berjalan.
"""
import numpy as np

W_HARI = 36
R_PULIH = 3.0


def event_kausal(t, y, D, W=W_HARI, R=R_PULIH):
    """t: hari (int, naik), y: VH relatif dB (NaN diperbolehkan). Kembalikan list indeks event (indeks ke t)."""
    ok = np.isfinite(y)
    t = t[ok]; y = y[ok]
    n = len(y)
    if n < 6:
        return [], t
    ys = np.array([np.median(y[max(0, i - 2):i + 1]) for i in range(n)])  # kausal: 3 pengamatan terakhir
    ev = []
    armed = True
    minpost = np.inf
    for i in range(3, n):
        if armed:
            m = (t >= t[i] - W) & (np.arange(n) < i)
            if m.sum() < 2:
                continue
            ref = ys[m].max()
            if ref - ys[i] >= D:
                ev.append(i)
                armed = False
                minpost = ys[i]
        else:
            minpost = min(minpost, ys[i])
            if ys[i] - minpost >= R:
                armed = True
    return ev, t
