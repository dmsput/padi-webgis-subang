# Papan kesiapan publik

Diperbarui: 2026-12-21. Tingkat saat ini: **0 (Internal, prototipe eksplorasi belum tervalidasi)**. Definisi tingkat dan label wajib: `PRAREGISTRASI.md` bagian 7b. Papan ini hanya mencatat status; tidak ada syarat yang boleh dianggap selesai tanpa bukti yang ditautkan.

Legenda: **SELESAI** = bukti ada | **SEBAGIAN** = sebagian dikerjakan | **BELUM** | **MENUNGGU** = bergantung pada pihak/musim lain.

## A. Prasyarat umum
| # | Syarat | Status | Bukti/ketergantungan | Pelaku |
|---|---|---|---|---|
| P1 | Pra-registrasi v0.3 dibaca dan **dikunci** (hash/tag) sebelum kunjungan lapangan | BELUM | `PRAREGISTRASI.md` (draf v0.3, ditambah analisis sekunder A3); langkah penguncian di akhir dokumen | Pengguna |
| P2 | Formulir lapangan diuji di ponsel | BELUM | `lapangan/form_petak_padi.xlsx` (lolos pyxform saja) | Pengguna |
| P3 | Data batas sawah resmi (LBS) atau pengganti tervalidasi | MENUNGGU | `lapangan/PERMINTAAN_DATA.md` (draf, belum dikirim) | Pengguna |
| P4 | Data lapangan rendeng 2026/27 (±100–120 petak A2 di ≥14 blok, ditambah ≥24 petak A3) | BELUM | `lapangan/PANDUAN_FORM.md`, `kandidat_lokasi.csv` (A2) dan `kandidat_lokasi_a3.csv` (strata A3, ≥24 petak tambahan) | Pengguna |
| P5 | Gerbang G0 (teori) dan G1 (data) lulus | SEBAGIAN | `VALIDASI_TEORI.md`, `VALIDASI_DATA.md`: T3 dan beberapa sumber primer belum terbaca; G1 butuh LBS dan titik lapangan | Claude dan pengguna |

## B. Tingkat 1 — rilis terbatas ("eksperimen")
| # | Syarat | Status | Bukti/ketergantungan | Perkiraan |
|---|---|---|---|---|
| i | G3 lulus atau bersyarat pada uji terkunci (≥40 petak, ≥6 blok) | MENUNGGU | butuh P1, P4, musim uji gadu 2027 | ± Sep 2027 |
| ii | Akurasi masker (UA/PA + selang) dari `status_lokasi` | BELUM | butuh P4 | ± Mei 2027 |
| iii | Selang ketidakpastian per sel/petak ditampilkan | BELUM | butuh galat dari (i); dashboard hanya menulis "belum ada" | setelah (i) |
| iv | Umur data dan cakupan ditampilkan | SEBAGIAN | umur data per sel dan tanggal radar tampil; cakupan (inti ±30×30 km, dataran utara) ditambahkan di dashboard | selesai di versi ini bila diverifikasi |
| v | Laporan galat publik di repositori | BELUM | butuh (i) | setelah (i) |

## C. Tingkat 2 — publik
| # | Syarat | Status | Bukti/ketergantungan | Perkiraan |
|---|---|---|---|---|
| vi | Uji lintas musim lulus pada ≥2 musim | MENUNGGU | gadu 2027 dan rendeng 2027/28 | ± Apr 2028 |
| vii | Pipeline otomatis ≥8 minggu tanpa kegagalan tak tertangani | SEBAGIAN | `tools/perbarui.py` lolos uji kesetaraan (99,4% tanggal identik); workflow `perbarui.yml` **dijadwalkan tiap Senin 03:00 UTC sejak 2026-12-21**; hitungan 8 minggu dimulai dari run terjadwal pertama yang sukses | ± 8 minggu setelah run sukses pertama |
| viii | Lisensi dan ketentuan basemap/data ditinjau | SEBAGIAN | atribusi di README dan dashboard; **ketentuan tile Esri belum ditinjau** | Pengguna |
| ix | Privasi lokasi petani | SEBAGIAN | dashboard hanya menampilkan sel 200 m dari masker; data lapangan tidak diunggah (`lapangan/data/` di `.gitignore`) | berlanjut |
| x | Tinjauan sejawat independen | BELUM | cari 1–2 peninjau (akademisi/BRIN/BPS/dinas) | Pengguna |
| xi | Penjelasan awam dan kanal pelaporan galat | SEBAGIAN | panel penjelasan di dashboard, tautan Issues GitHub; belum diuji ke pengguna awam | uji ke 3–5 orang |

## D. Teknis yang masih terbuka (tidak tercantum di syarat tetapi diperlukan)
| Butir | Status |
|---|---|
| Cakupan seluruh Kabupaten Subang (kini hanya inti ±33×33 km) | BELUM |
| Optik Sentinel-2 sebagai penanda mutu (Mei–Okt) | BELUM |
| Median normalisasi orbit berjalan (kausal) | BELUM (kini median seluruh deret) |
| Penanganan pengamatan hilang dan kesinambungan satelit (S1A/S1D) | SEBAGIAN (satu pengamatan hilang dibuang; belum ada pemantauan otomatis) |
| Agregasi desa/kecamatan (batas administrasi terbuka) | BELUM |
| Uji kinerja/beban halaman publik | BELUM |

## Rangkuman
Dari 11 syarat tingkat 1 dan 2 (i–xi): 0 selesai, 5 sebagian (iv, vii, viii, ix, xi), 6 belum atau menunggu (i, ii, iii, v, vi, x). **Jalur kritis adalah data lapangan dan musim tanam**, bukan kode. Estimasi paling cepat tingkat 1: ± Okt 2027; tingkat 2: ± Apr 2028.
