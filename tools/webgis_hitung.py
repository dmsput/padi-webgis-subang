"""Prototipe webgis (EKSPLORASI, tidak tervalidasi): hitung grid 200 m dari VH Sentinel-1 RTC (Okt 2025 - Des 2026) di inti Subang.

Keluaran ke padi-webgis/webgis/: sel.json (metadata grid, tanggal, orbit, deret per sel) dan overlay.png (warna per sel).
Parameter di sini BELUM dikalibrasi dan BELUM dipra-registrasi: prominensi 4 dB, jarak minimum 48 hari, delta = 0.
"""
import os
import json
import importlib.util
from concurrent.futures import ThreadPoolExecutor, as_completed
_rd = os.path.dirname(importlib.util.find_spec("rasterio").origin)
os.environ["PROJ_LIB"] = os.path.join(_rd, "proj_data")
os.environ["PROJ_DATA"] = os.path.join(_rd, "proj_data")
os.environ["GDAL_DATA"] = os.path.join(_rd, "gdal_data")
os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")

import numpy as np
import rasterio
from rasterio.vrt import WarpedVRT
from rasterio.enums import Resampling
from rasterio.transform import from_origin
from rasterio.windows import Window
from scipy.signal import find_peaks
from pystac_client import Client
import planetary_computer as pc

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "webgis")
os.makedirs(OUT, exist_ok=True)
TILE = os.path.join(BASE, "data_sementara", "sea_rice_ci10_ubin", "ci10_35.tif")
CORE = [107.65, -6.65, 107.95, -6.35]
CELL = 0.0018  # derajat, ~200 m
NC = int(round((CORE[2] - CORE[0]) / CELL)); NR = int(round((CORE[3] - CORE[1]) / CELL))
TR = from_origin(CORE[0], CORE[3], CELL, CELL)
HARI_INI = np.datetime64("2026-12-21")
PROM, JARAK, DELTA = 4.0, 8, 0  # dB, langkah grid 6 hari, hari

# --- masker padi per sel (SEA-Rice > 0, fraksi >= 0,5) ---
with rasterio.open(TILE) as ds:
    t = ds.transform
    c0 = int((CORE[0] - t.c) / t.a); r0 = int((CORE[3] - t.f) / t.e)
    w = Window(c0, r0, int(NC * CELL / abs(t.a)) + 2, int(NR * CELL / abs(t.a)) + 2)
    a = ds.read(1, window=w) > 0
# peta ke grid sel dengan rata-rata blok (nearest di sumbu piksel)
rr = ((np.arange(NR) + 0.5) * CELL / abs(t.a)).astype(int)
cc = ((np.arange(NC) + 0.5) * CELL / abs(t.a)).astype(int)
k = int(CELL / abs(t.a) / 2)  # setengah lebar sel dalam piksel
frac = np.zeros((NR, NC))
for i, r in enumerate(rr):
    for j, c in enumerate(cc):
        blok = a[max(r - k, 0):r + k, max(c - k, 0):c + k]
        frac[i, j] = blok.mean() if blok.size else 0
RICE = frac >= 0.5
print("grid", NR, "x", NC, "| sel padi (>=0.5):", int(RICE.sum()), flush=True)

# --- ambil VH ---
cat = Client.open("https://planetarycomputer.microsoft.com/api/stac/v1")
items = list(cat.search(collections=["sentinel-1-rtc"], bbox=CORE, datetime="2025-10-01/2026-12-21").items())
items.sort(key=lambda i: i.properties["datetime"])
print("item:", len(items), flush=True)


def baca(it):
    href = pc.sign(it.assets["vh"].href)
    with rasterio.open(href) as src:
        with WarpedVRT(src, crs="EPSG:4326", transform=TR, width=NC, height=NR, resampling=Resampling.average,
                       src_nodata=-32768, nodata=np.nan) as v:
            arr = v.read(1).astype("float64")
    arr[(arr <= 0) | ~np.isfinite(arr)] = np.nan
    return it.properties["datetime"], it.properties.get("sat:orbit_state", "?")[0] + str(it.properties.get("sat:relative_orbit")), arr


res = []
with ThreadPoolExecutor(max_workers=6) as ex:
    fut = {ex.submit(baca, it): it.id for it in items}
    for n, f in enumerate(as_completed(fut)):
        try:
            res.append(f.result())
        except Exception as e:
            print("gagal", fut[f], type(e).__name__, str(e)[:80], flush=True)
        if n % 10 == 0:
            print("selesai", n, flush=True)
res.sort(key=lambda x: x[0])
tgl = [r[0][:10] for r in res]
orb = np.array([r[1] for r in res])
M = np.array([r[2] for r in res]).reshape(len(res), -1)  # item x sel
td = np.array(tgl, dtype="datetime64[D]")
tint = (td - td.min()).astype(int)
print("tersimpan array", M.shape, "| tanggal", tgl[0], "..", tgl[-1], "| orbit", {o: int((orb == o).sum()) for o in sorted(set(orb))}, flush=True)

DB = 10 * np.log10(M)
REL = np.full_like(DB, np.nan)
for o in sorted(set(orb)):
    idx = np.where(orb == o)[0]
    with np.errstate(all="ignore"):
        med = np.nanmedian(DB[idx], axis=0)
    REL[idx] = DB[idx] - med

GRID = np.arange(tint.min(), tint.max() + 1, 6)
idx_rice = np.where(RICE.ravel())[0]
hasil = {}
sig = []
for p in idx_rice:
    v = np.isfinite(REL[:, p])
    if v.sum() < 15:
        continue
    x = tint[v]; y = REL[v, p]
    ys = np.array([np.median(y[max(0, i - 1):i + 2]) for i in range(len(y))])
    g = np.interp(GRID, x, ys)
    pk, _ = find_peaks(-g, prominence=PROM, distance=JARAK)
    pk = [q for q in pk if 2 <= q <= len(GRID) - 3]
    n120 = int((v & (tint >= tint.max() - 120)).sum())
    last_obs = str(td[v][-1])
    rec = {"n": int(v.sum()), "n120": n120, "ultimo": last_obs,
           "seri": [None if not np.isfinite(z) else int(round(z * 100)) for z in REL[:, p]]}
    if len(pk) and n120 >= 8:
        d_min = td.min() + int(GRID[pk[-1]]) + DELTA
        rec["min"] = str(d_min)
        rec["hari"] = int((HARI_INI - d_min).astype(int))
    hasil[int(p)] = rec

# --- warna ---
def kelas(h):
    if h is None: return 0
    if h <= 40: return 1      # vegetatif-1
    if h <= 64: return 2      # vegetatif-2
    if h <= 96: return 3      # generatif-1
    if h <= 130: return 4     # generatif-2 / menjelang panen
    return 5                  # kemungkinan panen/bera

WARNA = {0: (150, 150, 150, 170), 1: (166, 217, 106, 200), 2: (26, 152, 80, 200), 3: (253, 174, 97, 200), 4: (215, 48, 39, 200), 5: (116, 106, 94, 200)}
from PIL import Image
img = np.zeros((NR, NC, 4), dtype=np.uint8)
kls = np.full(NR * NC, -1)
for p, rec in hasil.items():
    kls[p] = kelas(rec.get("hari"))
    img[p // NC, p % NC] = WARNA[kls[p]]
Image.fromarray(img, "RGBA").resize((NC * 4, NR * 4), Image.NEAREST).save(os.path.join(OUT, "overlay.png"))
for p in hasil:
    hasil[p]["k"] = int(kls[p])

ringkas = {k: int((kls == k).sum()) for k in range(0, 6)}
print("sel padi dengan deret:", len(hasil), "| kelas:", ringkas, flush=True)
meta = {"core": CORE, "cell": CELL, "nr": NR, "nc": NC, "tgl": tgl, "orb": orb.tolist(), "hari_ini": str(HARI_INI),
        "prom": PROM, "delta": DELTA, "ringkas": ringkas, "terakhir_data": tgl[-1]}
with open(os.path.join(OUT, "sel.json"), "w") as f:
    json.dump({"meta": meta, "sel": {str(k): v for k, v in hasil.items()}}, f, separators=(",", ":"))
print("ukuran sel.json MB:", round(os.path.getsize(os.path.join(OUT, "sel.json")) / 1e6, 2), flush=True)
