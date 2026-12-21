"""Analisis uji rata-rata VH pada piksel padi (EKSPLORASI; bukan validasi lapangan). Masukan: data_sementara/uji_piksel_padi.npz.

KRITERIA PENERIMAAN (ditetapkan SEBELUM melihat angka; metode baru dipakai hanya bila semuanya terpenuhi):
  K1 Kontrol non-padi (hutan: pohon >=95% sel; permukiman: >=50% sel; piksel padi <20%) dengan jumlah piksel setara:
     persen sel kontrol dengan >=1 event palsu selama periode, pada D=4, <= 1% (metode sekarang pada seluruh sel: sekitar 0,2%).
     Syarat minimal piksel padi per sel = 60 bila subset acak 60 piksel lolos; bila hanya 200 yang lolos maka 200; bila keduanya gagal: ditolak.
  K2 Tidak ada pengenceran: laju sel berpenanda pada tiap kelompok jumlah piksel padi (>=syarat minimal) >= 0,8 x laju kelompok >=360 piksel.
  K3 Tidak mundur: pada sel yang kini ditampilkan (f>=90, permukiman/pohon <=10%), >=90% sel yang berpenanda di kedua metode
     punya tanggal penanda terakhir berselisih <=12 hari dengan sel.json.
  K4 Presisi: pada sel BARU (tidak ditampilkan sekarang), >=80% event dekat minimum retrospektif [-60,+30 hari] (sel penuh: 85-88%).
D tetap 4 dB (jika K1 gagal pada D=4 dilaporkan D terkecil {5,6,8} yang lolos sebagai amandemen pasca-hasil).
"""
import os, sys, json
import numpy as np
from scipy.signal import find_peaks
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deteksi_kausal import event_kausal
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = np.load(os.path.join(ROOT, "data_sementara", "uji_piksel_padi.npz"))
tgl, orb, S, C = d["tgl"], d["orb"], d["S"], d["C"]
np_, nc_, nb_, nt_ = d["n_padi"], d["n_crop"], d["n_bgn"], d["n_pohon"]
NO, NR, NC = S.shape[0], S.shape[2], S.shape[3]
tg = np.array(tgl, dtype="datetime64[D]"); t = (tg - tg.min()).astype(int)
print(f"pengamatan {NO} ({tgl[0]}..{tgl[-1]}) | gagal: {list(d['gagal'])} | grid {NR}x{NC}")
Dj = json.load(open(os.path.join(ROOT, "webgis", "sel.json"))); SJ = Dj["sel"]; hari_ini = np.datetime64(Dj["meta"]["hari_ini"])
assert len(Dj["meta"]["tgl"]) == NO, "jumlah pengamatan beda dengan sel.json"


def seri(j, ref, frac=0.5):
    """VH relatif per orbit (dB), (NO,NR,NC). Valid bila piksel valid >= frac * piksel acuan (ref per sel)."""
    with np.errstate(all="ignore"):
        mean = S[:, j] / np.maximum(C[:, j], 1)
        ok = C[:, j] >= np.maximum(frac * ref[None], 1)
        db = np.where(ok, 10 * np.log10(mean), np.nan)
        rel = np.full_like(db, np.nan)
        for o in sorted(set(orb)):
            i = np.where(orb == o)[0]; rel[i] = db[i] - np.nanmedian(db[i], axis=0)
    return rel


def peristiwa(y, D):
    if np.isfinite(y).sum() < 15: return [], None
    ev, tt = event_kausal(t, y, D); return [int(tt[i]) for i in ev], tt


# ---------- K1 kontrol ----------
rng = np.random.default_rng(7)
hutan = np.flatnonzero(((nt_ >= 380) & (np_ < 80)).ravel()); kota = np.flatnonzero(((nb_ >= 200) & (np_ < 80)).ravel())
hutan = rng.permutation(hutan)[:500]; kota = rng.permutation(kota)[:500]
print(f"\nKONTROL: hutan {len(hutan)} sel, permukiman {len(kota)} sel")
ref400 = np.full((NR, NC), 400.0)
REL = {"penuh (400 px)": seri(1, ref400), "acak 200 px": seri(3, np.full((NR, NC), 200.0)), "acak 60 px": seri(2, np.full((NR, NC), 60.0))}
print("Persen sel kontrol dengan >=1 event palsu (periode penuh) / event per sel per tahun")
lolos_k1 = {}
for nama, R in REL.items():
    for kel, ids in (("hutan", hutan), ("permukiman", kota)):
        rows = []
        for D in (3, 4, 5, 6):
            ne = [len(peristiwa(R[:, p // NC, p % NC], D)[0]) for p in ids]
            rows.append(f"D={D}: {100*np.mean(np.array(ne) > 0):.1f}% / {np.mean(ne)/((t.max()-t.min())/365.25):.3f}")
            if D == 4: lolos_k1.setdefault(nama, []).append(100 * np.mean(np.array(ne) > 0))
        print(f"  {nama:15s} {kel:11s} " + " | ".join(rows))
k1 = {n: max(v) <= 1.0 for n, v in lolos_k1.items()}
KMIN = 60 if k1["acak 60 px"] else 200 if k1["acak 200 px"] else None
print("K1 (D=4, <=1%):", {n: ("LOLOS" if v else "GAGAL") for n, v in k1.items()}, "=> syarat minimal piksel padi:", KMIN)
if KMIN is None: sys.exit("K1 gagal pada kedua himpunan: metode ditolak (lihat tabel untuk D lebih besar).")

# ---------- seri piksel padi ----------
REL_A = seri(0, np_.astype(float)); REL_B = seri(1, ref400)
P = np.flatnonzero((np_ >= KMIN).ravel())
print(f"\nsel dengan >= {KMIN} piksel padi: {len(P)} (masker lama f>=50%: {len(SJ)})")
DTHR = 4.0
EA, EB = {}, {}
for p in P:
    r, c = divmod(int(p), NC)
    EA[p] = peristiwa(REL_A[:, r, c], DTHR); EB[p] = peristiwa(REL_B[:, r, c], DTHR)
shown = {int(k) for k, r in SJ.items() if r["f"] >= 90 and r["b"] <= 10 and r["t"] <= 10}
baru = [int(p) for p in P if int(p) not in shown]
print(f"sudah tampil {len(shown)} | sel baru yang tercakup: {len(baru)}")
cropland = set(np.flatnonzero((nc_ >= 200).ravel()).tolist())
print(f"cakupan cropland (WorldCover >=50%): lama {len(shown & cropland)}/{len(cropland)} ({len(shown & cropland)/len(cropland):.0%}) -> baru {len((shown | set(map(int, P))) & cropland)}/{len(cropland)} ({len((shown | set(map(int, P))) & cropland)/len(cropland):.0%})")

# ---------- K2 pengenceran ----------
print("\nK2: laju sel berpenanda per kelompok jumlah piksel padi (metode baru A = piksel padi; B = seluruh sel)")
bins = [(KMIN, 120), (120, 240), (240, 360), (360, 401)]; laju = {}
for lo, hi in bins:
    ids = [int(p) for p in P if lo <= np_.ravel()[p] < hi]
    a_ = np.mean([len(EA[p][0]) > 0 for p in ids]); b_ = np.mean([len(EB[p][0]) > 0 for p in ids])
    rg = lambda R: np.nanmedian([np.nanpercentile(R[:, p // NC, p % NC], 95) - np.nanpercentile(R[:, p // NC, p % NC], 5) for p in ids[:600]])
    laju[(lo, hi)] = a_
    print(f"  {lo:3d}-{hi-1:3d} px: {len(ids):5d} sel | berpenanda A {a_:.0%}, B {b_:.0%} | rentang dinamis median A {rg(REL_A):.1f} dB, B {rg(REL_B):.1f} dB")
ref = laju[(360, 401)]; k2 = all(v >= 0.8 * ref for v in laju.values())
print("K2 (A >= 0,8 x kelompok >=360):", "LOLOS" if k2 else "GAGAL", f"(acuan {ref:.0%})")

# ---------- K3 kesesuaian pada sel yang kini tampil ----------
sel_ids = [p for p in map(int, P) if p in shown]
cocok = tot = 0; sel_ev = 0; selisih = []
for p in sel_ids:
    lama = SJ[str(p)]; ea = EA[p][0]
    if lama.get("ev") and ea:
        tot += 1
        te = (np.datetime64(lama["ev"]) - tg.min()).astype(int)
        dlt = abs(EA[p][1][0] * 0 + ea[-1] - int(te)); selisih.append(dlt); cocok += dlt <= 12
print(f"\nK3: sel tampil yang juga punya >= {KMIN} px padi: {len(sel_ids)} (dari {len(shown)}); keduanya berpenanda: {tot}")
k3 = tot > 0 and cocok / tot >= 0.9
print(f"  tanggal penanda terakhir selisih <=12 hari: {cocok}/{tot} = {cocok/max(tot,1):.0%}; median |selisih| {np.median(selisih):.0f} hari ->", "LOLOS" if k3 else "GAGAL")

# ---------- K4 presisi pada sel baru ----------
GRID = np.arange(t.min(), t.max() + 1, 6)
def retro(y, prom=4):
    v = np.isfinite(y)
    if v.sum() < 15: return []
    x = t[v]; yy = y[v]; ys = np.array([np.median(yy[max(0, i - 1):i + 2]) for i in range(len(yy))])
    g = np.interp(GRID, x, ys); pk, _ = find_peaks(-g, prominence=prom, distance=8)
    return [int(GRID[q]) for q in pk if 2 <= q <= len(GRID) - 3]
samp = [baru[i] for i in np.random.default_rng(5).permutation(len(baru))[:1500]]
ne = ok = nm = got = 0
for p in samp:
    y = REL_A[:, p // NC, p % NC]; te = EA[p][0]; rm = retro(y)
    ne += len(te); nm += len(rm)
    ok += sum(any(-60 <= e - r <= 30 for r in rm) for e in te)
    got += sum(any(-60 <= e - r <= 30 for e in te) for r in rm)
pres = ok / max(ne, 1); k4 = pres >= 0.8
print(f"\nK4: {len(samp)} sel baru acak: event/sel {ne/len(samp):.2f} | event dekat minimum retrospektif {pres:.0%} | minimum yang punya event {got/max(nm,1):.0%} ->", "LOLOS" if k4 else "GAGAL")
print("\nRINGKAS:", {"K1": k1, "K2": k2, "K3": k3, "K4": k4}, "| sel berpenanda baru:", sum(len(EA[p][0]) > 0 for p in baru), "dari", len(baru))
print("KEPUTUSAN:", "SEMUA KRITERIA TERPENUHI" if all([any(k1.values()), k2, k3, k4]) else "TIDAK semua terpenuhi: jangan ganti metode")
