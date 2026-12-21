"""UJI EKSPLORASI: rata-rata VH hanya pada piksel padi 10 m di dalam sel 200 m (bukan seluruh sel). Tidak mengubah sel.json.

Per pengamatan Sentinel-1 RTC (VH, daya linear) pada grid 10 m (20x20 piksel per sel; sel sama dengan sel.json) disimpan
jumlah daya dan banyak piksel valid untuk empat himpunan piksel: (0) piksel padi SEA-Rice (>0), (1) semua piksel sel,
(2) subset acak 60 piksel per sel, (3) subset acak 200 piksel per sel. Himpunan 2-3 dipakai untuk kontrol non-padi
dengan jumlah piksel setara (derau rata-rata bergantung jumlah piksel). Lapisan statis: jumlah piksel padi, cropland,
permukiman, pohon (WorldCover 2021) per sel pada grid yang sama.
Keluaran: data_sementara/uji_piksel_padi.npz.  Pemakaian: python tools/uji_piksel_padi_ambil.py [--maks-item N] [--pekerja 4]
"""
import os, sys, time, argparse, datetime as dt
from concurrent.futures import ThreadPoolExecutor, as_completed
if os.name == "nt":
    import importlib.util
    _rd = os.path.dirname(importlib.util.find_spec("rasterio").origin)
    os.environ["PROJ_LIB"] = os.environ["PROJ_DATA"] = os.path.join(_rd, "proj_data"); os.environ["GDAL_DATA"] = os.path.join(_rd, "gdal_data")
os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")
import json
import numpy as np, rasterio
from rasterio.vrt import WarpedVRT
from rasterio.enums import Resampling
from rasterio.transform import from_origin
from pystac_client import Client
import planetary_computer as pc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser(); ap.add_argument("--maks-item", type=int, default=0); ap.add_argument("--pekerja", type=int, default=4)
ap.add_argument("--keluaran", default=os.path.join(ROOT, "data_sementara", "uji_piksel_padi.npz")); a = ap.parse_args()

m = json.load(open(os.path.join(ROOT, "webgis", "sel.json")))["meta"]
CORE, CELL, NR, NC = m["core"], m["cell"], m["nr"], m["nc"]
K = 20; H, W = NR * K, NC * K
TR = from_origin(CORE[0], CORE[3], CELL / K, CELL / K)
print(f"grid 10 m: {H}x{W}; sel {NR}x{NC}", flush=True)


def per_sel(x, dtype=np.float64):
    return x.reshape(NR, K, NC, K).sum(axis=(1, 3), dtype=dtype)


# ---- lapisan statis ----
with rasterio.open(os.path.join(ROOT, "data_sementara", "sea_rice_ci10_ubin", "ci10_35.tif")) as src:
    with WarpedVRT(src, crs="EPSG:4326", transform=TR, width=W, height=H, resampling=Resampling.nearest) as v:
        sea = v.read(1) > 0
cat = Client.open("https://planetarycomputer.microsoft.com/api/stac/v1")
wcit = [i for i in cat.search(collections=["esa-worldcover"], bbox=CORE).items() if "2021" in i.id][0]
with rasterio.open(pc.sign(wcit.assets["map"].href)) as src:
    with WarpedVRT(src, crs="EPSG:4326", transform=TR, width=W, height=H, resampling=Resampling.nearest) as v:
        wc = v.read(1)
n_padi = per_sel(sea, np.int32); n_crop = per_sel(wc == 40, np.int32); n_bgn = per_sel(wc == 50, np.int32); n_pohon = per_sel(wc == 10, np.int32)
print("piksel padi total", int(sea.sum()), "| sel dengan >=1 piksel padi", int((n_padi > 0).sum()), flush=True)
rng = np.random.default_rng(2027)
rank = rng.random((NR, NC, K * K)).argsort(axis=2).argsort(axis=2)   # peringkat acak per sel
to_img = lambda z: z.reshape(NR, NC, K, K).transpose(0, 2, 1, 3).reshape(H, W)
R60 = to_img(rank < 60); R200 = to_img(rank < 200)
MASKS = [sea, None, R60, R200]


# ---- pengamatan ----
hari_ini = np.datetime64(dt.date.today())
items = list(cat.search(collections=["sentinel-1-rtc"], bbox=CORE, datetime=f"2025-10-01/{hari_ini}").items())
items.sort(key=lambda i: i.properties["datetime"])
if a.maks_item: items = items[-a.maks_item:]
print("item katalog:", len(items), flush=True)


def baca(i):
    err = ""
    for coba in range(3):
        try:
            with rasterio.open(pc.sign(i.assets["vh"].href)) as src:
                with WarpedVRT(src, crs="EPSG:4326", transform=TR, width=W, height=H, resampling=Resampling.average,
                               src_nodata=-32768, nodata=np.nan) as v:
                    arr = v.read(1).astype("float32")
            valid = np.isfinite(arr) & (arr > 0)
            x = np.where(valid, arr, 0).astype("float32")
            S = np.zeros((4, NR, NC), "float64"); C = np.zeros((4, NR, NC), "int16")
            for j, mk in enumerate(MASKS):
                vm = valid if mk is None else (valid & mk)
                S[j] = per_sel(x * vm); C[j] = per_sel(vm, np.int32)
            return i.properties["datetime"][:10], i.properties.get("sat:orbit_state", "?")[0] + str(i.properties.get("sat:relative_orbit")), S, C
        except Exception as e:
            err = f"{type(e).__name__}: {str(e)[:70]}"; time.sleep(3 * (coba + 1))
    raise RuntimeError(err)


hasil, gagal = [], []
t0 = time.time()
with ThreadPoolExecutor(max_workers=a.pekerja) as ex:
    fut = {ex.submit(baca, i): i.id for i in items}
    for n, f in enumerate(as_completed(fut)):
        try: hasil.append(f.result())
        except Exception as e: gagal.append((fut[f], str(e)))
        if n % 5 == 0: print(f"selesai {n+1}/{len(items)} | {time.time()-t0:.0f} s", flush=True)
print(f"berhasil {len(hasil)} | gagal {len(gagal)}", flush=True)
for g in gagal: print("  gagal:", g, flush=True)
hasil.sort(key=lambda x: (x[0], x[1]))
np.savez_compressed(a.keluaran, tgl=np.array([h[0] for h in hasil]), orb=np.array([h[1] for h in hasil]),
                    S=np.array([h[2] for h in hasil]), C=np.array([h[3] for h in hasil]),
                    n_padi=n_padi, n_crop=n_crop, n_bgn=n_bgn, n_pohon=n_pohon, gagal=np.array([g[0] for g in gagal]))
print("tersimpan", a.keluaran, flush=True)
