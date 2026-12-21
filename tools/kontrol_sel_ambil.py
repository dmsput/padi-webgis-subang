"""Ambil deret VH Sentinel-1 RTC pada skala sel 200 m (grid yang sama dengan webgis) untuk sel KONTROL non-padi:
hutan (WorldCover pohon >=95%) dan permukiman (>=50%), 2 Okt 2025 - 21 Des 2026. Hasil: data_sementara/kontrol_sel.npz.
Aturan seleksi (ditetapkan sebelum melihat hasil): maks 500 sel per jenis, diacak seed 7; sel yang juga berfraksi SEA-Rice >=20% dibuang.
"""
import os, importlib.util
from concurrent.futures import ThreadPoolExecutor, as_completed
_rd = os.path.dirname(importlib.util.find_spec("rasterio").origin)
os.environ["PROJ_LIB"] = os.environ["PROJ_DATA"] = os.path.join(_rd, "proj_data"); os.environ["GDAL_DATA"] = os.path.join(_rd, "gdal_data")
os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")
import numpy as np, rasterio
from rasterio.vrt import WarpedVRT
from rasterio.enums import Resampling
from rasterio.transform import from_origin
from rasterio.windows import Window
from pystac_client import Client
import planetary_computer as pc

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = [107.65, -6.65, 107.95, -6.35]; CELL = 0.0018; NC = 167; NR = 167
TR = from_origin(CORE[0], CORE[3], CELL, CELL)
cat = Client.open("https://planetarycomputer.microsoft.com/api/stac/v1")

with rasterio.open(os.path.join(B, "data_sementara", "sea_rice_ci10_ubin", "ci10_35.tif")) as ds:
    t = ds.transform; k = CELL / abs(t.a)
    c0 = int((CORE[0] - t.c) / t.a); r0 = int((CORE[3] - t.f) / t.e)
    w = Window(c0, r0, int(NC * k) + 2, int(NR * k) + 2); sea = ds.read(1, window=w) > 0; ct = rasterio.windows.transform(w, t)
it = [i for i in cat.search(collections=["esa-worldcover"], bbox=CORE).items() if "2021" in i.id][0]
with rasterio.open(pc.sign(it.assets["map"].href)) as dw:
    H, W = sea.shape
    win = rasterio.windows.from_bounds(ct.c, ct.f + ct.e * H, ct.c + ct.a * W, ct.f, transform=dw.transform)
    wc = dw.read(1, window=win, out_shape=(H, W), resampling=Resampling.nearest)
tree = np.zeros((NR, NC)); built = np.zeros((NR, NC)); frs = np.zeros((NR, NC))
for r in range(NR):
    for c in range(NC):
        a, b, e, f = int(round(r * k)), int(round(c * k)), int(round((r + 1) * k)), int(round((c + 1) * k))
        q = wc[a:e, b:f]; s = sea[a:e, b:f]
        if q.size == 0: continue
        tree[r, c] = (q == 10).mean(); built[r, c] = (q == 50).mean(); frs[r, c] = s.mean()
rng = np.random.default_rng(7)
fo = np.where((tree.ravel() >= 0.95) & (frs.ravel() < 0.2))[0]
ur = np.where((built.ravel() >= 0.5) & (frs.ravel() < 0.2))[0]
print("kandidat hutan:", len(fo), "permukiman:", len(ur), flush=True)
fo = rng.permutation(fo)[:500]; ur = rng.permutation(ur)[:500]
idx = np.concatenate([fo, ur]); lab = np.array(["hutan"] * len(fo) + ["kota"] * len(ur))
print("dipakai:", len(fo), len(ur), flush=True)

items = list(cat.search(collections=["sentinel-1-rtc"], bbox=CORE, datetime="2025-10-01/2026-12-21").items())
items.sort(key=lambda i: i.properties["datetime"])
print("item:", len(items), flush=True)


def baca(i):
    href = pc.sign(i.assets["vh"].href)
    with rasterio.open(href) as src:
        with WarpedVRT(src, crs="EPSG:4326", transform=TR, width=NC, height=NR, resampling=Resampling.average,
                       src_nodata=-32768, nodata=np.nan) as v:
            arr = v.read(1).astype("float64")
    arr[(arr <= 0) | ~np.isfinite(arr)] = np.nan
    return i.properties["datetime"], i.properties.get("sat:orbit_state", "?")[0] + str(i.properties.get("sat:relative_orbit")), arr.ravel()[idx]


res = []
with ThreadPoolExecutor(max_workers=8) as ex:
    fut = {ex.submit(baca, i): i.id for i in items}
    for n, f in enumerate(as_completed(fut)):
        try: res.append(f.result())
        except Exception as e: print("gagal", fut[f], type(e).__name__, str(e)[:80], flush=True)
        if n % 10 == 0: print("selesai", n, flush=True)
res.sort(key=lambda x: x[0])
np.savez(os.path.join(B, "data_sementara", "kontrol_sel.npz"), tgl=np.array([r[0][:10] for r in res]), orb=np.array([r[1] for r in res]),
         M=np.array([r[2] for r in res]), lab=lab, idx=idx)
print("tersimpan", len(res), "item x", len(idx), "sel", flush=True)
