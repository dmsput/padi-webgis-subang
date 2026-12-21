"""Perbarui webgis/sel.json dari katalog terbuka (Planetary Computer sentinel-1-rtc). EKSPLORASI, tidak tervalidasi.

Menghitung ulang seluruh deret VH untuk daftar sel yang SUDAH ada di sel.json (masker dan fraksi f/c/b/t dipertahankan),
menormalkan per orbit, menjalankan detektor kausal (D dari meta), dan menulis ulang sel.json.
Pengaman: tidak menulis bila (a) <90% item berhasil dibaca, (b) tidak ada item baru dibanding sel.json (kecuali --paksa),
atau (c) jumlah sel berevent turun drastis (<50% dari sebelumnya).
Pemakaian: python tools/perbarui.py [--maks-item N] [--keluaran jalur.json] [--paksa] [--mulai 2025-10-01]
"""
import os, sys, json, time, argparse, datetime as dt
from concurrent.futures import ThreadPoolExecutor, as_completed

if os.name == "nt":  # PROJ sistem Windows lama merusak proj.db; pakai bawaan rasterio
    import importlib.util
    _rd = os.path.dirname(importlib.util.find_spec("rasterio").origin)
    os.environ["PROJ_LIB"] = os.environ["PROJ_DATA"] = os.path.join(_rd, "proj_data"); os.environ["GDAL_DATA"] = os.path.join(_rd, "gdal_data")
os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")

import numpy as np
import rasterio
from rasterio.vrt import WarpedVRT
from rasterio.enums import Resampling
from rasterio.transform import from_origin
from pystac_client import Client
import planetary_computer as pc

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deteksi_kausal import event_kausal

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument("--maks-item", type=int, default=0, help="batasi ke N item terbaru (uji asap)")
ap.add_argument("--keluaran", default=os.path.join(ROOT, "webgis", "sel.json"))
ap.add_argument("--paksa", action="store_true")
ap.add_argument("--mulai", default="2025-10-01")
ap.add_argument("--pekerja", type=int, default=6)
a = ap.parse_args()

SEL = os.path.join(ROOT, "webgis", "sel.json")
D = json.load(open(SEL)); m = D["meta"]; S = D["sel"]
CORE, CELL, NR, NC = m["core"], m["cell"], m["nr"], m["nc"]
DTHR = float(m.get("detektor", {}).get("D", 4.0))
TR = from_origin(CORE[0], CORE[3], CELL, CELL)
idx = np.array(sorted(int(k) for k in S.keys()))
hari_ini = np.datetime64(dt.date.today())
print(f"sel: {len(idx)} | D={DTHR} | sampai {hari_ini} | keluaran: {a.keluaran}", flush=True)

cat = Client.open("https://planetarycomputer.microsoft.com/api/stac/v1")
items = list(cat.search(collections=["sentinel-1-rtc"], bbox=CORE, datetime=f"{a.mulai}/{hari_ini}").items())
items.sort(key=lambda i: i.properties["datetime"])
if a.maks_item: items = items[-a.maks_item:]
print("item katalog:", len(items), flush=True)


def baca(i):
    for coba in range(3):
        try:
            href = pc.sign(i.assets["vh"].href)
            with rasterio.open(href) as src:
                with WarpedVRT(src, crs="EPSG:4326", transform=TR, width=NC, height=NR, resampling=Resampling.average,
                               src_nodata=-32768, nodata=np.nan) as v:
                    arr = v.read(1).astype("float64")
            arr[(arr <= 0) | ~np.isfinite(arr)] = np.nan
            return i.properties["datetime"][:10], i.properties.get("sat:orbit_state", "?")[0] + str(i.properties.get("sat:relative_orbit")), arr.ravel()[idx]
        except Exception as e:
            err = f"{type(e).__name__}: {str(e)[:60]}"
            time.sleep(3 * (coba + 1))
    raise RuntimeError(err)


hasil, gagal = [], []
with ThreadPoolExecutor(max_workers=a.pekerja) as ex:
    fut = {ex.submit(baca, i): i.id for i in items}
    for n, f in enumerate(as_completed(fut)):
        try: hasil.append(f.result())
        except Exception as e: gagal.append((fut[f], str(e)))
        if n % 10 == 0: print("selesai", n, flush=True)
print(f"berhasil {len(hasil)} | gagal {len(gagal)}", flush=True)
for g in gagal: print("  gagal:", g[0], "|", g[1], flush=True)

# --- pengaman ---
if not a.maks_item:
    if len(items) == 0 or len(hasil) < 0.9 * len(items):
        sys.exit("BATAL: <90% item terbaca; sel.json tidak diubah")
    if not a.paksa and len(hasil) <= len(m["tgl"]) and max(h[0] for h in hasil) <= m["terakhir_data"]:
        print("Tidak ada pengamatan baru; sel.json tidak diubah."); sys.exit(0)

hasil.sort(key=lambda x: (x[0], x[1]))
tgl = [h[0] for h in hasil]; orb = np.array([h[1] for h in hasil]); M = np.array([h[2] for h in hasil])
tg = np.array(tgl, dtype="datetime64[D]"); t = (tg - tg.min()).astype(int)
DB = 10 * np.log10(M); REL = np.full_like(DB, np.nan)
for o in sorted(set(orb)):
    i = np.where(orb == o)[0]
    with np.errstate(all="ignore"):
        REL[i] = DB[i] - np.nanmedian(DB[i], axis=0)


def kelas(h):
    return 0 if h is None else 1 if h <= 40 else 2 if h <= 64 else 3 if h <= 96 else 4 if h <= 130 else 5


baru, ringkas, nber = {}, {k: 0 for k in range(6)}, 0
for j, p in enumerate(idx):
    lama = S[str(int(p))]
    y = REL[:, j]
    rec = {k: lama[k] for k in ("f", "c", "b", "t") if k in lama}
    rec["n"] = int(np.isfinite(y).sum())
    rec["n120"] = int((np.isfinite(y) & (t >= t.max() - 120)).sum())
    rec["ultimo"] = str(tg[np.isfinite(y)][-1]) if np.isfinite(y).any() else None
    rec["seri"] = [None if not np.isfinite(z) else int(round(z * 100)) for z in y]
    ev, tt = event_kausal(t, y, DTHR) if np.isfinite(y).sum() >= 15 else ([], t)
    rec["nev"] = len(ev)
    if ev:
        last = tg.min() + np.timedelta64(int(tt[ev[-1]]), "D"); h = int((hari_ini - last).astype(int))
        rec["ev"] = str(last); rec["evh"] = h; rec["k"] = kelas(h); nber += 1
    else:
        rec["k"] = 0
    ringkas[rec["k"]] += 1
    baru[str(int(p))] = rec

if not a.maks_item and not a.paksa:
    lama_ber = sum(1 for r in S.values() if r.get("nev", 0) > 0)
    if nber < 0.5 * lama_ber:
        sys.exit(f"BATAL: sel berevent turun drastis ({lama_ber} -> {nber}); sel.json tidak diubah")

m2 = dict(m)
m2.update({"tgl": tgl, "orb": orb.tolist(), "hari_ini": str(hari_ini), "terakhir_data": tgl[-1],
           "ringkas": {str(k): v for k, v in ringkas.items()}, "detektor": {"jenis": "kausal", "D": DTHR, "W": 36, "R": 3},
           "hilang": [g[0] for g in gagal], "diperbarui_otomatis": True})
os.makedirs(os.path.dirname(a.keluaran), exist_ok=True)
json.dump({"meta": m2, "sel": baru}, open(a.keluaran, "w"), separators=(",", ":"))
print(f"tersimpan {a.keluaran} | pengamatan {len(tgl)} ({tgl[0]}..{tgl[-1]}) | sel berevent {nber} | kelas {ringkas}", flush=True)
