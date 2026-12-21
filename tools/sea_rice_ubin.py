"""Baca header 247 ubin SEA-Rice-Ci10 langsung dari zip (/vsizip/), cari ubin yang memotong inti Subang, lalu laporkan metadata raster.
Berkas zip tidak diekstrak dan tidak ada kode dari dalamnya yang dijalankan; hanya header GeoTIFF dibaca.
"""
import os
import importlib.util
import zipfile
_rd = os.path.dirname(importlib.util.find_spec("rasterio").origin)
os.environ["PROJ_LIB"] = os.path.join(_rd, "proj_data")
os.environ["PROJ_DATA"] = os.path.join(_rd, "proj_data")
os.environ["GDAL_DATA"] = os.path.join(_rd, "gdal_data")

import rasterio

ZIP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data_sementara", "sea_rice_ci10_zip", "GEE_SEA_Rice_Ci10-20240226.zip")
BBOX = (107.50, -6.80, 108.05, -6.20)  # kotak Subang (kasar)

z = zipfile.ZipFile(ZIP)
nama = [i.filename for i in z.infolist() if i.filename.lower().endswith(".tif")]
print("ubin tif:", len(nama))
kena = []
crs_set, dt_set, res_set = set(), set(), set()
for n in nama:
    with rasterio.open(f"/vsizip/{ZIP}/{n}") as ds:
        b = ds.bounds
        crs_set.add(str(ds.crs)); dt_set.add(ds.dtypes[0]); res_set.add((round(ds.res[0], 7), round(ds.res[1], 7)))
        if not (b.right < BBOX[0] or b.left > BBOX[2] or b.top < BBOX[1] or b.bottom > BBOX[3]):
            kena.append((n, tuple(round(v, 4) for v in b), ds.width, ds.height, ds.nodata, ds.count, ds.tags()))
print("CRS:", crs_set, "| tipe:", dt_set, "| resolusi:", res_set)
print("ubin yang memotong kotak Subang:", len(kena))
for k in kena:
    print(" ", k[0], "bounds", k[1], "ukuran", k[2], "x", k[3], "nodata", k[4], "band", k[5], "tag", k[6])
