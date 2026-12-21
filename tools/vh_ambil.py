"""Eksplorasi (BUKAN validasi): ambil deret VH Sentinel-1 RTC 2024 pada piksel sampel di blok padi (masker SEA-Rice sementara) dan blok kontrol.

Blok 200x200 piksel SEA-Rice (~2 km) di inti Subang:
 - padi: fraksi padi >= 0,8 (nilai SEA-Rice > 0)
 - kontrol hutan: WorldCover kelas 10 >= 0,95
 - kontrol permukiman: WorldCover kelas 50 >= 0,5
Per blok 120 piksel acak (padi: hanya piksel padi), nilai VH = rata-rata 3x3 (daya linear, nodata dibuang) -> dB.
Hasil disimpan ke data_sementara/vh_2024.npz untuk dianalisis ulang tanpa mengambil data lagi.
"""
import os
import importlib.util
from concurrent.futures import ThreadPoolExecutor, as_completed
_rd = os.path.dirname(importlib.util.find_spec("rasterio").origin)
os.environ["PROJ_LIB"] = os.path.join(_rd, "proj_data")
os.environ["PROJ_DATA"] = os.path.join(_rd, "proj_data")
os.environ["GDAL_DATA"] = os.path.join(_rd, "gdal_data")
os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")

import numpy as np
import rasterio
from rasterio.windows import Window
from rasterio.enums import Resampling
from rasterio.warp import transform
from pystac_client import Client
import planetary_computer as pc

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TILE = os.path.join(BASE, "data_sementara", "sea_rice_ci10_ubin", "ci10_35.tif")
CORE = [107.65, -6.65, 107.95, -6.35]
BLK = 200
rng = np.random.default_rng(2024)
cat = Client.open("https://planetarycomputer.microsoft.com/api/stac/v1")

# --- 1. blok ---
with rasterio.open(TILE) as ds:
    t = ds.transform
    c0 = int((CORE[0] - t.c) / t.a); c1 = int((CORE[2] - t.c) / t.a)
    r0 = int((CORE[3] - t.f) / t.e); r1 = int((CORE[1] - t.f) / t.e)
    sea = ds.read(1, window=Window(c0, r0, c1 - c0, r1 - r0))
    ct = rasterio.windows.transform(Window(c0, r0, c1 - c0, r1 - r0), t)
H, W = sea.shape
wc_item = [i for i in cat.search(collections=["esa-worldcover"], bbox=CORE).items() if "2021" in i.id][0]
with rasterio.open(pc.sign(wc_item.assets["map"].href)) as dw:
    # baca WorldCover pada grid yang sama dengan SEA-Rice (nearest)
    left, top = ct.c, ct.f
    right, bottom = ct.c + ct.a * W, ct.f + ct.e * H
    win = rasterio.windows.from_bounds(left, bottom, right, top, transform=dw.transform)
    wc = dw.read(1, window=win, out_shape=(H, W), resampling=Resampling.nearest)

blocks = []
for bi in range(0, H - BLK + 1, BLK):
    for bj in range(0, W - BLK + 1, BLK):
        s = sea[bi:bi + BLK, bj:bj + BLK]; w = wc[bi:bi + BLK, bj:bj + BLK]
        blocks.append((bi, bj, float((s > 0).mean()), float((w == 10).mean()), float((w == 50).mean())))
padi_b = [b for b in blocks if b[2] >= 0.8]
hutan_b = [b for b in blocks if b[3] >= 0.95]
kota_b = [b for b in blocks if b[4] >= 0.5]
print("blok total", len(blocks), "| padi>=0.8:", len(padi_b), "| hutan:", len(hutan_b), "| permukiman:", len(kota_b), flush=True)


def pilih(lst, k):
    if not lst:
        return []
    idx = rng.permutation(len(lst))[:k]
    return [lst[i] for i in idx]


pilihan = [("padi", b) for b in pilih(padi_b, 6)] + [("hutan", b) for b in pilih(hutan_b, 2)] + [("kota", b) for b in pilih(kota_b, 2)]
pts_lon, pts_lat, label, blok_id = [], [], [], []
for k, (jenis, (bi, bj, *_)) in enumerate(pilihan):
    s = sea[bi:bi + BLK, bj:bj + BLK]
    rr, cc = np.where(s > 0) if jenis == "padi" else np.where(np.ones_like(s, dtype=bool))
    sel = rng.permutation(len(rr))[:120]
    for i in sel:
        rrow, ccol = bi + rr[i], bj + cc[i]
        pts_lon.append(ct.c + (ccol + 0.5) * ct.a); pts_lat.append(ct.f + (rrow + 0.5) * ct.e)
        label.append(jenis); blok_id.append(k)
pts_lon = np.array(pts_lon); pts_lat = np.array(pts_lat)
label = np.array(label); blok_id = np.array(blok_id)
print("piksel sampel:", len(label), {j: int((label == j).sum()) for j in set(label)}, flush=True)

# --- 2. item S1 RTC 2024 ---
bb = [pts_lon.min() - 0.01, pts_lat.min() - 0.01, pts_lon.max() + 0.01, pts_lat.max() + 0.01]
items = list(cat.search(collections=["sentinel-1-rtc"], bbox=bb, datetime="2024-01-01/2024-12-31").items())
items.sort(key=lambda i: i.properties["datetime"])
print("item RTC 2024:", len(items), flush=True)


def baca_item(it):
    href = pc.sign(it.assets["vh"].href)
    out = np.full(len(pts_lon), np.nan)
    with rasterio.open(href) as ds:
        xs, ys = transform("EPSG:4326", ds.crs, pts_lon.tolist(), pts_lat.tolist())
        tt = ds.transform
        c = ((np.asarray(xs) - tt.c) / tt.a).astype(int)
        r = ((np.asarray(ys) - tt.f) / tt.e).astype(int)
        ok = (r >= 1) & (r < ds.height - 1) & (c >= 1) & (c < ds.width - 1)
        for b in np.unique(blok_id):
            m = ok & (blok_id == b)
            if not m.any():
                continue
            ra, rb, ca, cb = r[m].min() - 1, r[m].max() + 2, c[m].min() - 1, c[m].max() + 2
            a = ds.read(1, window=Window(ca, ra, cb - ca, rb - ra)).astype("float64")
            a[(a <= 0) | ~np.isfinite(a)] = np.nan
            for i in np.where(m)[0]:
                p = a[r[i] - ra - 1:r[i] - ra + 2, c[i] - ca - 1:c[i] - ca + 2]
                if np.isfinite(p).sum() >= 5:
                    out[i] = np.nanmean(p)
    return it.properties["datetime"], it.properties.get("sat:orbit_state"), it.properties.get("sat:relative_orbit"), out


res = []
with ThreadPoolExecutor(max_workers=8) as ex:
    futs = {ex.submit(baca_item, it): it.id for it in items}
    for n, f in enumerate(as_completed(futs)):
        try:
            res.append(f.result())
        except Exception as e:
            print("gagal", futs[f], type(e).__name__, str(e)[:70], flush=True)
        if n % 10 == 0:
            print("selesai", n, flush=True)

res.sort(key=lambda x: x[0])
tgl = np.array([r[0][:19] for r in res])
orb = np.array([f"{r[1][:1]}{r[2]}" for r in res])
M = np.array([r[3] for r in res])  # item x piksel (linear)
np.savez(os.path.join(BASE, "data_sementara", "vh_2024.npz"), tgl=tgl, orb=orb, M=M, label=label, blok=blok_id, lon=pts_lon, lat=pts_lat)
print("tersimpan:", M.shape, "orbit:", {o: int((orb == o).sum()) for o in sorted(set(orb))}, flush=True)
print("fraksi data valid per jenis:", {j: float(np.isfinite(M[:, label == j]).mean()) for j in set(label)})
