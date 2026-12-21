"""Uji akses data satelit terbuka untuk Subang (tanpa akun).
Hanya membaca metadata; tidak mengunduh citra."""
import json
import sys
import urllib.request

# Kotak kasar Kabupaten Subang (lon_min, lat_min, lon_max, lat_max)
BBOX = [107.50, -6.80, 108.05, -6.20]


def post_json(url, body, timeout=60):
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "riset-padi-cek/0.1"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def get_json(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": "riset-padi-cek/0.1"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def cek(nama, fn):
    try:
        print(f"[OK ] {nama}: {fn()}")
    except Exception as e:  # noqa: BLE001
        print(f"[GAGAL] {nama}: {type(e).__name__}: {e}")


PC = "https://planetarycomputer.microsoft.com/api/stac/v1"


def pc_search(koleksi, rentang, limit=200, extra=None):
    body = {"collections": [koleksi], "bbox": BBOX, "datetime": rentang, "limit": limit}
    if extra:
        body.update(extra)
    res = post_json(f"{PC}/search", body)
    feats = res.get("features", [])
    tgl = sorted(f["properties"]["datetime"][:10] for f in feats)
    return len(feats), (tgl[0] if tgl else None), (tgl[-1] if tgl else None)


cek("Planetary Computer: katalog", lambda: get_json(f"{PC}/")["title"])
cek(
    "PC Sentinel-1 RTC 2019 (jumlah, awal, akhir)",
    lambda: pc_search("sentinel-1-rtc", "2019-01-01/2019-12-31"),
)
cek(
    "PC Sentinel-1 RTC 2023 (jumlah, awal, akhir)",
    lambda: pc_search("sentinel-1-rtc", "2023-01-01/2023-12-31"),
)
cek(
    "PC Sentinel-2 L2A 2023, awan<40% (jumlah, awal, akhir)",
    lambda: pc_search(
        "sentinel-2-l2a", "2023-01-01/2023-12-31", extra={"query": {"eo:cloud_cover": {"lt": 40}}}
    ),
)
cek(
    "PC Landsat C2 L2 2019, awan<40% (jumlah, awal, akhir)",
    lambda: pc_search(
        "landsat-c2-l2", "2019-01-01/2019-12-31", extra={"query": {"eo:cloud_cover": {"lt": 40}}}
    ),
)

# Copernicus Data Space (katalog STAC publik)
CDSE = "https://stac.dataspace.copernicus.eu/v1"
cek("CDSE STAC: katalog", lambda: get_json(f"{CDSE}/")["title"])
cek("CDSE STAC: koleksi", lambda: [c["id"] for c in get_json(f"{CDSE}/collections")["collections"]][:12])

# CHIRPS (hujan) dan ERA5: cek hanya ketersediaan koleksi di PC
cek("PC koleksi cuaca", lambda: [
    c["id"] for c in get_json(f"{PC}/collections")["collections"]
    if any(k in c["id"] for k in ("era5", "chirps", "daymet", "terraclimate"))
])

sys.stdout.flush()
