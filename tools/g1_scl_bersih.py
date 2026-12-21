"""G1-b: fraksi pengamatan optik bersih per piksel per bulan di inti Subang, dari Sentinel-2 SCL (Planetary Computer), 2023-2025.

Grid lon/lat 0,001 derajat (~110 m) pada inti 107,65-107,95 BT, 6,65-6,35 LS (daratan; bukan hanya sawah, karena batas LBS belum ada).
Piksel 'bersih' = SCL 4, 5, 6 (vegetasi, tanah, air; WATER dihitung bersih karena sawah tergenang). Awan/bayangan/cirrus/cacat/no-data tidak bersih.
Catatan: SCL 7 (UNCLASSIFIED) dilaporkan terpisah. SCL sendiri belum divalidasi di sawah tergenang.
Keluaran: ringkasan per bulan (rata-rata 3 tahun).
"""
import os
import sys
import importlib.util
from concurrent.futures import ThreadPoolExecutor, as_completed
_rd = os.path.dirname(importlib.util.find_spec("rasterio").origin)
os.environ["PROJ_LIB"] = os.path.join(_rd, "proj_data")
os.environ["PROJ_DATA"] = os.path.join(_rd, "proj_data")
os.environ["GDAL_DATA"] = os.path.join(_rd, "gdal_data")
os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")
os.environ.setdefault("GDAL_HTTP_MAX_RETRY", "3")

import numpy as np
import rasterio
from rasterio.windows import Window
from rasterio.warp import transform
from pystac_client import Client
import planetary_computer as pc

PC = "https://planetarycomputer.microsoft.com/api/stac/v1"
LON0, LON1, LAT0, LAT1 = 107.65, 107.95, -6.65, -6.35
STEP = 0.001
lons = np.arange(LON0, LON1, STEP)
lats = np.arange(LAT1, LAT0, -STEP)
LL, TT = np.meshgrid(lons, lats)
FLON, FLAT = LL.ravel(), TT.ravel()
H, W = LL.shape


def baca_scl(href):
    with rasterio.open(href) as ds:
        x, y = transform("EPSG:4326", ds.crs, FLON.tolist(), FLAT.tolist())
        x = np.asarray(x); y = np.asarray(y)
        t = ds.transform
        c = ((x - t.c) / t.a).astype(int)
        r = ((y - t.f) / t.e).astype(int)
        ok = (r >= 0) & (r < ds.height) & (c >= 0) & (c < ds.width)
        out = np.zeros(FLON.shape, dtype=np.uint8)
        if not ok.any():
            return out
        r0, r1, c0, c1 = r[ok].min(), r[ok].max() + 1, c[ok].min(), c[ok].max() + 1
        a = ds.read(1, window=Window(c0, r0, c1 - c0, r1 - r0))
        out[ok] = a[r[ok] - r0, c[ok] - c0]
        return out


def kerja(it):
    href = pc.sign(it.assets["SCL"].href)
    return it.properties["datetime"][:10], baca_scl(href)


cat = Client.open(PC)
s = cat.search(collections=["sentinel-2-l2a"], bbox=[LON0, LAT0, LON1, LAT1], datetime="2023-01-01/2025-12-31")
items = list(s.items())
print("item:", len(items), flush=True)

per_tanggal = {}
with ThreadPoolExecutor(max_workers=10) as ex:
    futs = [ex.submit(kerja, it) for it in items]
    for i, f in enumerate(as_completed(futs)):
        try:
            d, a = f.result()
        except Exception as e:
            print("gagal:", type(e).__name__, str(e)[:80], flush=True)
            continue
        if d in per_tanggal:
            prev = per_tanggal[d]
            m = prev == 0
            prev[m] = a[m]       # isi bagian yang belum tercakup oleh tile lain
        else:
            per_tanggal[d] = a.copy()
        if i % 50 == 0:
            print("selesai", i, flush=True)

print("tanggal unik:", len(per_tanggal), flush=True)
# hitung
bersih = {}
bersih7 = {}
cakup = {}
for d, a in per_tanggal.items():
    bersih[d] = np.isin(a, (4, 5, 6))
    bersih7[d] = np.isin(a, (4, 5, 6, 7))
    cakup[d] = a != 0

import collections
ym = collections.defaultdict(list)
for d in per_tanggal:
    ym[(d[:4], d[5:7])].append(d)

print()
print("bulan | rata2 jumlah pengamatan bersih/piksel/bulan | % piksel-bulan tanpa 1 pun | % piksel-bulan dgn >=2 | % tanggal dgn >=50% area bersih | rata2 tanggal/bln")
for m in range(1, 13):
    mm = f"{m:02d}"
    cnts, nol, dua, tgl50, ndt = [], [], [], [], []
    for y in ("2023", "2024", "2025"):
        ds = ym.get((y, mm), [])
        if not ds:
            continue
        c = np.sum([bersih[d] for d in ds], axis=0)
        cnts.append(c.mean()); nol.append((c == 0).mean()); dua.append((c >= 2).mean())
        tgl50 += [bersih[d].mean() >= 0.5 for d in ds]
        ndt.append(len(ds))
    print(f"{m:5d} | {np.mean(cnts):6.2f} | {100*np.mean(nol):5.1f}% | {100*np.mean(dua):5.1f}% | {100*np.mean(tgl50):5.1f}% | {np.mean(ndt):4.1f}")

print()
print("Sensitivitas: bila SCL 7 (UNCLASSIFIED) dianggap bersih, rata2 pengamatan bersih/piksel/bulan:")
for m in range(1, 13):
    mm = f"{m:02d}"
    cnts = []
    for y in ("2023", "2024", "2025"):
        ds = ym.get((y, mm), [])
        if ds:
            cnts.append(np.sum([bersih7[d] for d in ds], axis=0).mean())
    print(f"{m:5d} | {np.mean(cnts):6.2f}")
