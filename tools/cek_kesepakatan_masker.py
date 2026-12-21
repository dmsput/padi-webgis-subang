"""Kesepakatan piksel cropland antara ESA WorldCover 2021 (kelas 40) dan Impact Observatory LULC 2021 (kelas 5) di inti Subang.
Ini ukuran ketidakpastian masker sementara, BUKAN akurasi (tidak ada acuan lapangan)."""
import os, importlib.util
_rd = os.path.dirname(importlib.util.find_spec("rasterio").origin)
os.environ["PROJ_LIB"] = os.path.join(_rd, "proj_data"); os.environ["PROJ_DATA"] = os.path.join(_rd, "proj_data"); os.environ["GDAL_DATA"] = os.path.join(_rd, "gdal_data")
os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")
import numpy as np, rasterio
from rasterio.windows import Window
from rasterio.warp import transform
from pystac_client import Client
import planetary_computer as pc

cat = Client.open("https://planetarycomputer.microsoft.com/api/stac/v1")
BBOX = [107.65, -6.65, 107.95, -6.35]
rng = np.random.default_rng(5)
pts = [(float(rng.uniform(BBOX[0], BBOX[2])), float(rng.uniform(BBOX[1], BBOX[3]))) for _ in range(20000)]

def vals(href):
    with rasterio.open(href) as ds:
        xs, ys = transform("EPSG:4326", ds.crs, [p[0] for p in pts], [p[1] for p in pts])
        t = ds.transform
        c = ((np.asarray(xs) - t.c) / t.a).astype(int); r = ((np.asarray(ys) - t.f) / t.e).astype(int)
        ok = (r >= 0) & (r < ds.height) & (c >= 0) & (c < ds.width)
        out = np.full(len(pts), -1)
        a = ds.read(1, window=Window(c[ok].min(), r[ok].min(), c[ok].max() - c[ok].min() + 1, r[ok].max() - r[ok].min() + 1))
        out[ok] = a[r[ok] - r[ok].min(), c[ok] - c[ok].min()]
        return out

wc = [i for i in cat.search(collections=["esa-worldcover"], bbox=BBOX).items() if "2021" in i.id][0]
io = [i for i in cat.search(collections=["io-lulc-annual-v02"], bbox=BBOX, datetime="2021-01-01/2021-12-31").items()][0]
a = vals(pc.sign(wc.assets["map"].href)) == 40
b = vals(pc.sign(io.assets["data"].href)) == 5
print("n =", len(pts))
print(f"cropland WorldCover: {a.mean():.1%} | IO-LULC crops: {b.mean():.1%}")
print(f"sepakat (keduanya cropland atau keduanya bukan): {np.mean(a==b):.1%}")
print(f"keduanya cropland: {np.mean(a&b):.1%} | hanya WC: {np.mean(a&~b):.1%} | hanya IO: {np.mean(~a&b):.1%} | keduanya bukan: {np.mean(~a&~b):.1%}")
print(f"Jaccard cropland: {np.sum(a&b)/np.sum(a|b):.3f}")
