"""G1-a (lanjutan): bandingkan DN laut pada tanggal yang sama antara
  - Earth Search `sentinel-2-l2a` (lama), Earth Search `sentinel-2-c1-l2a` (Collection 1), dan Planetary Computer `sentinel-2-l2a`.
Tujuan: tahu koleksi mana yang DN-nya membawa offset +1000 (baseline >= 04.00) sehingga metadata offset -0,1 benar.
Target: laut Jawa (SCL=6). Hanya tanggal bersih di titik.
"""
import os
import importlib.util
_rd = os.path.dirname(importlib.util.find_spec("rasterio").origin)
os.environ["PROJ_LIB"] = os.path.join(_rd, "proj_data")
os.environ["PROJ_DATA"] = os.path.join(_rd, "proj_data")
os.environ["GDAL_DATA"] = os.path.join(_rd, "gdal_data")
os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")
os.environ.setdefault("AWS_NO_SIGN_REQUEST", "YES")

import numpy as np
import rasterio
from rasterio.windows import Window
from rasterio.warp import transform
from pystac_client import Client
import planetary_computer as pc

LON, LAT = 107.85, -6.12
ES = "https://earth-search.aws.element84.com/v1"
PC = "https://planetarycomputer.microsoft.com/api/stac/v1"


def win(href, size):
    with rasterio.open(href) as ds:
        x, y = transform("EPSG:4326", ds.crs, [LON], [LAT])
        r, c = ds.index(x[0], y[0])
        h = size // 2
        return ds.read(1, window=Window(c - h, r - h, size, size))


def baca(it, kr, kn, ks, sign):
    f = (lambda k: pc.sign(it.assets[k].href)) if sign else (lambda k: it.assets[k].href)
    scl = int(np.bincount(win(f(ks), 3).ravel()).argmax())
    return scl, float(np.median(win(f(kr), 7))), float(np.median(win(f(kn), 7))), it.properties.get("s2:processing_baseline")


def cari(url, coll, day):
    cat = Client.open(url)
    s = cat.search(collections=[coll], intersects={"type": "Point", "coordinates": [LON, LAT]}, datetime=f"{day}T00:00:00Z/{day}T23:59:59Z")
    return list(s.items())


# tanggal laut bersih yang dikenal dari uji sebelumnya + beberapa baseline
HARI = ["2021-07-25", "2022-06-30", "2022-10-23", "2024-10-27", "2024-08-03"]
for d in HARI:
    out = []
    for nama, url, coll, kr, kn, ks, sign in (
        ("ES-lama", ES, "sentinel-2-l2a", "red", "nir", "scl", False),
        ("ES-C1", ES, "sentinel-2-c1-l2a", "red", "nir", "scl", False),
        ("PC", PC, "sentinel-2-l2a", "B04", "B08", "SCL", True),
    ):
        try:
            its = cari(url, coll, d)
            if not its:
                out.append(f"{nama}: tidak ada item"); continue
            it = its[0]
            scl, r, n, bl = baca(it, kr, kn, ks, sign)
            out.append(f"{nama}: bl={bl} SCL={scl} red={r:.0f} nir={n:.0f}")
        except Exception as e:
            out.append(f"{nama}: GAGAL {type(e).__name__} {str(e)[:60]}")
    print(d)
    for o in out:
        print("   ", o)
