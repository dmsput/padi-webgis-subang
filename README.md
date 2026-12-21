# Platform Usia dan Fase Padi Sawah (Subang) — dibangun ulang berbasis validasi

> **PERINGATAN — PROTOTIPE EKSPLORASI, BELUM TERVALIDASI.** Repositori ini mendokumentasikan upaya membangun ulang pemantauan usia/fase padi sawah Subang dengan prinsip validasi-dulu. **Belum ada data lapangan** dan tidak ada angka akurasi yang dapat dipertanggungjawabkan. Peta dashboard memakai masker sawah sementara (SEA-Rice 2021, belum diuji) dan detektor penurunan VH Sentinel-1 yang ambangnya belum dikunci. **Jangan dipakai untuk keputusan (irigasi, pemupukan, bantuan, klaim) dan jangan dikutip sebagai data resmi.** Syarat kelayakan publik ada di `PRAREGISTRASI.md` dan belum terpenuhi.

Dibuat: 2026-12-21. Status: **prototipe eksplorasi; gerbang G0 dan G1 belum lulus; G2–G5 belum dikerjakan**.

**Dashboard (GitHub Pages):** https://dmsput.github.io/padi-webgis-subang/ — diterbitkan otomatis dari folder `webgis/` oleh workflow `.github/workflows/pages.yml`.

**Ingin meneruskan proyek ini?** Silakan **fork**. Panduan serah-terima, langkah memasang dashboard sendiri, pekerjaan terbuka, dan aturan yang harus dijaga ada di [`MENERUSKAN.md`](MENERUSKAN.md); cara berkontribusi di [`CONTRIBUTING.md`](CONTRIBUTING.md); dependensi Python di `requirements.txt`.

## Tujuan
1. Webgis usia dan fase padi sawah Kabupaten Subang (pembaruan 6–12 hari; usia dihitung harian dari tanggal tanam terdeteksi).
2. Tahap lanjut: prakiraan produktivitas tingkat kecamatan, hanya jika data ubinan tersedia.

## Prinsip integritas (berlaku untuk semua tahap)
1. **Tidak ada klaim tanpa sumber primer yang sudah dibaca.** Status klaim dicatat di `VALIDASI_TEORI.md`.
2. **Data uji independen dikunci sebelum modeling.** Tidak boleh dipakai untuk menyetel parameter. Pemisahan latih/uji dilakukan per lokasi (blok spasial) dan per musim, bukan acak.
3. **Kriteria lulus/gagal ditulis sebelum hasil dilihat** (pra-registrasi, lihat `PRAREGISTRASI.md`).
4. **Semua hasil dilaporkan, termasuk yang buruk.** Setiap run dicatat (versi kode, versi data, parameter, seed).
5. **Dapat direplikasi:** kode di git, data diambil dari katalog terbuka dengan kueri yang tersimpan.

## Gerbang tahapan
| Gerbang | Isi | Lulus jika |
|---|---|---|
| G0 | Teori dan metode terverifikasi | Semua klaim "kritis" di `VALIDASI_TEORI.md` berstatus TERVERIFIKASI |
| G1 | Data terverifikasi | Semua sumber di `VALIDASI_DATA.md` lulus uji akses dan uji isi |
| G2 | Replikasi metode terpublikasi | Hasil mendekati yang dilaporkan penulis aslinya pada data mereka atau data setara |
| G3 | Uji lokal Subang | Memenuhi kriteria pra-registrasi pada data uji terkunci, lintas musim |
| G4 | Webgis | Menampilkan hasil G3 dengan ketidakpastian dan tanggal data |
| G5 | Produktivitas | Data ubinan tersedia dan model mengalahkan baseline |

## Hasil uji akses data (2026-12-21, dari komputer ini, tanpa akun)
- Microsoft Planetary Computer STAC: dapat diakses. Sentinel-1 RTC (2019: 148 item, 2023: 104 item untuk kotak Subang), Sentinel-2 L2A, dan Landsat C2 L2 tersedia.
- Copernicus Data Space STAC: katalog dapat diakses.
- Cuaca di Planetary Computer: `era5-pds`, `terraclimate`. CHIRPS tidak ditemukan di sana.
- Google Earth Engine: **belum diuji** (butuh akun dan autentikasi).
- **Koreksi (G0, 2026-12-21):** dugaan awal "revisit 6 hari menjadi 12 hari" **tidak didukung data**. Jumlah item adalah jumlah *frame*, bukan tanggal. Tanggal akuisisi unik di atas Subang: 118 (2019), 114 (2020), 99 (2021), 78 (2022), 76 (2023), 72 (2024), 95 (2025). Sentinel-1B hanya tercatat 1 tanggal per tahun di sini, sehingga revisit 6 hari tidak pernah terwujud di Subang. Hanya orbit ascending-98 yang stabil (~12 hari); orbit lain turun tajam sejak 2022. Penyebabnya (skenario observasi ESA) belum terverifikasi.
- Kueri Sentinel-2 dibatasi 200 item, jadi rentang tanggalnya terpotong. Jangan dibaca sebagai ketersediaan.
- **Risiko data baru:** koleksi Sentinel-2 L2A di Planetary Computer mencampur baseline 02.12 (2019), 03.00 (2021), dan 05.10 (2022–2024), dan metadata asetnya **tidak memuat skala/offset reflektansi**. Offset radiometrik (baseline ≥ 04.00) harus diterapkan seragam atau deret waktu lintas tahun bias.

## Status G0 (2026-12-21)
**G1 (putaran 5) berjalan, belum lulus.** Lulus: akses dan baca piksel dari Earth Search dan Planetary Computer; aturan offset Sentinel-2 yang benar (Earth Search C1: −0,1; Planetary Computer: −0,1 hanya bila baseline ≥04.00; Earth Search lama: tanpa offset, metadatanya salah); kewajaran Sentinel-1 RTC; fraksi optik bersih per piksel (Des 49,8% piksel tanpa pengamatan bersih; optik cukup hanya Mei–Okt). Belum: batas sawah/LBS Subang, titik lapangan, akun Google Earth Engine, Landsat–Sentinel-2. Hambatan utama kini data lapangan dan LBS, bukan kode (pengguna belum bisa memperolehnya per 2026-12-21; draf permintaan dan protokol ada di `lapangan/`, masker sementara terbuka dibahas di `VALIDASI_DATA.md`). Lingkungan: `.venv` (rasterio dll.), skrip `tools/g1_*.py`. Rincian di `VALIDASI_DATA.md`.

Putaran 4 (T8–T15): semua kini SEBAGIAN, tidak ada yang BELUM kecuali Olofsson 2014 (angka sampel T12). Temuan utama: tanggal tanam dari minimum EVI optik rusak bila ≥70% data hilang (simulasi `tools/sim_penghalusan.py`, sintetis); PhenoRice terbukti agregat California (RMSE 3,8–4,0 hari), belum Jawa; patokan hasil: galat agregat 5–12%, petak ≈14% dari satu studi, tanpa pembanding dasar dan tanpa validasi Jawa.

Putaran 3 menambah: band Landsat 8/9 dan Sentinel-2 (T2) terverifikasi dari USGS dan SentiWiki; offset Sentinel-2 −0,1 di metadata Earth Search (T1; **dikoreksi di putaran 5**: metadata Earth Search lama salah, lihat G1); kelas SCL (T7); Sentinel-1A berakhir 23 Jun 2026 dan Sentinel-1D aktif sampai 18 Des 2026, Sentinel-1C tidak tercatat di Subang (T6); optik bersih hampir tidak ada pada Nov–Feb (T7). Skrip: `tools/uji_awan_s1_2026.py`, `tools/uji_offset_earthsearch.py`.

Lihat `VALIDASI_TEORI.md`. Dari 16 klaim: terverifikasi penuh T5, T12 (prinsip), T13; sebagian T1, T2, T3, T4, T6, T7, T8, T9, T10, T11, T14, T15, T16 (tidak ada yang belum dibaca sama sekali). **G0 belum lulus.** Klaim kritis yang masih terbuka: T3 (aturan genangan: dua sumber terbuka sekunder berbeda bentuk dan tanda, jadi teks Xiao atau Dong & Xiao 2016 harus dibaca), serta konfirmasi T1 dari sumber primer. Jalur terbuka yang sudah dicoba (PMC, arsip web, Springer, BRIN) tertutup; hanya dua sumber sekunder (ESSD 2025-711, Wei 2022) yang terbaca.

## Lingkungan
Python 3.14 sistem (geopandas, numpy, pandas, scipy, scikit-learn, shapely, pyproj). Lingkungan riset: `padi-webgis/.venv` (numpy, pandas, rasterio, pystac-client, planetary-computer); jalankan dengan `.venv\Scripts\python.exe -I tools\g1_*.py`. Variabel sistem `PROJ_LIB` menunjuk ke OSGeo4W lama, jadi skrip memaksa PROJ bawaan rasterio. Belum ada: xarray, stackstac/odc-stac, earthengine-api.

## Prototipe webgis (eksplorasi, tidak tervalidasi)
`webgis/index.html` + `sel.json`: peta Leaflet grid 200 m inti Subang dengan banner "belum tervalidasi". Detektor kausal (penurunan VH ≥4 dB dari puncak 36 hari sebelumnya) dan hasil uji laju palsunya dijelaskan di `VALIDASI_DATA.md`. Jalankan lokal: `py -m http.server 8766 --directory webgis`. Data `sel.json` dihasilkan oleh `tools/webgis_hitung.py`, `tools/webgis_tambah_fraksi.py`, dan `tools/deteksi_terapkan.py 4` (butuh internet dan ±25 menit; masker SEA-Rice diunduh terpisah, lihat `tools/sea_rice_ubin.py`). Ini bukan G4.

## Pra-registrasi
`PRAREGISTRASI.md` (draf v0.3, **belum dikunci**; menambahkan detektor kausal A2, rencana sampel, kriteria kelayakan publik bertingkat, dan analisis sekunder A3 untuk sel campuran): algoritma tanggal tanam/usia/fase, sumber data dan aturan prapemrosesan, pembagian data berdasarkan blok dan musim, metrik, kriteria lulus/bersyarat/gagal, dan larangan. Kunci sebelum membuka data lapangan apa pun.

## Berkas
- `VALIDASI_TEORI.md` — registri klaim teori dan metode beserta status verifikasi
- `lapangan/form_petak_padi.xlsx`, `lapangan/kandidat_lokasi.csv`, `lapangan/kandidat_lokasi_a3.csv`, `lapangan/PANDUAN_FORM.md` — formulir ODK/KoBo (lolos pyxform, belum diuji di ponsel), 64 + 48 kandidat lokasi acak (A2 dan strata A3), dan panduan
- `VALIDASI_DATA.md` — protokol validasi data, data lapangan, dan kriteria pra-registrasi
- `tools/cek_akses_data.py` — skrip uji akses katalog (hanya metadata)
- `PRAREGISTRASI.md` — spesifikasi algoritma, kriteria lulus/gagal, dan kriteria kelayakan publik (draf, belum dikunci)
- `KESIAPAN_PUBLIK.md` — papan status tiap syarat kelayakan publik (saat ini tingkat 0)
- `tools/perbarui.py` dan `.github/workflows/perbarui.yml` — pembaruan data otomatis (terjadwal tiap Senin 03:00 UTC dan bisa manual dari tab Actions)
- `webgis/` — dashboard statis (Leaflet) dan datanya

## Lisensi dan atribusi data
Kode dan dokumen: lisensi MIT (`LICENSE`). Data dan layanan pihak ketiga tetap mengikuti lisensinya:
- Citra radar: **Contains modified Copernicus Sentinel data (2025–2026)**, diakses melalui Microsoft Planetary Computer.
- Masker sawah sementara: SEA-Rice-Ci10 (Zenodo, doi 10.5281/zenodo.10707621, CC BY 4.0). Berkas sumber tidak disertakan di repositori.
- Tutupan lahan: ESA WorldCover 2021 (CC BY 4.0), dan Impact Observatory LULC annual (dipakai untuk uji kesepakatan masker).
- Basemap: Esri World Imagery (Esri, Maxar, Earthstar Geographics, dan komunitas GIS User; tunduk pada ketentuan Esri) dan OpenStreetMap (© kontributor OpenStreetMap, ODbL). Peta: Leaflet (BSD-2).
Tinjau ketentuan penggunaan basemap sebelum dipakai di luar tujuan eksplorasi ini.
