"""G1-c: uji isi Sentinel-1 RTC (Planetary Computer) di Subang.
1) Kalibrasi/satuan: median VH dan VV (dB = 10 log10 daya linear) di laut dan hutan.
2) Orbit: jumlah tanggal 2024 per orbit relatif/arah yang menutup titik dataran.
3) Siklus VH pada titik dataran acak (BUKAN sawah tervalidasi, tanpa LBS): rentang dB tahunan, jumlah minimum lokal, bulan minimum.
"""
import os
import importlib.util
_rd = os.path.dirname(importlib.util.find_spec("rasterio").origin)
os.environ["PROJ_LIB"] = os.path.join(_rd, "proj_data")
os.environ["PROJ_DATA"] = os.path.join(_rd, "proj_data")
os.environ["GDAL_DATA"] = os.path.join(_rd, "gdal_data")
os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")

import collections
import numpy as np
import rasterio
from rasterio.windows import Window
from rasterio.warp import transform
from pystac_client import Client
import planetary_computer as pc

PC = "https://planetarycomputer.microsoft.com/api/stac/v1"
cat = Client.open(PC)
rng = np.random.default_rng(7)

REF = {"laut": (107.85, -6.12), "hutan": (107.62, -6.74)}
# titik dataran utara Subang (acak, seed tetap); belum disaring sebagai sawah
pts = [(float(rng.uniform(107.60, 108.00)), float(rng.uniform(-6.45, -6.30))) for _ in range(24)]


def db(a):
    a = np.asarray(a, dtype="float64")
    a = np.where(a > 0, a, np.nan)
    return 10 * np.log10(a)


def baca_titik(href, lonlat, half=1):
    out = []
    with rasterio.open(href) as ds:
        xs, ys = transform("EPSG:4326", ds.crs, [p[0] for p in lonlat], [p[1] for p in lonlat])
        for x, y in zip(xs, ys):
            r, c = ds.index(x, y)
            if r < half or c < half or r >= ds.height - half or c >= ds.width - half:
                out.append(np.nan); continue
            a = ds.read(1, window=Window(c - half, r - half, 2 * half + 1, 2 * half + 1))
            out.append(float(np.nanmean(a)))
    return out


# 1) kalibrasi: satu tanggal 2024 yang menutup laut dan hutan
s = cat.search(collections=["sentinel-1-rtc"], bbox=[107.5, -6.8, 108.05, -6.1], datetime="2024-06-01/2024-06-30")
its = list(s.items())
print("RTC Juni 2024 item:", len(its))
if its:
    it0 = its[0]
    print("item contoh:", it0.id, {k: it0.properties.get(k) for k in ("sat:orbit_state", "sat:relative_orbit", "platform", "sar:instrument_mode", "sar:polarizations")})
    print("aset:", list(it0.assets.keys()))
for it in its[:6]:
    for nama, p in REF.items():
        try:
            vh = baca_titik(pc.sign(it.assets["vh"].href), [p])[0]
            vv = baca_titik(pc.sign(it.assets["vv"].href), [p])[0]
            print(f"  {it.properties['datetime'][:10]} orbit {it.properties.get('sat:orbit_state')}-{it.properties.get('sat:relative_orbit')} {nama}: VH={10*np.log10(vh) if vh and vh>0 else float('nan'):.1f} dB  VV={10*np.log10(vv) if vv and vv>0 else float('nan'):.1f} dB (linear VH={vh:.4g})")
        except Exception as e:
            print("  gagal", nama, type(e).__name__, str(e)[:70])

# 2) orbit 2024 yang menutup titik dataran
s = cat.search(collections=["sentinel-1-rtc"], bbox=[107.60, -6.45, 108.00, -6.30], datetime="2024-01-01/2024-12-31")
its = list(s.items())
cnt = collections.Counter((i.properties.get("sat:orbit_state"), i.properties.get("sat:relative_orbit")) for i in its)
print("\nitem RTC 2024 per (arah, orbit):", dict(cnt))

# 3) siklus VH di orbit paling padat
(orb, n) = cnt.most_common(1)[0]
sel = sorted([i for i in its if (i.properties.get("sat:orbit_state"), i.properties.get("sat:relative_orbit")) == orb], key=lambda i: i.properties["datetime"])
print(f"orbit dipakai: {orb}, tanggal={len(sel)}")
ts = []
for it in sel:
    try:
        ts.append((it.properties["datetime"][:10], baca_titik(pc.sign(it.assets["vh"].href), pts)))
    except Exception as e:
        print("gagal", it.id, type(e).__name__, str(e)[:60])
tgl = [t[0] for t in ts]
M = np.array([t[1] for t in ts], dtype=float)  # tanggal x titik (linear)
D = db(M)
print("\ntitik | rentang VH dB (p5-p95) | nilai min dB | tanggal min | jumlah minimum lokal >3 dB dari sekitar")
for j in range(D.shape[1]):
    v = D[:, j]
    if np.isnan(v).all():
        continue
    p5, p95 = np.nanpercentile(v, 5), np.nanpercentile(v, 95)
    k = int(np.nanargmin(v))
    # minimum lokal sederhana pada deret yang dihaluskan 3-titik
    vs = np.convolve(np.nan_to_num(v, nan=np.nanmean(v)), np.ones(3) / 3, mode="same")
    mins = [i for i in range(2, len(vs) - 2) if vs[i] < vs[i-1] and vs[i] < vs[i+1] and (min(vs[i-2], vs[i+2]) - vs[i]) > 3]
    print(f"{j:5d} | {p5:6.1f} .. {p95:6.1f} | {np.nanmin(v):6.1f} | {tgl[k]} | {len(mins)} ({','.join(tgl[i][5:] for i in mins)})")
print("\nMedian rentang p5-p95 seluruh titik:", np.nanmedian([np.nanpercentile(D[:, j], 95) - np.nanpercentile(D[:, j], 5) for j in range(D.shape[1]) if not np.isnan(D[:, j]).all()]))
