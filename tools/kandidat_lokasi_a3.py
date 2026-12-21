"""Daftar kandidat lokasi lapangan strata A3 (analisis sekunder PRAREGISTRASI 4.7). TANPA memakai hasil detektor.
Aturan (dikunci sebelum dijalankan): sel 200 m dengan >=300 piksel padi SEA-Rice (10 m, dari 400) yang TIDAK memenuhi syarat A2
(A2 = fraksi padi >=90%, permukiman <=10%, pohon <=10%, WorldCover 2021); blok = 10x10 sel (~2 km); blok dengan >=15 sel layak;
6 blok acak (seed 13); per blok 5 sel utama + 3 cadangan (acak).
Masukan: data_sementara/uji_piksel_padi.npz (hasil tools/uji_piksel_padi_ambil.py; berkas statis n_padi, tidak memuat deret VH yang dipakai).
Keluaran: lapangan/kandidat_lokasi_a3.csv (id_sel, blok, urut, peran, strata, lon, lat).
"""
import json, csv, os
import numpy as np
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(B, "webgis", "sel.json"))); m = D["meta"]; S = D["sel"]
NC, NR, CELL, lon0, latT = m["nc"], m["nr"], m["cell"], m["core"][0], m["core"][3]
npd = np.load(os.path.join(B, "data_sementara", "uji_piksel_padi.npz"))["n_padi"]
a2 = {int(k) for k, r in S.items() if r["f"] >= 90 and r["b"] <= 10 and r["t"] <= 10}
ok = [int(p) for p in np.flatnonzero((npd >= 300).ravel()) if int(p) not in a2]
blok = {}
for p in ok:
    r_, c_ = divmod(p, NC); blok.setdefault((r_ // 10, c_ // 10), []).append(p)
layak = sorted(k for k, v in blok.items() if len(v) >= 15)
rng = np.random.default_rng(13)
pilih = [layak[i] for i in rng.permutation(len(layak))[:6]]
print("sel A3 layak:", len(ok), "| blok layak:", len(layak), "| blok dipilih:", len(pilih))
rows = []
for bi, k in enumerate(sorted(pilih), start=1):
    cells = [blok[k][i] for i in rng.permutation(len(blok[k]))[:8]]
    for u, p in enumerate(cells, start=1):
        r_, c_ = divmod(p, NC)
        rows.append({"id_sel": p, "blok": f"C{bi}", "urut": u, "peran": "utama" if u <= 5 else "cadangan", "strata": "A3",
                     "lon": round(lon0 + (c_ + 0.5) * CELL, 6), "lat": round(latT - (r_ + 0.5) * CELL, 6)})
with open(os.path.join(B, "lapangan", "kandidat_lokasi_a3.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print("baris:", len(rows))
for b in sorted(set(r["blok"] for r in rows)):
    q = [r for r in rows if r["blok"] == b]
    print(b, "pusat", round(np.mean([x["lon"] for x in q]), 3), round(np.mean([x["lat"] for x in q]), 3))
ids = {r["id_sel"] for r in rows}; ids_a2 = {int(r["id_sel"]) for r in csv.DictReader(open(os.path.join(B, "lapangan", "kandidat_lokasi.csv"), encoding="utf-8"))}
print("tumpang tindih dengan kandidat A2:", len(ids & ids_a2))
