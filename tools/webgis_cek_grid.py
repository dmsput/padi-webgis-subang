"""Uji eksplorasi: apakah grid webgis bergeser terhadap tutupan lahan, atau masker SEA-Rice sendiri yang tidak cocok dengan citra?"""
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
with rasterio.open(os.path.join(B, "data_sementara", "sea_rice_ci10_ubin", "ci10_35.tif")) as ds:
    t = ds.transform
    c0 = int((CORE[0]-t.c)/t.a); r0 = int((CORE[3]-t.f)/t.e); n = int(0.30/abs(t.a))
    w = Window(c0, r0, n, n); sea = ds.read(1, window=w) > 0; ct = rasterio.windows.transform(w, t)
cat = Client.open("https://planetarycomputer.microsoft.com/api/stac/v1")
it = [i for i in cat.search(collections=["esa-worldcover"], bbox=CORE).items() if "2021" in i.id][0]
with rasterio.open(pc.sign(it.assets["map"].href)) as dw:
    win = rasterio.windows.from_bounds(ct.c, ct.f+ct.e*n, ct.c+ct.a*n, ct.f, transform=dw.transform)
    wc = dw.read(1, window=win, out_shape=(n, n), resampling=Resampling.nearest)
crop = wc == 40
print("piksel SEA-padi:", int(sea.sum()), "| WC cropland:", int(crop.sum()))
print("Offset (baris, kolom piksel ~10 m) -> % piksel padi yang jatuh di cropland WC:")
best = None
for dr in range(-20, 21, 4):
    row = []
    for dc in range(-20, 21, 4):
        s = np.roll(np.roll(sea, dr, 0), dc, 1)[30:-30, 30:-30]; c = crop[30:-30, 30:-30]
        v = (s & c).sum() / max(s.sum(), 1); row.append(v)
        if best is None or v > best[0]: best = (v, dr, dc)
    print(f"{dr:4d}", " ".join(f"{x*100:3.0f}" for x in row))
print("terbaik (frac, dr, dc):", best, "| tanpa geser:", (sea & crop).sum() / sea.sum())
# per sel 200 m: komposisi WC untuk sel yang dipetakan
D = json.load(open(os.path.join(B, "webgis", "sel.json"))); NC = D["meta"]["nc"]; S = D["sel"]
k = int(round(0.0018/abs(t.a)))
comp = {40: [], 50: [], 10: [], 80: [], 30: [], 20: []}
for p in map(int, S.keys()):
    r, c = divmod(p, NC); a = r*k; b = c*k
    blok = wc[a:a+k, b:b+k]
    if blok.size == 0: continue
    for key in comp: comp[key].append((blok == key).mean())
for key, nm in {40: "cropland", 50: "permukiman", 10: "pohon", 80: "air", 30: "rumput", 20: "semak"}.items():
    v = np.array(comp[key]); print(f"sel dipetakan: {nm}: rata-rata {v.mean()*100:.0f}% | sel dgn >50% {np.mean(v>0.5)*100:.0f}% | sel dgn >20% {np.mean(v>0.2)*100:.0f}%")
