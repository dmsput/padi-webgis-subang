"""Seberapa banyak lahan sawah/cropland (menurut tutupan lahan) yang tidak tertutup grid dashboard?

Per sel 200 m di inti Subang (grid yang sama dengan webgis/sel.json):
  f   = % piksel SEA-Rice-Ci10 (>0)   -> dasar masker dashboard
  wcC = % cropland ESA WorldCover 2021 (kelas 40)
  ioC = % crops Impact Observatory LULC 2021 (kelas 5)
Kelompok penyebab sel cropland yang tidak tampil di dashboard dihitung terpisah.
Eksplorasi: WorldCover/IO-LULC sendiri bukan kebenaran lapangan. Keluaran: data_sementara/omisi_masker.npz + ringkasan.
"""
import os, importlib.util, json
_rd = os.path.dirname(importlib.util.find_spec("rasterio").origin)
os.environ["PROJ_LIB"] = os.environ["PROJ_DATA"] = os.path.join(_rd, "proj_data"); os.environ["GDAL_DATA"] = os.path.join(_rd, "gdal_data")
import numpy as np, rasterio
from rasterio.windows import Window
from rasterio.enums import Resampling
from pystac_client import Client
import planetary_computer as pc

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(B, "webgis", "sel.json"))); M = D["meta"]; S = D["sel"]
NC, NR, CELL = M["nc"], M["nr"], M["cell"]; CORE = M["core"]

with rasterio.open(os.path.join(B, "data_sementara", "sea_rice_ci10_ubin", "ci10_35.tif")) as ds:
    t = ds.transform
    c0 = int((CORE[0]-t.c)/t.a); r0 = int((CORE[3]-t.f)/t.e); n = int(round((CORE[2]-CORE[0])/abs(t.a)))
    w = Window(c0, r0, n, n); sea_raw = ds.read(1, window=w); ct = rasterio.windows.transform(w, t)
    vals, cnt = np.unique(sea_raw, return_counts=True); print("nilai piksel SEA-Rice di inti:", dict(zip(vals.tolist(), cnt.tolist())))
sea = sea_raw > 0
cat = Client.open("https://planetarycomputer.microsoft.com/api/stac/v1")
def baca(koleksi, aset, **kw):
    it = [i for i in cat.search(collections=[koleksi], bbox=CORE, **kw).items() if koleksi != "esa-worldcover" or "2021" in i.id][0]
    with rasterio.open(pc.sign(it.assets[aset].href)) as dw:
        from rasterio.warp import transform_bounds
        x0, y0, x1, y1 = transform_bounds("EPSG:4326", dw.crs, ct.c, ct.f+ct.e*n, ct.c+ct.a*n, ct.f)
        win = rasterio.windows.from_bounds(x0, y0, x1, y1, transform=dw.transform)
        return dw.read(1, window=win, out_shape=(n, n), resampling=Resampling.nearest, boundless=True, fill_value=0)
wc = baca("esa-worldcover", "map"); io = baca("io-lulc-annual-v02", "data", datetime="2021-01-01/2021-12-31")
k = int(round(CELL/abs(t.a)))
def frac(a):
    h = (a.shape[0]//k)*k
    return a[:h, :h].reshape(h//k, k, h//k, k).mean(axis=(1, 3))
f = frac(sea); wcC = frac(wc == 40); wcB = frac(wc == 50); wcT = frac(wc == 10); ioC = frac(io == 5)
nr, nc = f.shape; print("grid:", nr, "x", nc, "| meta:", NR, "x", NC)
shown = np.zeros((nr, nc), bool); inmask = np.zeros((nr, nc), bool)
for p, r in S.items():
    rr, cc = divmod(int(p), NC)
    if rr < nr and cc < nc:
        inmask[rr, cc] = True
        shown[rr, cc] = r["f"] >= 90 and r["b"] <= 10 and r["t"] <= 10
tot = nr*nc
crop = (wcC >= .5)                                 # sel yang mayoritas cropland menurut WorldCover
print(f"\nsel total {tot} | masker dashboard {inmask.sum()} | tampil (filter bawaan) {shown.sum()}")
print(f"sel cropland WorldCover (>=50%): {crop.sum()}  | irisan dengan sel TAMPIL: {(crop & shown).sum()} ({(crop & shown).sum()/crop.sum():.0%})")
print("\nAlasan sel cropland (WC>=50%) tidak tampil:")
a = crop & ~shown
print("  a) di masker SEA tapi tersaring (fraksi<90 / permukiman / pohon >10%):", int((a & inmask).sum()))
print("  b) TIDAK ada di masker SEA sama sekali (SEA-Rice melewatkan):", int((a & ~inmask).sum()))
b = crop & ~inmask
print(f"     dari b): IO-LULC crops >=50% juga: {int((b & (ioC >= .5)).sum())} | fraksi SEA median {np.median(f[b]):.2f}")
print(f"     dari b): fraksi SEA 0: {int((b & (f == 0)).sum())} | 0<f<.5: {int((b & (f > 0) & (f < .5)).sum())}")
sel_t = shown
print(f"\nSel TAMPIL tetapi WorldCover cropland <50%: {int((shown & ~crop).sum())} ({(shown & ~crop).sum()/shown.sum():.0%} dari tampil)")
np.savez_compressed(os.path.join(B, "data_sementara", "omisi_masker.npz"), f=f, wcC=wcC, ioC=ioC, wcB=wcB, wcT=wcT, shown=shown, inmask=inmask)
print("tersimpan")
# daftar statis untuk dashboard: cropland WorldCover (>=50%) yang TIDAK ada di masker SEA-Rice (indeks = baris*NC + kolom)
luar = np.flatnonzero((crop & ~inmask).ravel()).tolist()
json.dump({"sumber": "ESA WorldCover 2021 cropland >=50% per sel 200 m, tidak masuk masker SEA-Rice-Ci10 (fraksi padi <50%)",
           "catatan": "Tutupan lahan, bukan bukti sawah; belum divalidasi", "nc": NC, "idx": luar},
          open(os.path.join(B, "webgis", "tak_tercakup.json"), "w"), separators=(",", ":"))
print("tak_tercakup.json:", len(luar), "sel")
