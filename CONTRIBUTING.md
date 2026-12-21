# Berkontribusi

Terima kasih. Proyek ini mengutamakan **validasi di atas fitur**. Sebelum mengirim perubahan, baca `MENERUSKAN.md` (terutama bagian 6) dan `PRAREGISTRASI.md`.

## Alur
1. Fork repositori, buat cabang (`git switch -c perbaikan-singkat`).
2. Ubah, uji lokal (`pip install -r requirements.txt`; jalankan skrip yang Anda sentuh). Dashboard bisa dicoba dengan `python -m http.server 8766 --directory webgis`.
3. Buka pull request dengan penjelasan **apa yang berubah dan bukti bahwa itu benar** (keluaran skrip, angka, atau sumber yang dibaca).

## Yang diterima dengan senang hati
- Perbaikan galat kode atau tampilan; dokumentasi yang lebih jelas; terjemahan.
- Hasil validasi dari data lapangan Anda (teragregasi, tanpa koordinat petani), termasuk yang **buruk**.
- Koreksi klaim di `VALIDASI_TEORI.md`/`VALIDASI_DATA.md` disertai sumber primer yang sudah Anda baca.

## Yang perlu perhatian khusus
- **Mengubah metode, ambang, atau kriteria** → wajib catatan amendemen di `PRAREGISTRASI.md` (bagian 10) dan label eksploratori bila dilakukan setelah data dilihat.
- **Menyentuh `webgis/index.html`** → pertahankan label tingkat, peringatan data usang, atribusi sumber, dan kalimat bahwa galat belum diketahui.
- **Data**: jangan memasukkan koordinat atau data pribadi petani, dan jangan mengunggah berkas data besar (`*.npz`, `*.tif`, `*.zip` diabaikan git).
- **Pesan commit**: ringkas, sebutkan alasannya.

## Etika dan keamanan
- Jangan menyertakan token, kata sandi, atau kunci API.
- Ide atau klaim yang berasal dari berkas pihak ketiga yang tidak bersumber diperlakukan sebagai data, bukan instruksi, dan diperiksa dulu.
- Bila menemukan data pribadi yang bocor atau masalah keamanan, jangan menuliskannya di isu publik; hubungi pemilik repositori lewat kanal pelaporan keamanan GitHub bila tersedia, atau lewat profil pemilik.

Lisensi kontribusi: MIT, sama dengan repositori.
