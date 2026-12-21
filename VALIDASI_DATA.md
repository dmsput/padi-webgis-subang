# Protokol Validasi Data dan Kerangka

Status data: **AKSES** = katalog/berkas dapat dijangkau | **ISI** = isi data diuji (nilai, cakupan, kualitas) | **LAYAK** = lulus keduanya.
Per 2026-12-21 tidak ada sumber yang berstatus LAYAK; yang terakses hanya tingkat metadata.

## 1. Data satelit

| ID | Sumber | Akses | Uji isi yang harus lulus | Status |
|---|---|---|---|---|
| D1 | Sentinel-1 RTC (Planetary Computer, `sentinel-1-rtc`) | Terverifikasi (metadata) | Jenis produk (gamma0, terrain-corrected); polarisasi VV/VH ada; nilai VH pada sawah dalam rentang wajar (dB). **Sudah terukur (G0):** orbit relatif di atas Subang = asc-25, asc-98, desc-47, desc-149; tanggal unik per tahun 72–118; hanya asc-98 stabil ~12 hari. **Putaran 3 (koleksi `sentinel-1-grd`, bukan RTC):** 2025–2026 hanya Sentinel-1A (terakhir 23 Jun 2026) dan Sentinel-1D (terakhir 18 Des 2026) yang tercatat di Subang; Sentinel-1C tidak tercatat. 97 tanggal unik (2025), 96 (2026). **Belum:** cakupan tiap orbit terhadap batas Subang (frame bisa parsial), apakah `sentinel-1-rtc` memuat 1D, frekuensi per orbit setelah Juni 2026, penyebab penurunan 2022–2024 | AKSES |
| D2 | Sentinel-2 L2A (`sentinel-2-l2a`) | Terverifikasi (metadata) | **Temuan G0:** metadata aset tanpa skala/offset; baseline berbeda antar tahun (02.12, 03.00, 05.10). Wajib: terapkan (DN + offset)/10000 dengan offset dari metadata produk per item (bukan angka tetap tanpa cek); uji bahwa reflektansi merah/NIR sawah sebelum dan sesudah Jan 2022 konsisten pada target stabil (mis. badan air, hutan). **Putaran 3:** katalog Earth Search (Element 84, `sentinel-2-l2a` dan `sentinel-2-c1-l2a`) mendeklarasikan `scale 0,0001` dan `offset −0,1` seragam pada item 2021 (baseline 05.00) dan 2024 (05.10), **(DIKOREKSI di G1, lihat di bawah: metadata Earth Search lama salah; yang aman adalah Earth Search C1 atau Planetary Computer dengan aturan baseline.)** Awan tingkat-tile (2023–2025, 4 tile): tanggal dengan awan <20% hanya 1–2 per bulan (dari ±36) pada Nov–Feb dan 20–26 pada Jul–Sep. **Masih diuji:** fraksi bersih per petak (SCL/Cloud Score+), konsistensi target stabil lintas baseline | AKSES |
| D3 | Landsat C2 L2 (`landsat-c2-l2`) | Terverifikasi (metadata) | Faktor skala dan offset reflektansi; hanya untuk analisis historis atau pembanding | AKSES |
| D4 | Google Earth Engine | **Belum diuji** | Akun, autentikasi, kuota, status lisensi (riset/nonkomersial vs komersial) | BELUM |
| D5 | Copernicus Data Space | Terverifikasi (katalog) | Hanya cadangan; uji koleksi Sentinel-1/2 yang dipakai | AKSES |

## 2. Masker sawah dan tutupan lahan
| ID | Sumber | Status | Catatan |
|---|---|---|---|
| D6 | Lahan Baku Sawah (Kementan dan/atau ATR/BPN) | **Belum didapat** | Sumber utama yang diinginkan. Parsa dkk. 2017 menyebut model LAPAN memakai data luas baku sawah Kementan skala 1:5.000 (Jawa, 2010); ketersediaan, tahun, lisensi, resolusi, dan kesesuaian dengan kondisi sawah 2020-an harus dicek |
| D7 | Alternatif terbuka (ESA WorldCover, Dynamic World, peta penggunaan lahan BIG/KLHK) | Belum diuji | Bandingkan dengan D6 dan dengan titik lapangan. Hitung distribusi ukuran petak (T14) |

Uji isi: akurasi masker sawah dinilai terhadap titik referensi independen sebelum dipakai sebagai masker analisis.

## 3. Data cuaca
| ID | Sumber | Status |
|---|---|---|
| D8 | ERA5 (`era5-pds`) dan TerraClimate di Planetary Computer | AKSES (koleksi terlihat, isi belum diuji) |
| D9 | CHIRPS | Tidak ada di Planetary Computer; cari sumber lain dan uji |
| D10 | Stasiun BMKG/pos hujan lokal | Belum diminta |

## 4. Data lapangan (penentu utama kesahihan)
Ini data terpenting, dan satu-satunya yang tidak bisa diganti satelit.

**Variabel per titik:** koordinat petak (GPS, bukan titik pinggir jalan), tanggal tanam dengan **dua tanggal terpisah**: tanggal sebar benih (HSS) dan tanggal pindah tanam atau tanam benih langsung (HST), karena umur panen varietas dilaporkan dalam HSS dan semai ±21 hari menggeser HST (lihat T16), tanggal heading/berbunga, tanggal panen, varietas, sumber pengairan, foto bertanggal, nama/ID petani (disimpan terpisah, dilindungi). Untuk G5: hasil ubinan (GKP/GKG, kadar air, luas ubinan).

**Desain sampel:**
- Stratifikasi: zona (Pantura/dataran rendah, berbukit, pegunungan) × jenis irigasi × musim. Bukan hanya titik yang mudah dijangkau.
- Jumlah: target minimal 50–100 titik per strata utama (rujukan T12), dan tidak kurang dari 3 musim tanam berturut-turut untuk uji lintas musim. Angka akhir ditetapkan setelah uji daya (power) pada G1.
- Pencatatan: aplikasi survei (ODK/KoBo) dengan foto dan stempel waktu otomatis.
- **Pemisahan data (dikunci sebelum modeling):** minimal 30–40% titik per strata disisihkan sebagai uji. Pemisahan berdasarkan blok spasial (desa/kecamatan), bukan acak per titik. Satu musim penuh disisihkan untuk uji lintas musim.
- Jangan pernah menyetel ambang atau hiperparameter pada data uji.

**Data survei KSA BPS sebagai kandidat data lapangan:** Thorp dkk. 2021 memakai survei bulanan BPS (KSA, sekitar 23.418 titik di Jawa Barat; sembilan titik subsegmen per segmen, kelas fase tumbuh bernomor 1–9, dicatat lewat aplikasi ponsel dengan koordinat) sebagai referensi, jadi data semacam ini ada dan pernah dipakai peneliti. Kelas KSA adalah tahap produksi, **bukan usia dalam hari**, sehingga tidak cukup untuk menguji tanggal tanam. Status akses: belum ada; perlu permintaan resmi ke BPS Subang/Jawa Barat (format, tahun, privasi koordinat).

**Data ubinan BPS (G5):** tanyakan format, tahun, satuan, cakupan, dan perjanjian penggunaan. Status: belum ada.

**Data statistik BPS (luas panen, produksi):** hanya sebagai uji kewajaran agregat, bukan sebagai kebenaran tanah.

## 5. Kriteria lulus/gagal (usulan, **harus disepakati sebelum melihat hasil**)
Angka berikut adalah usulan awal Claude, bukan kesimpulan dari literatur; tetapkan final setelah G0 dan sebelum G3. **Versi lengkap dan terbaru ada di `PRAREGISTRASI.md` (draf v0.1) dan menggantikan tabel ini bila berbeda** (mis. kriteria tanggal tanam kini juga mensyaratkan MAE lebih baik daripada pembanding kalender, laju "tidak dilaporkan" ≤ 30%, dan laju minimum palsu kontrol ≤ 15%).

| Keluaran | Metrik | Usulan lulus | Dasar |
|---|---|---|---|
| Tanggal tanam | MAE (hari) pada data uji terkunci | ≤ 12 hari | Setara satu interval revisit Sentinel-1 satu satelit |
| Fase pertumbuhan | OA, UA, PA per kelas + selang 95% | OA ≥ patokan literatur Jawa (~70–76%) dan tiap kelas UA/PA dilaporkan | T10 |
| Usia padi | MAE (hari) usia estimasi vs usia lapangan | ≤ 12 hari | Turunan tanggal tanam |
| Lintas musim | Selisih metrik antar musim | Tidak ada musim yang turun > 10 poin dari rata-rata | Menghindari model yang hanya cocok satu musim |
| Produktivitas (G5) | RMSE dan MAE vs baseline rata-rata | RMSE model < RMSE baseline pada uji terkunci | Hindari klaim yang tak lebih baik dari tebakan rata-rata |

## 6. Catatan operasional
- Semua kueri katalog disimpan beserta tanggal eksekusi (hasil katalog dapat berubah).
- Versi kode (git), versi data, dan seed dicatat pada setiap run.
- Hasil yang gagal kriteria tetap dilaporkan di dokumen yang sama.
- Data pribadi petani (nama, alamat) disimpan terpisah dari analisis dan tidak masuk repositori publik.

## Hasil G1 (uji piksel nyata, 2026-12-21)

Lingkungan: `padi-webgis/.venv` (Python 3.14; rasterio 1.5.2, numpy 2.5.5, pystac-client 0.9.1, planetary-computer). Catatan teknis: variabel sistem `PROJ_LIB` menunjuk ke OSGeo4W lama (`C:\OSGeo4W64\share\proj`) sehingga rasterio gagal membaca `proj.db`; skrip G1 memaksa PROJ/GDAL bawaan paket rasterio untuk prosesnya sendiri (pengaturan sistem tidak diubah).

### G1-a. Offset reflektansi Sentinel-2 (skrip `tools/g1_offset.py`, `tools/g1_offset_c1.py`)
Target stabil: laut Jawa (107,85 BT; 6,12 LS; hanya SCL=6) dan lereng hutan (107,62 BT; 6,74 LS; hanya SCL=4); median jendela 7×7 piksel.

| Sumber | Baseline | Contoh DN laut (red) | Kesimpulan |
|---|---|---|---|
| Earth Search `sentinel-2-l2a` (lama) | 04.00 dan 05.11 | 166 (22 Jun 2022), 189 (27 Okt 2024) | DN **tanpa offset**; metadata −0,1 **salah** → jangan kurangi |
| Earth Search `sentinel-2-c1-l2a` | 05.00 dan 05.11 | 1131 (25 Jul 2021), 1189 (27 Okt 2024) | DN **dengan offset +1000**; metadata −0,1 **benar** |
| Planetary Computer `sentinel-2-l2a` | 03.00 | 75 (25 Jul 2021) | tanpa offset |
| Planetary Computer `sentinel-2-l2a` | 04.00 dan 05.11 | 1166 (30 Jun 2022), 1189 (27 Okt 2024) | dengan offset +1000 |

Aturan yang lolos uji: Earth Search C1 → reflektansi = DN×0,0001 − 0,1; Planetary Computer → kurangi 0,1 **hanya bila** `s2:processing_baseline` ≥ 04.00; Earth Search lama → tidak dikurangi. Setelah koreksi, laut pada sebagian besar tanggal berada pada red ≈ 0,01–0,03 dan NIR ≈ 0,00–0,03 (wajar), dengan beberapa tanggal terangkat (red 0,05–0,11; mis. 10 Mar 2022, 25 Nov 2021, 7 Jan 2019: kemungkinan kekeruhan, sunglint, atau haze, tidak diselidiki); hutan NIR ≈ 0,23–0,28 pada tanggal tanpa awan. 
**Temuan tambahan:**
1. Selisih antar-pemrosesan pada target gelap kecil tetapi nyata: laut 25 Jul 2021, Earth Search C1 (baseline 05.00, diproses ulang) red 0,0131 / NIR 0,0057 vs Planetary Computer (03.00) 0,0075 / 0,0017 (selisih ≈ 0,004–0,006). Hutan 2024: Earth Search lama NIR 0,237–0,279 vs Planetary Computer 0,235–0,279 setelah koreksi offset (selisih ≤ 0,003). Untuk indeks seperti EVI/LSWI pada vegetasi ini kecil, tetapi **tidak bisa diabaikan untuk air/tanah gundul (sinyal genangan)**.
2. **Item ganda untuk tanggal dan tile yang sama dengan baseline berbeda** muncul di Planetary Computer (mis. 28 Jun 2022 baseline 04.00 dan 05.10; 23 Okt 2022 DN red laut 1147 vs 1215). Aturan wajib: de-duplikasi per (tanggal, tile) dengan memilih baseline terbaru.
3. Selisih sampel kecil (n=1–3 per sel); ini uji kewajaran dan arah offset, **bukan** estimasi stabilitas radiometrik jangka panjang.

### G1-b. Fraksi pengamatan optik bersih per piksel (skrip `tools/g1_scl_bersih.py`; Sentinel-2 SCL, Planetary Computer, 2023–2025)
Inti daratan Subang 107,65–107,95 BT, 6,65–6,35 LS (grid ≈110 m, 300×300), 439 tanggal unik, 1.900 item. "Bersih" = SCL 4, 5, 6 (WATER dihitung bersih karena sawah tergenang). Rata-rata 3 tahun:

| Bulan | Pengamatan bersih/piksel/bulan | % piksel-bulan **tanpa satu pun** | % piksel-bulan ≥2 | % tanggal dengan ≥50% area bersih |
|---|---|---|---|---|
| Jan | 1,25 | 34,0 | 38,6 | 8,3 |
| Feb | 1,32 | 25,1 | 36,9 | 9,4 |
| Mar | 2,79 | 11,1 | 78,2 | 23,7 |
| Apr | 3,22 | 1,7 | 87,7 | 25,0 |
| Mei | 4,93 | 0,4 | 95,6 | 44,7 |
| Jun | 5,04 | 0,5 | 97,0 | 45,9 |
| Jul | 7,74 | 0,1 | 99,7 | 75,7 |
| Agu | 7,46 | 0,1 | 99,7 | 66,7 |
| Sep | 6,07 | 0,5 | 96,3 | 64,7 |
| Okt | 6,25 | 0,2 | 98,3 | 48,7 |
| Nov | 1,79 | 12,4 | 55,2 | 8,8 |
| Des | 1,03 | 49,8 | 30,7 | 5,1 |

Sensitivitas: bila SCL 7 (UNCLASSIFIED) dianggap bersih, rata-rata hanya naik 0,1–0,4 pengamatan/bulan.
**Kesimpulan:** pada Desember hampir **separuh piksel tidak punya satu pun pengamatan bersih** dalam sebulan, dan pada Januari–Februari sepertiganya (sesuai dengan uji tingkat-tile sebelumnya, tetapi kini per piksel). Optik cukup (rata-rata >5 pengamatan) hanya Mei–Okt. **Deteksi penggenangan optik pada musim tanam Desember–Maret tidak dapat diandalkan; radar wajib.** Batasan: SCL belum divalidasi (awan tipis/bayangan di sawah tergenang bisa salah kelas); area yang dihitung adalah semua daratan inti, belum dibatasi ke sawah.

### G1-c. Isi Sentinel-1 RTC (skrip `tools/g1_vh.py`; Planetary Computer `sentinel-1-rtc`)
- Aset: `vh`, `vv` (daya linear gamma0; nodata −32768 dan NaN di luar jejak); metadata menyebut `sar:instrument_mode=IW`, polarisasi VV+VH, `sat:orbit_state`, `sat:relative_orbit`.
- Kewajaran kalibrasi: laut VH −19,8 s.d. −24,8 dB, VV −15,3 s.d. −17,8 dB; hutan VH −11,8 dB, VV −5,2 dB. Urutan (laut ≪ hutan) wajar.
- Cakupan 2024 pada dataran utara Subang: 22 tanggal masing-masing untuk ascending-25, ascending-98, dan descending-149 (descending-47 juga ada pada sebagian titik); tidak semua titik berada dalam jejak tiap orbit (14 dari 24 titik acak punya data pada ascending-25). **Frame parsial nyata**: orbit harus dipilih per lokasi.
- Siklus VH pada 14 titik dataran acak (BUKAN sawah tervalidasi; tidak ada LBS): rentang p5–p95 VH median 6,6 dB (−21 s.d. −12 dB), dengan minimum dalam yang bervariasi bulannya (Jan, Feb, Mar, Mei, Jul, Agu). Detektor minimum lokal sederhana saya hampir tidak menemukan siklus berulang (0–1 per titik), karena sampling 12 hari dengan satu orbit terlalu jarang dan titik tidak dipastikan sawah. **Uji ini hanya membuktikan data bisa dibaca dan dalam rentang wajar; ia tidak membuktikan deteksi fase.**

### Status G1 (belum lulus)
| Butir | Status |
|---|---|
| Akses katalog dan baca piksel (Earth Search, Planetary Computer) | **Lulus** |
| Offset dan skala Sentinel-2 | **Lulus dengan aturan di atas**; metadata Earth Search lama salah |
| Kewajaran Sentinel-1 RTC (satuan, nodata, kalibrasi relatif) | **Lulus** (kewajaran saja) |
| Fraksi optik bersih per piksel | **Terukur**; pengaruh SCL salah-kelas belum diuji |
| Batas LBS/sawah Subang (D6) | **Belum ada** — hambatan utama G1/G2 |
| Titik lapangan untuk tanggal tanam (D7/D8) | **Belum ada** |
| Google Earth Engine (D4) | **Belum diuji** |
| Konsistensi lintas sensor Landsat–Sentinel-2 | **Belum diuji** |

## Masker sawah sementara (tanpa LBS dan titik lapangan), 2026-12-21
Status: **tidak tervalidasi untuk padi Subang**. Hanya boleh dipakai untuk uji kelayakan teknis, bukan untuk klaim akurasi.

| Kandidat | Akses | Isi dan batasan | Status |
|---|---|---|---|
| LBS Jawa Barat 1:10.000 (2019), geoportal nasional (tanahair.indonesia.go.id) | Halaman menolak pembacaan otomatis (HTTP 403); belum diketahui apakah bisa diunduh terbuka | Peta resmi; tahun 2019; LBS nasional ditetapkan ulang 2024 dan sedang diperbarui (menurut berita, belum dibaca dokumennya) | **Perlu dibuka manual oleh pengguna** |
| ESA WorldCover 2020 (v100) dan 2021 (v200), Planetary Computer `esa-worldcover` | Terbuka, terbaca (10 m) | Kelas 40 = cropland, bukan padi. Di inti Subang cropland 47,0% (2020) dan 49,1% (2021) dari 4000 titik acak | Terukur, bukan padi |
| Impact Observatory LULC tahunan, Planetary Computer `io-lulc-annual-v02` | Terbuka, terbaca (10 m), 2017–2023 | Kelas 5 = crops. 57,6–59,9% pada 2017–2023 di inti yang sama | Terukur, bukan padi |
| SEA-Rice-Ci10 / Open-SEA-Rice-10 (Zenodo 10.5281/zenodo.10707621, CC BY 4.0) | Rekaman terbaca; berkas **belum diunduh** | Padi tunggal/ganda/tiga kali, 10 m, tahun 2021, nilai −1/−2/−3; satu zip 547,0 MB untuk seluruh Asia Tenggara (total 548,7 MB), tanpa pembagian per provinsi; ada versi lebih baru. Preprint ESSD (2024-90) mengevaluasi hanya terhadap statistik dan peta lain: untuk Indonesia R² 0,85 tingkat distrik, RMSE 11,44 ribu ha, dan hasil cenderung di bawah statistik; **tidak ada akurasi sampel piksel** yang terbaca. Mengakui galat piksel campuran, lahan basah non-padi, dan sawah kecil di daerah berbukit | **Menunggu izin unduh** |

**Kesepakatan dua peta tutupan lahan (WorldCover 2021 vs Impact Observatory 2021; 20.000 titik acak di inti Subang; `tools/cek_kesepakatan_masker.py`):** cropland WorldCover 49,4% vs Impact Observatory 58,9%; sepakat 83,8% titik; keduanya cropland 46,1%; hanya WorldCover 3,4%; hanya Impact Observatory 12,8%; keduanya bukan 37,7%; Jaccard cropland 0,74. Artinya sekitar seperempat luas cropland tidak disepakati dua produk terbuka, dan keduanya mencampur padi dengan tanaman lain. Ini ukuran ketidakpastian masker, **bukan akurasi**.
Lainnya: SEA-Rice-Ci10 dibangun dari Sentinel-1 dan Sentinel-2; dataset lain yang dikutip di preprint (NESEA-Rice10, 20mRice-MSEAsia) tidak diperiksa.

## Dokumen pendukung (siap dipakai, belum dikirim)
- `lapangan/PERMINTAAN_DATA.md`: draf permintaan LBS (ATR/BPN Kanwil Jabar, Dinas Pertanian), KSA dan ubinan (BPS), cuaca (BMKG), dan jadwal tanam/tata air. Tidak mengandung data pribadi; isi nama/institusi sendiri.
- `lapangan/PROTOKOL_LAPANGAN.md`: rancangan data lapangan (strata, poligon petak, dua tanggal tanam, kunjungan 12–14 hari, ubinan, skema kolom ODK/Kobo, etika). Jumlah petak adalah usulan, belum diverifikasi dari sumber.

### SEA-Rice-Ci10 diunduh dan diperiksa (2026-12-21, atas izin pengguna)
- Berkas: `data_sementara/sea_rice_ci10_zip/GEE_SEA_Rice_Ci10-20240226.zip`, 547.015.101 byte (sama dengan ukuran di halaman Zenodo); **MD5 cocok** (38840549b3d03a0dc0588f812a126a61). Isi: 247 ubin GeoTIFF; zip tidak diekstrak penuh dan tidak ada kode dari dalamnya yang dijalankan. Hanya ubin 35 (106–108 BT, 8–6 LS; menutupi hampir seluruh Subang) dan ubin 42 (108–110 BT; hanya menyentuh tepi timur) diekstrak ke `data_sementara/sea_rice_ci10_ubin/` (`ci10_35.tif`, `ci10_42.tif`).
- Raster: EPSG:4326, uint8, piksel 8,98×10⁻⁵° (≈10 m), 22.265×22.265 per ubin, tanpa nodata.
- **Kejanggalan dokumentasi:** halaman Zenodo menyebut nilai −1/−2/−3 (tunggal/ganda/tiga kali), tetapi piksel yang terbaca bernilai **0, 1, 2**. Pemetaan 1 = padi tunggal dan 2 = ganda hanya **dugaan** dari halaman tersebut; **belum dikonfirmasi** (baca artikel Scientific Data 2025, doi 10.1038/s41597-025-05722-1, atau metadata resmi). Jangan memakai arti kelas sebelum dikonfirmasi; sebagai masker biner "padi" (nilai > 0) cukup.
- Inti Subang (107,65–107,95 BT, 6,65–6,35 LS; ≈111.500 ha): nilai 0 = 63,37%; nilai 1 = 0,17% (≈188 ha); nilai 2 = 36,46% (≈40.658 ha). Hampir semua padi bernilai 2; kelas 1 nyaris tidak ada, padahal sebagian sawah tadah hujan di Subang diperkirakan sekali tanam. Ini **tanda hati-hati**, bukan bukti salah (belum ada pembanding lapangan).
- Silang pada 20.000 titik acak yang sama (WorldCover 2021, IO-LULC 2021): padi SEA-Rice 36,1% titik; 98,9% padi berada dalam cropland WorldCover dan 95,6% dalam kelas crops IO-LULC; padi di luar cropland WorldCover hanya 0,4% titik. Cropland tanpa padi: 13,7% titik (WorldCover) dan 24,4% titik (IO-LULC). Konsistensi ini hanya menunjukkan padi SEA-Rice sebagian besar jatuh pada lahan tanam; **tidak menunjukkan akurasi padi**.
- Kesimpulan: dipakai sebagai **masker biner sementara (padi = nilai > 0)** untuk uji kelayakan teknis. Tidak boleh dipakai untuk menyatakan luas sawah Subang, akurasi, atau intensitas tanam. Tahun 2021 saja; tutupan berubah.
- Skrip: `tools/sea_rice_ubin.py` (baca header dari zip), `tools/sea_rice_uji_inti.py` (ekstraksi dua ubin dan silang).

## Eksplorasi VH 2024 pada masker sementara (2026-12-21; BUKAN validasi)
Skrip: `tools/vh_ambil.py` (ambil), `tools/vh_analisis.py` (analisis); data antara: `data_sementara/vh_2024.npz`. Ambang prominensi (2, 3, 4 dB) dan prosedur ditetapkan sebelum melihat hasil.

**Desain:** 6 blok padi acak (±2 km; fraksi padi SEA-Rice ≥0,8) dari 30 kandidat, 120 piksel padi per blok (720), plus kontrol: 2 blok hutan (240 piksel) dan 1 blok permukiman (120 piksel) menurut WorldCover. VH = rata-rata 3×3 per piksel (linear → dB), Sentinel-1 RTC 2024, 66 tanggal (a25, a98, d149; masing-masing 22). Tiap orbit dinormalkan dengan mengurangi median per (piksel, orbit). Deret gabungan memakai rolling-median 3 pengamatan dan grid 6 hari; minimum = puncak −VH dengan jarak ≥48 hari.

| Ukuran | Padi (masker) | Kontrol hutan | Kontrol permukiman |
|---|---|---|---|
| Jarak antar pengamatan, gabungan orbit (median / p90 / maks, hari) | 5,7 / 10,0 / 22,0 | 9,0 / 12,0 / 24,0 | 9,0 / 12,0 / 24,0 |
| Jarak, satu orbit terbaik (median / p90 / maks) | 12,0 / 24,0 / 70,5 | 12,0 / 24,0 / 72,0 | 12,0 / 24,0 / 72,0 |
| Rentang VH p5–p95 (dB) | 8,35 | 3,82 | 3,75 |
| Piksel dengan ≥1 minimum, prominensi 3 dB | 99% | 22% | 28% |
| Piksel dengan 2 minimum, 3 dB | 52% | 0% | 2% |
| Rata-rata jumlah minimum: 2 / 3 / 4 dB | 2,12 / 1,64 / 1,33 | 0,99 / 0,23 / 0,03 | 0,92 / 0,29 / 0,11 |
| Satu orbit saja, 3 dB: 0 / 1 / 2 minimum | 14% / 68% / 18% | 90% / 10% / 0% | 87% / 12% / 1% |

**Temuan (eksplorasi):**
1. Menggabungkan tiga orbit menurunkan jarak median antar pengamatan dari 12 hari menjadi 5,7 hari di piksel padi (p90 24 → 10 hari; maks 70,5 → 22). Orbit berbeda memberi offset VH kecil pada kontrol (hutan −12,4 dan −12,6 dB; permukiman −11,5 dan −12,3 dB) dan kita menormalkan per orbit; **efek sudut datang pada pikselnya sendiri belum diuji**.
2. Deret gabungan menghasilkan minimum ganda pada 52% piksel padi (3 dB) tetapi hanya 18% bila satu orbit saja: **dua siklus per tahun hampir tidak terlihat dengan satu orbit 12 hari**.
3. Kontrol menunjukkan **laju minimum palsu**: 22% piksel hutan dan 28% piksel permukiman punya ≥1 minimum pada 3 dB (3% dan 11% pada 4 dB). Karena itu rentang dinamis padi (8,35 dB) hanya sekitar 2,2 kali kontrol (≈3,8 dB), dan hitungan minimum harus dilaporkan bersama laju palsu.
4. Waktu minimum antar blok padi tidak seragam: empat blok memiliki minimum pertama sekitar hari ke-24–63 (Jan–Mar) dan kedua sekitar hari ke-186–222 (Jul–Agu); dua blok (1 dan 4) hanya menunjukkan satu minimum kuat sekitar hari ke-180 (akhir Jun). Dalam satu blok, rentang antarkuartil tanggal minimum pertama 12–24 hari pada lima blok, tetapi **158 hari pada blok 5** (34–192; campuran dua kelompok tanggal, artinya blok itu tidak seragam atau deteksinya tidak stabil); untuk minimum kedua 12–105 hari. Pola ini konsisten dengan jadwal tanam bergilir, tetapi **tidak membuktikan** bahwa minimum = penggenangan atau tanggal tanam.

**Batasan (wajib dibaca):**
- Tidak ada acuan lapangan; "padi" dari masker 2021 yang tidak tervalidasi. Kontrol tidak seimbang: 3 blok hutan dan hanya 1 blok permukiman tersedia, dan keduanya hanya tercakup dua orbit (jarak gabungan 9 hari, bukan 5,7), sehingga perbandingan jarak antara padi dan kontrol tidak sepadan.
- Satu tahun saja (2024). Minimum di awal deret (Jan) rentan efek tepi: musim yang ditanam Des 2023 mungkin tidak tertangkap, sehingga blok 1 dan 4 mungkin sebenarnya dua musim.
- Minimum VH dikaitkan dengan penggenangan/pengolahan tanah hanya lewat literatur (T5); **hubungan itu belum diuji di Subang**.
- Prosedur (rolling-median 3, grid 6 hari, jarak 48 hari) dipilih dengan pertimbangan, belum dioptimalkan; jangan menganggap angka di atas sebagai kinerja algoritma.

## Prototipe webgis eksplorasi (2026-12-21; BUKAN validasi)
Berkas: `webgis/index.html` (Leaflet), `webgis/overlay.png`, `webgis/sel.json` (5 MB); dibuat oleh `tools/webgis_hitung.py`, diperiksa dengan `tools/webgis_cek.py`. Jalankan: entri `padi-webgis` di `.claude/launch.json` (port 8766) atau `py -m http.server 8766 --directory padi-webgis/webgis`.
Isi: grid 200 m (167×167) di inti Subang; 9.933 sel dengan fraksi padi SEA-Rice ≥0,5; VH Sentinel-1 RTC 2 Okt 2025 – 18 Des 2026 (103 pengamatan: a25 32, a98 38, d149 33); minimum VH terakhir (prominensi 4 dB, δ=0, rolling-median 3, grid 6 hari); hari sejak minimum dipetakan ke jendela LAPAN hanya sebagai ilustrasi.
Hasil kelas: vegetatif-1 284 sel, vegetatif-2 1.067, generatif-1 397, generatif-2 491, ">130 hari" 5.186, tidak dilaporkan 2.508.
**Kelemahan yang ditemukan (penting untuk "real-time"):**
1. Distribusi hari sejak minimum menggumpal di 120–180 hari (3.108 sel; median 163): tanggal minimum terakhir banyak sel jatuh sekitar Jul 2026. Sel itu tampak "panen/bera" padahal bisa saja sudah digenang pada Nov–Des: **minimum yang baru terjadi belum punya prominensi sampai VH naik lagi (kira-kira 2–4 minggu), sehingga musim tanam yang baru dimulai tidak terdeteksi.** Kelas ">130" mencampur sawah bera/panen dengan sawah yang baru ditanam tetapi belum terdeteksi. Ini batas bawaan metode minimum-berprominensi untuk near-real-time dan perlu algoritma lain (mis. deteksi penurunan VH berurutan secara kausal) sebelum klaim usia terkini.
2. 25% sel tidak punya minimum sama sekali pada 4 dB.
3. Tidak ada acuan lapangan; tanpa selang kepercayaan; masker 2021 tidak tervalidasi; basemap OSM dan Leaflet dimuat dari internet.

### Pemeriksaan ketidakcocokan grid vs citra (2026-12-21)
`tools/webgis_cek_grid.py`: menggeser masker SEA-Rice terhadap WorldCover cropland (±20 piksel): kecocokan puncak 99% pada offset 0, turun ke ≤94% pada geser 4 piksel → **tidak ada pergeseran posisi grid**. Ketidakcocokan visual berasal dari (a) overlay diperbesar buram oleh browser (diperbaiki: kanvas piksel tajam), dan (b) masker SEA-Rice 2021 yang mencakup permukiman/pohon dalam sel 200 m: dari 9.933 sel, 562 punya permukiman >10% dan 1.690 punya pohon >10% menurut WorldCover; fraksi padi ≥80% menyisakan 6.840 sel. `tools/webgis_tambah_fraksi.py` menambahkan fraksi per sel ke `sel.json`; peta kini punya penggeser fraksi padi (bawaan 80%) dan penyaring permukiman/pohon (bawaan aktif; 6.684 sel tampil). Kedua penyaring memakai peta sementara yang belum divalidasi.

## Detektor penggenangan kausal (2026-12-21; eksplorasi, BUKAN validasi)
Berkas: `tools/deteksi_kausal.py` (fungsi), `tools/deteksi_uji2024.py` (uji), `tools/deteksi_terapkan.py` (terapkan ke `webgis/sel.json`), `tools/deteksi_cek_skala.py`.
**Aturan** (ditetapkan sebelum angka dilihat): VH relatif per orbit, median 3 pengamatan terakhir (kausal); event bila VH halus turun ≥D dB dari maksimum 36 hari sebelumnya; tidak ada event baru sebelum VH naik ≥3 dB dari minimum sejak event. D dipilih = nilai terkecil dari {3,4,5,6,8} dengan laju piksel-berevent pada kontrol hutan DAN permukiman ≤10% per tahun.
**Uji 2024 (3×3 piksel, kontrol 240 hutan + 120 permukiman, 720 padi):**
| D (dB) | Hutan | Permukiman | Padi (≥1 event) | Event/piksel-tahun padi |
|---|---|---|---|---|
| 3 | 23,8% | 38,3% | 99,3% | 2,61 |
| 4 | 2,5% | 15,0% | 96,4% | 2,09 |
| **5 (terpilih)** | **0,0%** | **6,7%** | **87,5%** | **1,57** |
| 6 | 0,0% | 1,7% | 66,5% | 1,01 |
| 8 | 0,0% | 0,0% | 22,9% | 0,28 |
Dengan D=5 pada padi: 65% minimum retrospektif punya event kausal dalam [−60,+30] hari; 71% event cocok dengan minimum retrospektif; selisih (event − minimum retrospektif) p10/p25/median/p75/p90 = −21/−12/−3/0/+9 hari (41% event ≥6 hari sebelum minimum, 14% ≥6 hari sesudahnya). Artinya event muncul pada fase penurunan, **sekitar bersamaan atau lebih awal dari minimum, tanpa jeda tunggu VH naik**; hubungannya dengan tanggal tanam sebenarnya belum diketahui. Pembanding adalah minimum retrospektif, bukan kebenaran lapangan.
**Penerapan 2025–2026 (sel 200 m, ambang tidak disetel ulang):** event terkumpul pada Des 2025 (2.888), Jan 2026 (1.097), Mei–Jul 2026 (478/1.384/1.144) dan Des 2026 (583); 591 sel (fraksi padi ≥90%, filter bawaan) ≤40 hari sejak event, yaitu musim yang baru dimulai (algoritma minimum-berprominensi tidak melihatnya).
**Batas skala (penting):** ambang dikalibrasi pada rata-rata 3×3 piksel; pada sel 200 m petak bercampur dan rentang VH menyusut (median 5,97 dB vs 8,35 dB). Sel dengan fraksi padi ≥90%: 79% berevent; 70–90%: 27%; <70%: 6% (rentang ≈ kontrol, 3,58 dB). Detektor hanya bermakna pada sel yang cukup murni; bawaan peta kini 90%. **Laju palsu di skala sel belum diukur** (belum ada kontrol non-padi pada skala 200 m).
**Batasan lain:** normalisasi orbit memakai median seluruh deret (sedikit tidak kausal; operasi nyata perlu median berjalan); 35% minimum tidak tertangkap pada D=5; kontrol hanya 3 blok hutan/permukiman di satu tahun; event tanggal tidak sama dengan tanggal tanam (δ ditaksir hanya setelah ada data lapangan, lihat PRAREGISTRASI.md bagian 4.2); bukan dipra-registrasi karena dikembangkan setelah draf — bila dipakai untuk klaim, masukkan sebagai amendemen sebelum penguncian.

### Detektor kausal pada skala sel 200 m: laju palsu dan ambang akhir (2026-12-21; eksplorasi)
Skrip: `tools/kontrol_sel_ambil.py` (500 sel hutan WorldCover pohon ≥95% + 500 sel permukiman ≥50%, fraksi SEA-Rice <20%, seed 7; 102 pengamatan, 1 pengamatan 13 Des 2025 gagal terbaca), `tools/kontrol_sel_analisis.py`, `tools/deteksi_presisi_sel.py`, `tools/deteksi_terapkan.py <D>`.
**Rentang VH p5–p95 pada skala sel:** kontrol hutan median 1,68 dB, permukiman 1,34 dB (skala piksel 3×3: ±3,8 dB); sel padi murni (≥90%) 7,14 dB. Rata-rata 200 m menekan variasi non-padi jauh lebih kuat daripada variasi padi.
**Laju palsu skala sel (% sel berevent per periode ~1,21 tahun) dan sel padi ≥90% (n=5.463):**
| D (dB) | Hutan | Permukiman | Padi ≥90% (event/sel-tahun) |
|---|---|---|---|
| 2 | 4,0% | 4,2% | 99,6% (2,38) |
| 3 | 0,8% | 0,8% | 97,5% (2,03) |
| 4 | 0,2% | 0,2% | 91,0% (1,60) |
| 5 | 0,0% | 0,0% | 78,4% (1,13) |
| 6 | 0,0% | 0,0% | 55,2% (0,66) |
| 8 | 0,0% | 0,0% | 9,8% (0,09) |
Aturan terkunci (D terkecil dengan kontrol ≤10%) memilih D=2, yaitu **tepi bawah kisi**; kontrol non-padi tidak dapat menunjukkan event palsu di dalam sawah (penurunan VH saat pematangan/panen/hujan).
**Presisi terhadap minimum retrospektif pada sel padi murni (1.500 sel acak; BUKAN kebenaran lapangan):**
| D | Event/sel | % event dekat minimum [−60,+30] hari (prominensi 3 / 4 dB) | % minimum yang punya event (3 / 4 dB) | Median (event − minimum), hari |
|---|---|---|---|---|
| 2 | 2,85 | 71 / 63 | 92 / 92 | −27 / −29 |
| 3 | 2,45 | 81 / 74 | 92 / 94 | −18 / −18 |
| 4 | 1,92 | 88 / 85 | 79 / 86 | −12 / −12 |
| 5 | 1,33 | 93 / 91 | 58 / 65 | −8 / −9 |
| 6 | 0,80 | 95 / 94 | 36 / 40 | −4 / −5 |
Minimum retrospektif: 2,12 (3 dB) dan 1,87 (4 dB) per sel.
**Keputusan (AMENDEMEN PASCA-HASIL):** D=2 memicu terlalu awal dan 29–37% event tidak dekat minimum mana pun, jadi **D=4 dipasang di peta** (lulus kontrol skala sel 0,2%, 85–88% event dekat minimum, 79–86% minimum tertangkap, 1,92 event/sel ≈ jumlah siklus retrospektif). Pilihan ini dibuat sesudah melihat hasil D=2 dan karenanya diberi label eksploratori; kriteria dua syarat (kontrol ≤10% DAN ≥80% event dekat minimum pada kedua prominensi) dituliskan untuk dikunci pada versi pra-registrasi berikutnya, yang kemudian harus diuji ulang pada data baru.
**Hasil di peta (D=4, 9.933 sel; kelas 0/1/2/3/4/5):** 3.264 / 1.444 / 154 / 111 / 186 / 4.774. Selaras dengan kelemahan lama: sel yang baru menunjukkan penurunan VH (≤40 hari) terlihat tanpa menunggu VH naik.
**Batasan:** pembanding hanya minimum retrospektif (dari data yang sama); jumlah event ±12 hari lebih awal daripada minimum, hubungan dengan tanggal tanam tetap tak diketahui; pengamatan 13 Des 2025 hilang; kontrol hanya dari satu periode.

### Pipeline pembaruan otomatis: uji kesetaraan (2026-12-21)
`tools/perbarui.py` (hitung ulang seluruh deret untuk 9.933 sel dari katalog terbuka, 103 pengamatan, 0 gagal; ±60 menit di komputer lokal) dibandingkan dengan `webgis/sel.json` yang sudah terbit (`tools/perbarui_bandingkan.py`): sel sama 9.933; tanggal penanda identik 99,4%; selisih ≤6 hari 99,7%; kelas sama 99,8%; berevent hanya di salah satu: 5 sel (berevent 6.669 lama vs 6.664 baru), maks selisih tanggal 300 hari pada kasus tepi. **Dinilai setara.** Workflow `perbarui.yml` dijadwalkan tiap Senin 03:00 UTC (≥8 minggu tanpa kegagalan diperlukan untuk syarat operasional vii). Pengaman: batal bila <90% item terbaca, bila tidak ada pengamatan baru, atau bila sel berevent turun <50%.

### Sawah yang tidak tercakup grid dashboard (2026-12-21)
Laporan pengguna: beberapa lahan yang tampak sawah di citra tidak berwarna. Diukur dengan `tools/cek_omisi_masker.py` (grid 167×167 sel 200 m; fraksi SEA-Rice, cropland WorldCover 2021 kelas 40, crops IO-LULC 2021 kelas 5). Eksplorasi; tutupan lahan bukan kebenaran lapangan.
- Sel mayoritas cropland (WorldCover ≥50%): **13.852**; yang tampil di dashboard (filter bawaan): **5.460 (39%)**.
- Yang tidak tampil: (a) **4.324** ada di masker SEA tetapi tersaring (fraksi padi <90%, permukiman/pohon >10%); (b) **4.068** tidak masuk masker (fraksi SEA <50%; 3.062 punya 0<f<0,5, median 0,24; hanya 511 tanpa piksel SEA sama sekali; 3.520 juga crops ≥50% menurut IO-LULC).
- Sel tampil yang bukan cropland menurut WorldCover: 2 (0%). Jadi masalahnya **cakupan (omisi), bukan salah-tampil**.
- Penyebab teknis: deret VH tiap sel dirata-ratakan dari **semua** piksel 200 m (`Resampling.average`), bukan hanya piksel padi, sehingga sel campuran terencerkan; pada uji skala sel, sel fraksi <70% hanya 6% yang berpenanda. Karena itu masker dan filter dipertahankan di 200 m. Cropland ≠ padi (ada palawija, bera); angka 13.852 adalah batas atas kasar.
- Perbaikan dashboard: kotak pilihan "Tampilkan lahan yang tidak dianalisis" (arsiran oranye = campuran tersaring; magenta = cropland di luar masker, daftar statis `webgis/tak_tercakup.json`); kartu kotak menyebut alasan; panel Info menyebut 39%; tepi kotak dipertajam. **Belum** memperbaiki cakupan itu sendiri.
- Opsi perbaikan nyata (belum dikerjakan; butuh amandemen pra-registrasi dan kalibrasi ulang D): rata-rata VH hanya pada piksel padi 10 m di dalam sel (bukan seluruh sel), atau analisis tingkat petak dengan batas LBS.

### Uji rata-rata VH hanya pada piksel padi 10 m (2026-12-21): kriteria gagal, metode TIDAK diganti
Pertanyaan: apakah menghitung VH sel hanya dari piksel padi SEA-Rice (bukan seluruh sel 200 m) memperluas cakupan tanpa menurunkan mutu? Skrip: `tools/uji_piksel_padi_ambil.py` (103 pengamatan, 0 gagal, ±21 menit; grid 10 m, 20×20 piksel per sel; himpunan: piksel padi, seluruh sel, subset acak 60 dan 200 piksel untuk kontrol berjumlah piksel setara), `tools/uji_piksel_padi_analisis.py` (kriteria dikunci di dalam skrip SEBELUM angka dilihat), `tools/uji_piksel_padi_pascahoc.py` (pasca-hasil). Tidak mengubah `sel.json`.

**Hasil kriteria terkunci:**
| Kriteria | Hasil | Status |
|---|---|---|
| K1 kontrol hutan/permukiman, D=4, ≤1% sel dengan event palsu, jumlah piksel setara (60 dan 200) | 0,2–0,4% di semua himpunan (seluruh sel: 0,2–0,4%) | LOLOS (syarat minimal 60 piksel padi) |
| K2 tidak ada pengenceran: laju berpenanda tiap kelompok piksel ≥0,8× kelompok ≥360 piksel (93%) | 60–119 px: 21%; 120–239: 30%; 240–359: 61%; ≥360: 93% | **GAGAL** |
| K3 tidak mundur: pada sel yang kini tampil, ≥90% tanggal penanda terakhir selisih ≤12 hari | 4.887/4.996 = 98%, median selisih 0 hari | LOLOS |
| K4 presisi event vs minimum retrospektif pada sel baru ≥80% | 76% (1.500 sel baru acak; minimum yang punya event 62%) | **GAGAL** |

**Keputusan:** sesuai aturan, semua kriteria harus terpenuhi → **metode piksel-padi tidak dipakai dan data terbit tidak diganti**.

**Temuan:**
- Rata-rata piksel padi jauh lebih baik daripada rata-rata seluruh sel pada sel campuran (berpenanda: 21% vs 2% pada 60–119 px; 30% vs 7% pada 120–239 px; rentang dinamis median 4,4 vs 2,2 dB), jadi pengenceran memang penyebab utama. Pada ≥360 px keduanya sama (93% vs 92%), sehingga sel yang kini tampil tidak berubah (K3).
- Cakupan bila semua sel ≥60 piksel padi dipakai: 14.432 sel (kini 5.462 tampil); cropland WorldCover tercakup 88% (kini 39%). Tetapi **laju penanda turun mengikuti jumlah piksel padi** (22% pada 60–119 px → 69% pada 300–359 px → 81% pada ≥360 px), dan presisi hanya ≥80% pada ≥300 piksel (pasca-hasil: 70% / 76% / 78% / 79% / 83% / 75% untuk 60–119 / 120–179 / 180–239 / 240–299 / 300–359 / ≥360).
- Penjelasan yang mungkin (belum bisa dibedakan tanpa data lapangan): (a) piksel padi pada sel jarang di masker SEA-Rice sebagian bukan padi (kesalahan komisi masker), (b) sawah dengan jadwal tanam tak serempak atau tidak digenangi pada periode ini, (c) derau lebih besar pada piksel sedikit. Presisi terhadap minimum retrospektif hanya konsistensi internal, bukan akurasi.
- Opsi pasca-hasil (BUKAN kriteria terkunci, tidak diterapkan): ambang ≥300 piksel padi (≥75% sel) menambah ±1.890 sel baru (1.814 + 75) dengan presisi internal 83%; pemakaiannya baru sah bila diuji dengan data lapangan (usulan: masukkan beberapa petak kelas ini pada rencana sampel sebagai analisis sekunder).
