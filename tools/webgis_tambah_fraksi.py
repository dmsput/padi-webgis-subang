"""Tambahkan komposisi per sel ke webgis/sel.json: f = % piksel SEA-Rice>0, c/b/t = % WorldCover cropland/permukiman/pohon (2021). Sumber sementara, tidak tervalidasi."""
import os, importlib.util, json
_rd = os.path.dirname(importlib.util.find_spec("rasterio").origin)
os.environ["PROJ_LIB"] = os.environ["PROJ_DATA"] = os.path.join(_rd, "proj_data"); os.environ["GDAL_DATA"] = os.path.join(_rd, "gdal_data")
import numpy as np, rasterio
from rasterio.windows import Window
from rasterio.enums import Resampling
from pystac_client import Client
import planetary_computer as pc
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = [107.65, -6.65, 107.95, -6.35]
D = json.load(open(os.path.join(B, "webgis", "sel.json"))); M = D["meta"]; NC, NR, CELL = M["nc"], M["nr"], M["cell"]
with rasterio.open(os.path.join(B, "data_sementara", "sea_rice_ci10_ubin", "ci10_35.tif")) as ds:
    t = ds.transform
    k = CELL / abs(t.a)   # piksel per sel (~20.04)
    c0 = int((CORE[0]-t.c)/t.a); r0 = int((CORE[3]-t.f)/t.e)
    w = Window(c0, r0, int(NC*k)+2, int(NR*k)+2); sea = ds.read(1, window=w) > 0; ct = rasterio.windows.transform(w, t)
cat = Client.open("https://planetarycomputer.microsoft.com/api/stac/v1")
it = [i for i in cat.search(collections=["esa-worldcover"], bbox=CORE).items() if "2021" in i.id][0]
with rasterio.open(pc.sign(it.assets["map"].href)) as dw:
    H, W = sea.shape
    win = rasterio.windows.from_bounds(ct.c, ct.f+ct.e*H, ct.c+ct.a*W, ct.f, transform=dw.transform)
    wc = dw.read(1, window=win, out_shape=(H, W), resampling=Resampling.nearest)
for key, rec in D["sel"].items():
    r, c = divmod(int(key), NC)
    a, b, e, f = int(round(r*k)), int(round(c*k)), int(round((r+1)*k)), int(round((c+1)*k))
    s = sea[a:e, b:f]; q = wc[a:e, b:f]
    rec["f"] = int(round(100*s.mean())); rec["c"] = int(round(100*(q == 40).mean()))
    rec["b"] = int(round(100*(q == 50).mean())); rec["t"] = int(round(100*(q == 10).mean()))
json.dump(D, open(os.path.join(B, "webgis", "sel.json"), "w"), separators=(",", ":"))
f = np.array([r["f"] for r in D["sel"].values()]); c = np.array([r["c"] for r in D["sel"].values()])
b = np.array([r["b"] for r in D["sel"].values()]); tt = np.array([r["t"] for r in D["sel"].values()])
print("sel", len(f))
for thr in (50, 70, 80, 90): print("f>=", thr, int((f >= thr).sum()))
print("c>=70:", int((c >= 70).sum()), "| b>10:", int((b > 10).sum()), "| t>10:", int((tt > 10).sum()), "| (f>=80 & c>=80):", int(((f >= 80) & (c >= 80)).sum()))
