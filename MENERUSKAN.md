# Meneruskan proyek ini (panduan fork dan serah-terima)

Proyek ini dibuka agar siapa pun boleh **mem-fork dan melanjutkannya**. Dokumen ini menjelaskan apa yang sudah ada, apa yang belum, cara menjalankannya, dan aturan yang harus dijaga agar hasilnya tidak menyesatkan. Baca juga `README.md`, `KESIAPAN_PUBLIK.md`, dan `PRAREGISTRASI.md`.

## 1. Status jujur saat serah-terima
- **Tingkat 0 (internal): prototipe eksplorasi, belum tervalidasi.** Tidak ada satu pun data lapangan. Galat tidak diketahui. Jangan mempromosikan dashboard sebagai data resmi atau akurat.
- Yang **ada**: pembuktian teori dan data (`VALIDASI_TEORI.md`, `VALIDASI_DATA.md`), peta sementara 200 m dari radar Sentinel-1 (`webgis/`), detektor penggenangan kausal (`tools/deteksi_kausal.py`), pembaruan data otomatis (`tools/perbarui.py`, workflow mingguan), formulir lapangan dan daftar petak acak (`lapangan/`), draf pra-registrasi v0.3.
- Yang **belum ada**: data lapangan (jalur kritis), pra-registrasi yang dikunci, replikasi metode terpublikasi (G2), uji lokal terkunci (G3), tinjauan sejawat, cakupan seluruh Subang, produktivitas (G5). Rinciannya di `KESIAPAN_PUBLIK.md` (0 dari 11 syarat selesai).
- Batas yang sudah terukur: dari ±13.850 sel cropland, hanya 39% yang tampil di peta (lihat `VALIDASI_DATA.md`, bagian cakupan). Uji rata-rata piksel padi gagal dua kriteria terkunci (tidak diterapkan).
- Sebagian besar dokumen dan kode ditulis dengan bantuan Claude (asisten AI). **Perlakukan semua klaim sebagai usulan yang harus Anda periksa**, terutama ambang di `PRAREGISTRASI.md` (tertulis sebagai usulan, bukan dari literatur).

## 2. Mulai cepat: dashboard milik Anda sendiri (±10 menit)
1. Klik **Fork** di GitHub (ke akun atau organisasi Anda).
2. Di fork: **Settings → Pages → Build and deployment → Source: GitHub Actions**.
3. Tab **Actions** → aktifkan workflow bila diminta → jalankan **Terbitkan dashboard (GitHub Pages)** (Run workflow). Dashboard muncul di `https://<akun>.github.io/<nama-repo>/`. Tautan di dalam dashboard otomatis mengikuti fork Anda.
4. (Opsional) Jalankan **Perbarui data dashboard (manual)** untuk menarik data radar terbaru. Butuh internet ke Planetary Computer; tanpa akun. Satu run ±2–3 menit di GitHub.
5. **Jadwal mingguan tidak aktif otomatis di fork** (aturan GitHub). Aktifkan di tab Actions bila Anda ingin pembaruan tiap Senin. Workflow akan berhenti sendiri bila repo tidak ada aktivitas 60 hari.
6. Jangan menghapus peringatan "Prototipe eksplorasi, belum tervalidasi" selama syarat tingkat 1 di `PRAREGISTRASI.md` (7b) belum terpenuhi.

## 3. Menjalankan skrip di komputer sendiri
```
python -m venv .venv
.venv\Scripts\activate          # Windows;  Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python tools/cek_akses_data.py  # uji akses data terbuka, hanya membaca metadata
```
- Skrip di Windows mengatur `PROJ_LIB`/`GDAL_DATA` ke bawaan rasterio (proj.db sistem yang lama bisa merusak pembacaan).
- Folder `data_sementara/` **tidak ada di repo** (diabaikan git). Isinya dibangun ulang oleh skrip.
- **Masker SEA-Rice-Ci10**: unduh sendiri dari Zenodo, DOI `10.5281/zenodo.10707621`, berkas `GEE_SEA_Rice_Ci10-20240226.zip` (±547 MB, CC BY 4.0, MD5 `38840549b3d03a0dc0588f812a126a61`). Ekstrak ubin `ci10_35.tif` (menutupi Subang) dan `ci10_42.tif` ke `data_sementara/sea_rice_ci10_ubin/`. Hati-hati: nilai piksel terbaca 0/1/2, **bukan** −1/−2/−3 seperti di halaman Zenodo; arti kelasnya belum dikonfirmasi (dipakai hanya sebagai masker biner >0).
- Urutan membangun data (hanya perlu bila Anda mengubah masker/grid; `webgis/sel.json` yang terbit sudah memuat daftar sel dan menjadi **masukan** `perbarui.py`, jangan dihapus):
  1. `tools/webgis_hitung.py` membuat grid 167×167 sel 200 m dan deret VH awal; 
  2. `tools/webgis_tambah_fraksi.py` menambah komposisi f/c/b/t per sel; 
  3. `tools/perbarui.py` menghitung ulang deret dan penanda kausal (D=4 dB) dari katalog terbuka.
  Catatan: docstring beberapa skrip lama masih menyebut D=5 atau parameter lama; nilai yang berlaku tercantum di `PRAREGISTRASI.md` 4.6 dan `webgis/sel.json` (`meta.detektor`).
- Uji yang bisa diulang: `tools/uji_piksel_padi_ambil.py` lalu `uji_piksel_padi_analisis.py` (±21 menit baca data); `tools/cek_omisi_masker.py`; `tools/perbarui_bandingkan.py`.

## 4. Peta isi repo
| Berkas/folder | Isi |
|---|---|
| `PRAREGISTRASI.md` | algoritma, pembagian data, kriteria lulus/gagal, kelayakan publik bertingkat (draf v0.3, **belum dikunci**) |
| `VALIDASI_TEORI.md`, `VALIDASI_DATA.md` | bukti per klaim (dengan status) dan hasil uji data; termasuk hasil buruk |
| `KESIAPAN_PUBLIK.md` | papan status syarat tingkat 1 dan 2 |
| `webgis/` | dashboard statis (`index.html`, `sel.json`, `tak_tercakup.json`) yang diterbitkan Pages |
| `tools/` | skrip Python; `deteksi_kausal.py` inti detektor |
| `lapangan/` | protokol, formulir XLSForm, panduan, daftar petak acak A2 dan A3, draf permintaan data (belum dikirim) |
| `.github/workflows/` | `pages.yml` (terbit) dan `perbarui.yml` (pembaruan data) |

## 5. Pekerjaan terbuka (urutan saran)
**Jalur kritis (tanpa ini tidak ada rilis):**
1. Baca `PRAREGISTRASI.md`, ubah angka yang tidak Anda setujui, lalu **kunci versi Anda sendiri** (hash SHA-256 atau tag git di repo Anda) **sebelum melihat data lapangan**. Kunci di repo asal **tidak diwariskan** ke fork.
2. Uji formulir `lapangan/form_petak_padi.xlsx` di ponsel (KoboToolbox/ODK); dikerjakan 5–10 petak percobaan.
3. Kumpulkan data lapangan rendeng 2026/27 (±100–120 petak A2 di ≥14 blok, ditambah ≥24 petak strata A3), uji gadu 2027. Akses data pihak lain (LBS petak, KSA BPS, BMKG): draf permintaan di `lapangan/PERMINTAAN_DATA.md` **belum dikirim**; Anda yang memutuskan dan mengirim.
4. Jalankan uji terkunci sekali per versi algoritma; laporkan semuanya, termasuk yang gagal.

**Rekayasa (boleh paralel):** cakupan seluruh Subang (kini ±33×33 km inti), bendera kualitas optik Sentinel-2, median normalisasi berjalan (kini median seluruh deret), agregasi desa/kecamatan, uji beban dashboard, tinjau ketentuan tile Esri untuk situs publik (atau ganti basemap), perbarui versi action GitHub (peringatan Node 20).

**Ilmiah (setelah G3 lulus):** replikasi metode terpublikasi (G2), produktivitas (G5) dengan data ubinan, pra-registrasi terpisah.

## 6. Aturan yang harus dijaga
1. **Jangan mengubah ambang, parameter, atau kriteria setelah melihat data uji** tanpa mencatat amendemen berversi di `PRAREGISTRASI.md` (bagian 10) dan melabeli hasilnya eksploratori.
2. **Laporkan hasil negatif** (seperti uji piksel padi yang gagal). Jangan memilih subset petak setelah melihat galat.
3. **Label tingkat wajib** pada setiap tampilan (7b). Jangan menulis "akurat", "real-time", atau "seluruh sawah" tanpa angka galat dan selang kepercayaan.
4. **Data lapangan tidak boleh masuk repo publik**: koordinat petak dan data petani bersifat pribadi. `lapangan/data/` sudah diabaikan git; jangan menghapus aturan itu. Publikasikan hanya data teragregasi dengan izin.
5. **Jangan memakai peta sementara (SEA-Rice, WorldCover, IO-LULC) sebagai kebenaran lapangan.**
6. **Verifikasi sebelum mengutip**: setiap klaim di `VALIDASI_TEORI.md` punya status; yang belum dibaca dari sumber primer ditandai sebagai sekunder/BELUM. Jangan menaikkan status tanpa membaca sumbernya.
7. **Lisensi dan atribusi**: kode MIT (`LICENSE`). Data pihak ketiga punya ketentuan sendiri: Copernicus Sentinel (via Planetary Computer), SEA-Rice-Ci10 dan ESA WorldCover (CC BY 4.0), Esri World Imagery dan OpenStreetMap (atribusi di dashboard; ketentuan Esri untuk situs publik belum ditinjau).
8. Jangan mengirim permintaan data atas nama orang lain, dan jangan menyimpan kredensial atau token di repo.

## 7. Berkontribusi kembali
Lihat `CONTRIBUTING.md`. Singkatnya: fork → cabang → pull request ke repo asal untuk perbaikan umum (kode, dokumen, galat). Temuan galat atau hasil validasi dari wilayah Anda sangat membantu; bukalah isu dengan templat "Laporan galat". Anda tidak wajib mengirim balik; fork independen sah.
