"""Periksa metadata Sentinel-2 L2A di Planetary Computer: adakah offset reflektansi (baseline >= 04.00)?"""
import json
import urllib.request

BBOX = [107.50, -6.80, 108.05, -6.20]
PC = "https://planetarycomputer.microsoft.com/api/stac/v1"
H = {"Content-Type": "application/json", "User-Agent": "riset-padi-cek/0.1"}


def post(url, body):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=H)
    with urllib.request.urlopen(req, timeout=90) as r:
        return json.load(r)


def get(url):
    req = urllib.request.Request(url, headers=H)
    with urllib.request.urlopen(req, timeout=90) as r:
        return json.load(r)


for th in ("2021-06-01/2021-06-30", "2022-06-01/2022-06-30", "2024-06-01/2024-06-30"):
    res = post(f"{PC}/search", {"collections": ["sentinel-2-l2a"], "bbox": BBOX, "datetime": th, "limit": 1})
    f = res["features"][0]
    print(th, f["id"], "baseline:", f["properties"].get("s2:processing_baseline"))
    b04 = f["assets"]["B04"]
    print("  B04 keys:", sorted(b04.keys()))
    print("  B04:", json.dumps({k: v for k, v in b04.items() if k != "href"})[:400])

col = get(f"{PC}/collections/sentinel-2-l2a")
print()
print("Koleksi: keys", sorted(col.keys()))
ia = col.get("item_assets", {}).get("B04", {})
print("item_assets B04:", json.dumps(ia)[:500])
print("deskripsi (potongan):", (col.get("description") or "")[:600])
