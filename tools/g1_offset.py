"""G1-a: uji konsistensi reflektansi Sentinel-2 lintas baseline pada target stabil (air laut, hutan).

Membaca jendela kecil dari COG (tanpa mengunduh seluruh citra). Dua katalog:
- Earth Search (sentinel-2-l2a): metadata mendeklarasikan offset -0,1.
- Planetary Computer (sentinel-2-l2a): tanpa offset di metadata; baseline asli.
Untuk tiap tanggal dilaporkan median Red/NIR (DN mentah), reflektansi dengan offset (DN*1e-4 - 0,1) dan tanpa offset (DN*1e-4).
Pemakaian: .venv\\Scripts\\python -I g1_offset.py
"""
import os
import sys
import importlib.util

# PROJ_LIB sistem menunjuk ke OSGeo4W lama; pakai data PROJ/GDAL yang ikut paket rasterio (hanya untuk proses ini).
_spec = importlib.util.find_spec("rasterio")
_rd = os.path.dirname(_spec.origin)
os.environ["PROJ_LIB"] = os.path.join(_rd, "proj_data")
os.environ["PROJ_DATA"] = os.path.join(_rd, "proj_data")
os.environ["GDAL_DATA"] = os.path.join(_rd, "gdal_data")

import numpy as np
import rasterio
from rasterio.windows import Window
from rasterio.warp import transform
from pystac_client import Client
import planetary_computer as pc

os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")
os.environ.setdefault("AWS_NO_SIGN_REQUEST", "YES")
os.environ.setdefault("GDAL_HTTP_MAX_RETRY", "3")

TARGET = {
    "laut": (107.85, -6.12),     # Laut Jawa, utara Subang
    "hutan": (107.62, -6.74),    # lereng Tangkuban Parahu (selatan Subang)
}
HALF = 3  # jendela 7x7 piksel (70 m)


def baca(href, lon, lat, half=HALF):
    with rasterio.open(href) as ds:
        x, y = transform("EPSG:4326", ds.crs, [lon], [lat])
        r, c = ds.index(x[0], y[0])
        w = Window(c - half, r - half, 2 * half + 1, 2 * half + 1)
        a = ds.read(1, window=w)
        return a


def baca_scl(href, lon, lat):
    with rasterio.open(href) as ds:
        x, y = transform("EPSG:4326", ds.crs, [lon], [lat])
        r, c = ds.index(x[0], y[0])
        w = Window(c - 1, r - 1, 3, 3)
        return ds.read(1, window=w)


def cari(katalog, koleksi, lon, lat, tahun, n=3):
    cat = Client.open(katalog)
    s = cat.search(collections=[koleksi], intersects={"type": "Point", "coordinates": [lon, lat]},
                   datetime=f"{tahun}-01-01/{tahun}-12-31", query={"eo:cloud_cover": {"lt": 20}}, max_items=60)
    items = list(s.items())
    items.sort(key=lambda i: i.properties["datetime"])
    if len(items) <= n:
        return items
    idx = np.linspace(0, len(items) - 1, n).astype(int)
    return [items[i] for i in idx]


def baris(sumber, it, nama, lon, lat, key_red, key_nir, key_scl, sign):
    a = it.assets
    def h(k):
        return pc.sign(a[k].href) if sign else a[k].href
    try:
        scl = baca_scl(h(key_scl), lon, lat)
        kelas = int(np.bincount(scl.ravel()).argmax())
        red = baca(h(key_red), lon, lat)
        nir = baca(h(key_nir), lon, lat)
    except Exception as e:
        print(f"{sumber:6s} {nama:5s} {it.id}: GAGAL {type(e).__name__}: {str(e)[:80]}")
        return None
    mr, mn = float(np.median(red)), float(np.median(nir))
    bl = it.properties.get("s2:processing_baseline")
    print(f"{sumber:6s} {nama:5s} {it.properties['datetime'][:10]} bl={bl} SCL={kelas} DN red={mr:6.0f} nir={mn:6.0f} | "
          f"dgn offset: red={mr*1e-4-0.1:7.4f} nir={mn*1e-4-0.1:7.4f} | tanpa offset: red={mr*1e-4:6.4f} nir={mn*1e-4:6.4f}")
    return (sumber, nama, it.properties["datetime"][:4], bl, kelas, mr, mn)


hasil = []
ES = "https://earth-search.aws.element84.com/v1"
PC = "https://planetarycomputer.microsoft.com/api/stac/v1"
for nama, (lon, lat) in TARGET.items():
    for tahun in (2019, 2021, 2022, 2024):
        for it in cari(ES, "sentinel-2-l2a", lon, lat, tahun):
            r = baris("ES", it, nama, lon, lat, "red", "nir", "scl", False)
            if r: hasil.append(r)
        for it in cari(PC, "sentinel-2-l2a", lon, lat, tahun):
            r = baris("PC", it, nama, lon, lat, "B04", "B08", "SCL", True)
            if r: hasil.append(r)

print()
print("=== Ringkasan median DN per sumber, target, tahun (hanya SCL=6 untuk laut, SCL=4 untuk hutan) ===")
import collections
g = collections.defaultdict(list)
for sumber, nama, th, bl, kelas, mr, mn in hasil:
    if (nama == "laut" and kelas == 6) or (nama == "hutan" and kelas == 4):
        g[(sumber, nama, th, bl)].append((mr, mn))
for k in sorted(g):
    v = np.array(g[k])
    print(k, "n=", len(v), "median DN red/nir =", np.median(v[:, 0]), np.median(v[:, 1]))
