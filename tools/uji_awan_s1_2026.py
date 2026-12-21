"""Uji metadata katalog (tanpa mengunduh piksel):
1) Sentinel-2 L2A di Subang: per bulan, jumlah tanggal akuisisi unik dan fraksi tanggal dengan awan tingkat-adegan < 20% / < 40%.
   CATATAN: eo:cloud_cover adalah awan seluruh tile, bukan awan lokal di Subang. Hanya batas kasar.
2) Sentinel-1 GRD: platform dan tanggal unik 2025-2026 (apakah 1C/1D hadir; Sentinel-1A berhenti?).
Pemakaian: python -I uji_awan_s1_2026.py
"""
import json
import urllib.request
from collections import defaultdict

BBOX = [107.50, -6.80, 108.05, -6.20]
PC = "https://planetarycomputer.microsoft.com/api/stac/v1"
H = {"Content-Type": "application/json", "User-Agent": "riset-padi-cek/0.1"}


def post(url, body):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=H)
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)


def semua(body):
    out = []
    url = f"{PC}/search"
    while True:
        res = post(url, body)
        out += res["features"]
        nxt = [l for l in res.get("links", []) if l.get("rel") == "next"]
        if not nxt or len(out) > 6000:
            break
        l = nxt[0]
        if l.get("method") == "POST" and l.get("body"):
            body = l["body"]
            url = l.get("href", url)
        else:
            break
    return out


# 1) Sentinel-2
print("=== Sentinel-2 L2A, bbox Subang, 2023-2025 ===")
items = semua({"collections": ["sentinel-2-l2a"], "bbox": BBOX,
               "datetime": "2023-01-01/2025-12-31", "limit": 500})
print("jumlah item:", len(items))
tiles = defaultdict(int)
per = defaultdict(lambda: defaultdict(list))  # bulan -> tanggal -> [awan]
for f in items:
    p = f["properties"]
    tiles[p.get("s2:mgrs_tile")] += 1
    d = p["datetime"][:10]
    per[int(d[5:7])][d].append(p.get("eo:cloud_cover"))
print("tile:", dict(tiles))
print("bulan | tgl unik (3 th) | tgl awan_min<20% | tgl awan_min<40% | tgl unik/th")
for m in range(1, 13):
    dates = per[m]
    n = len(dates)
    mins = [min(v) for v in dates.values()]
    print(f"{m:5d} | {n:15d} | {sum(c < 20 for c in mins):16d} | {sum(c < 40 for c in mins):16d} | {n/3:.1f}")

# 2) Sentinel-1
print()
print("=== Sentinel-1 GRD, bbox Subang, 2025-01 s.d. 2026-12 ===")
s1 = semua({"collections": ["sentinel-1-grd"], "bbox": BBOX,
            "datetime": "2025-01-01/2026-12-31", "limit": 500})
print("jumlah item:", len(s1))
byp = defaultdict(set)
last = {}
for f in s1:
    p = f["properties"]
    pl = p.get("platform")
    byp[pl].add(p["datetime"][:10])
    last[pl] = max(last.get(pl, ""), p["datetime"][:10])
for pl, ds in byp.items():
    print(pl, "tanggal unik:", len(ds), "terakhir:", last[pl])
by_year = defaultdict(set)
for f in s1:
    by_year[f["properties"]["datetime"][:4]].add(f["properties"]["datetime"][:10])
print({y: len(d) for y, d in by_year.items()})
