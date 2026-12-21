"""Uji kelayakan teknis (BUKAN validasi) SEA-Rice-Ci10 di inti Subang.
1) Ekstrak hanya ubin 35 dan 42 (nama dipilih sendiri; bukan nama dari isi zip) ke folder baru.
2) Distribusi nilai piksel di inti 107,65-107,95 BT, 6,65-6,35 LS dan luas per kelas.
3) Silang dengan ESA WorldCover 2021 (kelas 40) dan IO-LULC 2021 (kelas 5) pada 20.000 titik acak yang sama dengan cek_kesepakatan_masker.py.
"""
import os
import importlib.util
import zipfile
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

ZIP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data_sementara", "sea_rice_ci10_zip", "GEE_SEA_Rice_Ci10-20240226.zip")
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data_sementara", "sea_rice_ci10_ubin")
os.makedirs(OUT, exist_ok=True)
assert not os.listdir(OUT), "folder keluaran harus kosong"
z = zipfile.ZipFile(ZIP)
for n in (35, 42):
    nm = f"GEE_SEA_Rice_Ci10/GEE_SEA_Rice_Ci10_{n}.tif"
    with z.open(nm) as src, open(os.path.join(OUT, f"ci10_{n}.tif"), "wb") as dst:
        while True:
            b = src.read(1 << 20)
            if not b:
                break
            dst.write(b)
print("diekstrak:", os.listdir(OUT))

BBOX = [107.65, -6.65, 107.95, -6.35]
rng = np.random.default_rng(5)
pts = [(float(rng.uniform(BBOX[0], BBOX[2])), float(rng.uniform(BBOX[1], BBOX[3]))) for _ in range(20000)]


def nilai(href, pts):
    with rasterio.open(href) as ds:
        xs, ys = transform("EPSG:4326", ds.crs, [p[0] for p in pts], [p[1] for p in pts])
        t = ds.transform
        c = ((np.asarray(xs) - t.c) / t.a).astype(int)
        r = ((np.asarray(ys) - t.f) / t.e).astype(int)
        ok = (r >= 0) & (r < ds.height) & (c >= 0) & (c < ds.width)
        out = np.full(len(pts), -1)
        a = ds.read(1, window=Window(c[ok].min(), r[ok].min(), c[ok].max() - c[ok].min() + 1, r[ok].max() - r[ok].min() + 1))
        out[ok] = a[r[ok] - r[ok].min(), c[ok] - c[ok].min()]
        return out


# 2) distribusi nilai di seluruh inti (baca jendela penuh)
with rasterio.open(os.path.join(OUT, "ci10_35.tif")) as ds:
    t = ds.transform
    c0 = int((BBOX[0] - t.c) / t.a); c1 = int((BBOX[2] - t.c) / t.a)
    r0 = int((BBOX[3] - t.f) / t.e); r1 = int((BBOX[1] - t.f) / t.e)
    a = ds.read(1, window=Window(c0, r0, c1 - c0, r1 - r0))
    print("jendela inti:", a.shape, "| piksel ~10 m:", ds.res)
    u, n = np.unique(a, return_counts=True)
    tot = a.size
    # luas piksel kira-kira (10 m x 10 m = 0,01 ha) di lintang ini
    for v, k in zip(u, n):
        print(f"  nilai {int(v)}: {k} piksel = {100*k/tot:.2f}% | ~{k*0.01:,.0f} ha")
    ds_tags = ds.tags()
    print("tag:", ds_tags)

# 3) silang
sr = nilai(os.path.join(OUT, "ci10_35.tif"), pts)
cat = Client.open("https://planetarycomputer.microsoft.com/api/stac/v1")
wc = [i for i in cat.search(collections=["esa-worldcover"], bbox=BBOX).items() if "2021" in i.id][0]
io = list(cat.search(collections=["io-lulc-annual-v02"], bbox=BBOX, datetime="2021-01-01/2021-12-31").items())[0]
wcv = nilai(pc.sign(wc.assets["map"].href), pts) == 40
iov = nilai(pc.sign(io.assets["data"].href), pts) == 5
padi = sr > 0
print()
print("titik acak:", len(pts), "| SEA-Rice padi (nilai>0):", f"{padi.mean():.1%}")
print("nilai SEA-Rice di titik:", {int(k): int(v) for k, v in zip(*np.unique(sr, return_counts=True))})
for nama, m in (("WorldCover cropland", wcv), ("IO-LULC crops", iov)):
    print(f"{nama}: {m.mean():.1%} titik | padi di dalam {nama}: {np.mean(padi & m)/max(padi.mean(),1e-9):.1%} dari padi | padi di luar: {np.mean(padi & ~m):.1%} titik | cropland tanpa padi: {np.mean(~padi & m):.1%} titik")
