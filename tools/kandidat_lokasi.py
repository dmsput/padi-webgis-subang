"""Daftar kandidat lokasi lapangan: acak per blok ruang, TANPA memakai hasil detektor (independensi data lapangan).
Aturan (dikunci sebelum dijalankan): sel 200 m dengan fraksi SEA-Rice >=90%, permukiman <=10%, pohon <=10% (WorldCover 2021);
blok = 10x10 sel (~2 km); blok dengan >=15 sel layak; 8 blok acak (seed 11); per blok 5 sel utama + 3 cadangan (acak).
Keluaran: lapangan/kandidat_lokasi.csv (id_sel, blok, urut, peran, lon, lat). Tidak memuat kelas/tanggal detektor.
"""
import json, csv, os
import numpy as np
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(B, "webgis", "sel.json"))); m = D["meta"]; S = D["sel"]
NC, CELL, lon0, latT = m["nc"], m["cell"], m["core"][0], m["core"][3]
ok = [int(k) for k, r in S.items() if r["f"] >= 90 and r["b"] <= 10 and r["t"] <= 10]
blok = {}
for p in ok:
    r_, c_ = divmod(p, NC); blok.setdefault((r_ // 10, c_ // 10), []).append(p)
layak = sorted(k for k, v in blok.items() if len(v) >= 15)
rng = np.random.default_rng(11)
pilih = [layak[i] for i in rng.permutation(len(layak))[:8]]
print("sel layak:", len(ok), "| blok layak:", len(layak), "| blok dipilih:", len(pilih))
rows = []
for bi, k in enumerate(sorted(pilih), start=1):
    cells = [blok[k][i] for i in rng.permutation(len(blok[k]))[:8]]
    for u, p in enumerate(cells, start=1):
        r_, c_ = divmod(p, NC)
        rows.append({"id_sel": p, "blok": f"B{bi}", "urut": u, "peran": "utama" if u <= 5 else "cadangan",
                     "lon": round(lon0 + (c_ + 0.5) * CELL, 6), "lat": round(latT - (r_ + 0.5) * CELL, 6)})
with open(os.path.join(B, "lapangan", "kandidat_lokasi.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print("baris:", len(rows))
lon = np.array([r["lon"] for r in rows]); lat = np.array([r["lat"] for r in rows])
for b in sorted(set(r["blok"] for r in rows)):
    q = [r for r in rows if r["blok"] == b]
    print(b, "pusat", round(np.mean([x["lon"] for x in q]), 3), round(np.mean([x["lat"] for x in q]), 3))
