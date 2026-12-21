# Protokol data lapangan (usulan; jumlah sampel belum diverifikasi dari sumber)

Tujuan: acuan independen untuk (a) tanggal tanam, (b) fase/usia, (c) tanggal panen, (d) hasil. Tanpa ini, tahap G2 sampai G5 tidak boleh diklaim.

## Prinsip
- Acuan harus independen dari data yang dipakai membuat model dan dikumpulkan tanpa melihat peta model.
- Bagi uji berdasarkan blok ruang dan musim (bukan acak per piksel).
- Catat dua tanggal terpisah: tanggal sebar semai dan tanggal tanam pindah (atau tabela/tanam benih langsung). Usia harus dilabeli HST atau HSS.
- Unit pengamatan: **poligon petak** (jejak GPS tepi petak), bukan titik tunggal, karena piksel 10 m.
- Pilih petak dengan luas ≥0,3 ha dan tepi jelas supaya piksel murni cukup banyak; catat juga petak kecil sebagai strata terpisah.

## Rancangan sampel (usulan, bukan angka tervalidasi)
- Strata: sistem air (irigasi teknis, setengah teknis, tadah hujan) × zona (hulu/tengah/hilir saluran) × waktu tanam (awal/tengah/akhir musim).
- Target awal: ±60–120 petak per musim, 2–3 musim (angka minimal per kelas belum ditemukan di teks Olofsson yang terbaca; bila memakai estimator berstrata, tentukan lewat perhitungan varians dengan data pilot).
- Pisahkan ±30% petak untuk uji akhir dan kunci di awal (pre-registration).

## Pengamatan per petak
1. Awal musim (sebelum atau saat tanam): poligon petak, luas, tanggal sebar, tanggal tanam pindah, varietas, metode tanam, sumber air, kondisi lahan (genangan/olah tanah), foto.
2. Kunjungan tiap ±12–14 hari (selaras dengan interval Sentinel-1): fase (anakan, primordia, bunting, berbunga, pengisian, masak), tinggi tanaman, tinggi air, foto bertanggal. Alternatif murah: wawancara petani plus foto.
3. Panen: tanggal panen dan metode, serta hasil. Untuk hasil pakai ubinan 2,5 × 2,5 m (ikut praktik BPS) atau data penggilingan; catat kadar air.
4. Gangguan: banjir, kekeringan, hama, gagal tanam.

## Alat
- ODK Collect atau KoboToolbox (gratis, offline, ekspor CSV/GeoJSON). Skema kolom di bawah.
- GPS ponsel dengan akurasi dilaporkan; poligon digambar dari jejak keliling petak.

| kolom | tipe | catatan |
|---|---|---|
| id_petak | teks | unik, tetap |
| tanggal_kunjungan | tanggal | |
| poligon | geoshape | jejak keliling |
| tgl_sebar | tanggal | semai |
| tgl_tanam | tanggal | tanam pindah; kosong bila tabela |
| metode | pilihan | tapin / tabela |
| varietas | teks | |
| sumber_air | pilihan | irigasi / tadah hujan / lainnya |
| fase | pilihan | air-olah / anakan / bunting / berbunga / pengisian / masak / panen / bera |
| tinggi_air_cm | angka | |
| tgl_panen | tanggal | |
| hasil_ubinan_kg | angka | luas ubin dicatat |
| kadar_air_persen | angka | |
| foto | gambar | |
| catatan | teks | gangguan |

## Etika dan keselamatan data
- Minta persetujuan petani secara lisan atau tertulis; jelaskan tujuan; jangan menerbitkan nama atau lokasi pribadi tanpa izin (agregasi lokasi bila dipublikasikan).
- Simpan kontak petani terpisah dari data analisis.
