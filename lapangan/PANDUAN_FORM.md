# Panduan formulir lapangan (ODK/KoboToolbox)

Berkas: `form_petak_padi.xlsx` (XLSForm, lolos validasi pyxform 5.0.0; **belum diuji di ponsel**), `kandidat_lokasi.csv` (daftar kandidat A2) dan `kandidat_lokasi_a3.csv` (strata tambahan A3, sel campuran). Dibuat dari `PROTOKOL_LAPANGAN.md`. Saya tidak mendaftarkan akun atau mengunggah apa pun; langkah-langkah di bawah Anda lakukan sendiri.

## 1. Pasang formulir
1. Buat akun di KoboToolbox (kf.kobotoolbox.org) atau pakai server ODK milik institusi. Data lokasi dan foto akan tersimpan di server itu: baca kebijakan privasinya dulu dan pastikan proyek **tidak publik**.
2. Proyek baru > *Upload an XLSForm* > pilih `form_petak_padi.xlsx` > *Deploy*.
3. Di ponsel Android pasang **KoboCollect** (atau ODK Collect), arahkan ke server dan proyek itu, lalu unduh formulir saat masih ada sinyal. Formulir bekerja offline; kirim saat ada sinyal.
4. **Uji dulu di ponsel** dengan satu petak latihan (mis. halaman rumah) sebelum turun ke lapangan: gambar poligon, isi semua jenis kunjungan (awal, pantau, panen), dan cek hasil di server. Bila ada pesan galat atau kolom aneh, kabari saya.

## 2. Alur per petak
| Kunjungan | Kapan | Isi utama |
|---|---|---|
| **Awal** | pertama kali petak dicatat | status lokasi, titik GPS, foto, **poligon**, sistem air, musim, kondisi lahan, tanggal olah tanah/penggenangan, tanggal sebar, tanggal tanam, varietas |
| **Pantau** | tiap 12–14 hari (selaras interval Sentinel-1) | fase, tinggi tanaman, tinggi air, tanggal olah baru bila ada, foto |
| **Panen** | saat/segera sesudah panen | tanggal panen, ubinan (6,25 m² baku BPS), kadar air, foto |

- **ID petak** tetap `P001`, `P002`, … dan harus persis sama di semua kunjungan. Catat ID ↔ lokasi di buku Anda sendiri.
- **Kode petani** memakai kode, bukan nama. Nama dan telepon disimpan di buku kontak terpisah dan jangan diunggah.
- Persetujuan petani ditanyakan di awal; bila "tidak", formulir berhenti.

## 3. Dua tambahan di luar protokol (dan alasannya)
- **Tanggal mulai olah tanah/penggenangan pertama (`tgl_olah`, `tgl_olah_pantau`)**. Radar mengukur penurunan VH akibat pengolahan/penggenangan, bukan tanggal tanam. Tanpa tanggal ini, selisih penanda terhadap tanggal tanam tidak bisa ditaksir. Tanyakan ke petani, dan bila memungkinkan lihat langsung.
- **Status lokasi (`status_lokasi`)**: sawah aktif, sawah bera, bukan sawah, atau tidak dapat diakses. Ini mengukur kebenaran masker padi sementara (SEA-Rice 2021) di titik kandidat, yang belum pernah diuji.
Juga ditambahkan `akurasi_tanggal` dan `sumber_tanggal` supaya tanggal dari ingatan petani bisa ditimbang berbeda dari tanggal yang Anda lihat sendiri.

## 4. Memakai daftar kandidat
`kandidat_lokasi.csv` berisi 8 blok ruang (±2 km) × 5 sel utama + 3 cadangan. Sel 200 m itu terdiri atas beberapa petak: pilih **satu petak terdekat dengan titik tengah** sel yang tepinya jelas dan luasnya ≥0,3 ha, lalu isi `id_sel` di formulir. Bila sel tidak dapat dicapai, pakai cadangan di blok yang sama dan tulis di catatan.
- **Strata A3 (tambahan, PRAREGISTRASI 4.7):** `kandidat_lokasi_a3.csv` berisi 6 blok (C1–C6) × 5 sel utama + 3 cadangan, yaitu sel campuran yang kini tidak ditampilkan di peta (≥75% piksel padi tetapi ada permukiman/pohon atau fraksi padi <90%). Cara mengerjakannya **sama persis** dengan A2: satu petak terdekat titik tengah, tepi jelas, ≥0,3 ha, isi `id_sel`. Pilih petak yang **benar-benar di dalam sawah**; bila tidak ada sawah di sel itu, isi `status_lokasi` = bukan sawah (itu data yang kita perlukan, jangan diganti diam-diam). Aturan: `tools/kandidat_lokasi_a3.py` (seed 13). Berkas ini tambahan, bukan pengganti daftar A2.
- Daftar dipilih **acak** dengan aturan tertulis di `tools/kandidat_lokasi.py` (seed 11) dan **tidak memakai hasil detektor**. Jangan membuka peta webgis untuk memilih atau memberi label petak; bila Anda melihat kelas peta lebih dulu, data lapangan tidak lagi independen.
- Daftar hanya mencakup dataran utara (masker padi hanya meliputi inti 107,65–107,95°BT, 6,35–6,65°LS). Zona berbukit/pegunungan belum terwakili; itu keterbatasan, bukan kelengkapan.

## 5. Kecukupan data (jujur)
- 40 petak (8 blok × 5) adalah **pilot eksplorasi**: cukup untuk menaksir selisih tanggal penanda vs olah tanah, memeriksa apakah formulir praktis, dan menghitung ketepatan masker. **Tidak cukup untuk klaim akurasi**; `PRAREGISTRASI.md` mensyaratkan ≥40 petak uji dan ≥6 blok uji per keluaran, dan itu di luar data latih.
- Kebenaran dikumpulkan sebelum Anda melihat keluaran model. Bagian uji dikunci sebelum modeling (hash), bukan dipilih setelah melihat galat.
- Musim yang sedang berjalan (tanam mulai Nov–Des 2026, panen kira-kira Mar–Apr 2027) adalah satu musim; dua musim lagi diperlukan untuk uji lintas musim.

## 6. Pemetaan ke skema protokol
| Protokol | Kolom formulir |
|---|---|
| id_petak, tanggal_kunjungan | `id_petak`, `tanggal_kunjungan` |
| poligon | `poligon` (geoshape) + `luas_m2` otomatis |
| tgl_sebar, tgl_tanam, metode | `tgl_sebar`, `tgl_tanam`, `metode` + `umur_bibit_hari` otomatis |
| varietas, sumber_air | `varietas`, `sistem_air` |
| fase, tinggi_air_cm | `fase`, `tinggi_air_cm` (+ `tinggi_tanaman_cm`) |
| tgl_panen, hasil_ubinan_kg, kadar_air_persen | `tgl_panen`, `hasil_ubinan_kg`, `kadar_air_persen` (+ `luas_ubin_m2`, `hasil_t_ha` otomatis) |
| foto, catatan | `foto_lokasi`, `foto_pantau`, `foto_panen`, `catatan`, `gangguan` |

## 7. Pengolahan setelah data terkumpul
Ekspor CSV/GeoJSON dari server, simpan di `lapangan/data/` (jangan taruh di folder publik atau repositori), dan beri tahu saya. Langkah berikutnya: bandingkan `tgl_olah` dengan tanggal penanda detektor per petak, taksir δ **hanya pada petak latih**, dan hitung ketepatan masker dari `status_lokasi`.
