"""Cek apakah katalog Earth Search (Element 84) menyimpan scale/offset reflektansi Sentinel-2 per item. Hanya metadata."""
import json, urllib.request
BBOX = [107.50, -6.80, 108.05, -6.20]
URL = "https://earth-search.aws.element84.com/v1/search"
H = {"Content-Type": "application/json", "User-Agent": "riset-padi-cek/0.1"}
for col in ("sentinel-2-l2a", "sentinel-2-c1-l2a"):
    for th in ("2021-06-01T00:00:00Z/2021-06-30T23:59:59Z", "2024-06-01T00:00:00Z/2024-06-30T23:59:59Z"):
        body = {"collections": [col], "bbox": BBOX, "datetime": th, "limit": 1}
        try:
            req = urllib.request.Request(URL, data=json.dumps(body).encode(), headers=H)
            with urllib.request.urlopen(req, timeout=90) as r:
                res = json.load(r)
        except Exception as e:
            print(col, th[:10], "GAGAL", e); continue
        fs = res.get("features", [])
        if not fs:
            print(col, th[:10], "kosong"); continue
        f = fs[0]; p = f["properties"]
        print(col, th[:7], f["id"], "baseline:", p.get("s2:processing_baseline"))
        for a in ("red", "nir", "swir16", "B04"):
            if a in f["assets"]:
                print("   ", a, json.dumps(f["assets"][a].get("raster:bands")), json.dumps({k: v for k, v in f["assets"][a].items() if k in ("gsd", "title")}))
