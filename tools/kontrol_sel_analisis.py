"""Laju palsu detektor kausal pada skala sel 200 m: kontrol hutan/permukiman (kontrol_sel.npz) vs sel padi murni (sel.json, fraksi >=90%).
Aturan pemilihan ambang pada skala sel (dikunci sebelum melihat angka): D terkecil dalam {2,3,4,5,6,8} dengan laju sel-berevent pada hutan DAN permukiman <=10% per periode.
Periode 2 Okt 2025 - 18 Des 2026 (~1,21 tahun).
"""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from deteksi_kausal import event_kausal
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = np.load(os.path.join(B, "data_sementara", "kontrol_sel.npz"), allow_pickle=True)
tgl, orb, M, lab = d["tgl"], d["orb"], d["M"], d["lab"]
tg = np.array(tgl, dtype="datetime64[D]"); t = (tg - tg.min()).astype(int)
tahun = (t.max() - t.min()) / 365.0
DB = 10 * np.log10(M)
REL = np.full_like(DB, np.nan)
for o in sorted(set(orb)):
    i = np.where(orb == o)[0]
    with np.errstate(all="ignore"):
        REL[i] = DB[i] - np.nanmedian(DB[i], axis=0)
print(f"periode {tahun:.2f} tahun, {len(t)} pengamatan, sel: {dict((j, int((lab==j).sum())) for j in sorted(set(lab)))}")
# rentang dinamis
for j in ("hutan", "kota"):
    rg = [np.nanpercentile(REL[:, p], 95) - np.nanpercentile(REL[:, p], 5) for p in np.where(lab == j)[0] if np.isfinite(REL[:, p]).sum() >= 20]
    print(f"rentang p5-p95 kontrol {j} (sel 200 m): median {np.median(rg):.2f} dB, p90 {np.percentile(rg, 90):.2f}")

Dj = json.load(open(os.path.join(B, "webgis", "sel.json"))); S = Dj["sel"]
kunci_k = set(zip(tgl.tolist(), orb.tolist()))
pm = np.array([(a, b) in kunci_k for a, b in zip(Dj["meta"]["tgl"], Dj["meta"]["orb"])])
print("pengamatan deret padi:", len(pm), "| dipakai (ada di kontrol):", int(pm.sum()))
assert pm.sum() == len(t), "pengamatan tidak cocok"
padi = [np.array([np.nan if v is None else v / 100.0 for v in r["seri"]])[pm] for r in S.values() if r["f"] >= 90]
print(f"sel padi murni (>=90%): {len(padi)}")
print("\nD | hutan %sel berevent (event/sel-tahun) | kota | padi >=90%")
hasil = {}
for D in (2, 3, 4, 5, 6, 8):
    row = []
    for j in ("hutan", "kota"):
        ne = np.array([len(event_kausal(t, REL[:, p], D)[0]) for p in np.where(lab == j)[0] if np.isfinite(REL[:, p]).sum() >= 20])
        hasil[(D, j)] = np.mean(ne > 0); row.append(f"{100*np.mean(ne>0):5.1f}% ({ne.mean()/tahun:.2f})")
    npd = np.array([len(event_kausal(t, y, D)[0]) for y in padi])
    hasil[(D, "padi")] = np.mean(npd > 0)
    print(f"{D} | {row[0]} | {row[1]} | {100*np.mean(npd>0):5.1f}% ({npd.mean()/tahun:.2f})")
pilih = next((D for D in (2, 3, 4, 5, 6, 8) if hasil[(D, "hutan")] <= 0.10 and hasil[(D, "kota")] <= 0.10), None)
print("\nD terpilih pada skala sel (kontrol <=10%):", pilih)
