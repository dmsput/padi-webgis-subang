"""Cek koleksi tutupan lahan terbuka di Planetary Computer untuk inti Subang (metadata + nilai kelas pada titik sampel).
Koleksi: esa-worldcover (kelas 40 = cropland), io-lulc-annual-v02 (kelas 5 = crops).
Hasil adalah masker SEMENTARA tak tervalidasi untuk padi (cropland bukan padi).
"""
import os
import importlib.util
_rd = os.path.dirname(importlib.util.find_spec("rasterio").origin)
os.environ["PROJ_LIB"] = os.path.join(_rd, "proj_data")
os.environ["PROJ_DATA"] = os.path.join(_rd, "proj_data")
os.environ["GDAL_DATA"] = os.path.join(_rd, "gdal_data")
os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")

import numpy as np
import rasterio
from rasterio.windows import Window
from rasterio.warp import transform
from pystac_client import Client
import planetary_computer as pc

PC = "https://planetarycomputer.microsoft.com/api/stac/v1"
cat = Client.open(PC)
BBOX = [107.65, -6.65, 107.95, -6.35]
LON0, LON1, LAT0, LAT1 = BBOX[0], BBOX[2], BBOX[1], BBOX[3]
rng = np.random.default_rng(11)
pts = [(float(rng.uniform(LON0, LON1)), float(rng.uniform(LAT0, LAT1))) for _ in range(4000)]


def nilai_titik(href, pts):
    with rasterio.open(href) as ds:
        xs, ys = transform("EPSG:4326", ds.crs, [p[0] for p in pts], [p[1] for p in pts])
        t = ds.transform
        c = ((np.asarray(xs) - t.c) / t.a).astype(int)
        r = ((np.asarray(ys) - t.f) / t.e).astype(int)
        ok = (r >= 0) & (r < ds.height) & (c >= 0) & (c < ds.width)
        out = np.full(len(pts), -1, dtype=int)
        if ok.any():
            r0, r1, c0, c1 = r[ok].min(), r[ok].max() + 1, c[ok].min(), c[ok].max() + 1
            a = ds.read(1, window=Window(c0, r0, c1 - c0, r1 - r0))
            out[ok] = a[r[ok] - r0, c[ok] - c0]
        return out, ds.res, str(ds.crs)


for koleksi in ("esa-worldcover", "io-lulc-annual-v02"):
    try:
        col = cat.get_collection(koleksi)
        print("\n==", koleksi, "|", col.title)
        s = cat.search(collections=[koleksi], bbox=BBOX)
        its = list(s.items())
        print("item:", len(its), [i.id + " " + str(i.properties.get("start_datetime") or i.properties.get("datetime") or "")[:10] for i in its[:8]])
        # pilih satu item per tahun/versi
        by = {}
        for it in its:
            k = (it.properties.get("start_datetime") or it.properties.get("datetime") or "")[:4] + str(it.properties.get("esa_worldcover:product_version", ""))
            by.setdefault(k, []).append(it)
        for k, lst in sorted(by.items()):
            keys = list(lst[0].assets.keys())
            akey = "map" if "map" in keys else ("data" if "data" in keys else keys[0])
            vals = np.full(len(pts), -1)
            for it in lst:
                v, res, crs = nilai_titik(pc.sign(it.assets[akey].href), pts)
                m = (vals == -1) & (v != -1)
                vals[m] = v[m]
            u, n = np.unique(vals[vals != -1], return_counts=True)
            tot = n.sum()
            print(f"  {k}: aset={akey} res={res} item={len(lst)} sampel valid={tot}")
            print("    kelas:", {int(a): f"{100*b/tot:.1f}%" for a, b in zip(u, n)})
    except Exception as e:
        print(koleksi, "GAGAL", type(e).__name__, str(e)[:100])
