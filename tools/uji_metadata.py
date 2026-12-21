"""Uji metadata produk: (a) skala/offset reflektansi, (b) tanggal akuisisi Sentinel-1 per tahun.
Hanya metadata katalog; tidak mengunduh piksel."""
import json
import urllib.request
from collections import defaultdict

BBOX = [107.50, -6.80, 108.05, -6.20]
PC = "https://planetarycomputer.microsoft.com/api/stac/v1"
UA = {"Content-Type": "application/json", "User-Agent": "riset-padi-cek/0.1"}


def post(url, body):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=UA)
    with urllib.request.urlopen(req, timeout=90) as r:
        return json.load(r)


def search_all(koleksi, rentang, query=None, maxitems=3000):
    items, token = [], None
    while len(items) < maxitems:
        body = {"collections": [koleksi], "bbox": BBOX, "datetime": rentang, "limit": 500}
        if query:
            body["query"] = query
        if token:
            body["token"] = token
        res = post(f"{PC}/search", body)
        items += res.get("features", [])
        nxt = [l for l in res.get("links", []) if l.get("rel") == "next"]
        if not nxt:
            break
        b = nxt[0].get("body") or {}
        token = b.get("token") or (nxt[0]["href"].split("token=")[-1] if "token=" in nxt[0]["href"] else None)
        if not token:
            break
    return items


print("=== (a) Skala/offset reflektansi dari metadata aset ===")
for koleksi, th, aset in [
    ("sentinel-2-l2a", "2019-06-01/2019-06-30", "B04"),
    ("sentinel-2-l2a", "2023-06-01/2023-06-30", "B04"),
    ("landsat-c2-l2", "2019-06-01/2019-06-30", "red"),
]:
    it = search_all(koleksi, th, maxitems=10)
    if not it:
        print(koleksi, th, "tidak ada item")
        continue
    f = it[0]
    a = f["assets"].get(aset, {})
    rb = a.get("raster:bands")
    print(koleksi, th, "item", f["id"])
    print("   raster:bands:", json.dumps(rb)[:300] if rb else None)
    print("   s2:processing_baseline:", f["properties"].get("s2:processing_baseline"))

print()
print("=== (b) Sentinel-1 RTC: tanggal akuisisi unik per tahun, per platform & orbit ===")
for tahun in (2019, 2020, 2021, 2022, 2023, 2024, 2025):
    items = search_all("sentinel-1-rtc", f"{tahun}-01-01/{tahun}-12-31")
    tgl = set()
    per_platform = defaultdict(set)
    orbit = defaultdict(set)
    for f in items:
        p = f["properties"]
        d = p["datetime"][:10]
        tgl.add(d)
        per_platform[p.get("platform", "?")].add(d)
        orbit[(p.get("sat:orbit_state", "?"), p.get("sat:relative_orbit", "?"))].add(d)
    print(
        tahun,
        "| item:", len(items),
        "| tanggal unik:", len(tgl),
        "| platform:", {k: len(v) for k, v in per_platform.items()},
        "| orbit(state,rel):tgl", {f"{k[0]}-{k[1]}": len(v) for k, v in sorted(orbit.items(), key=lambda x: str(x[0]))},
    )
