# Pra-registrasi: algoritma tanggal tanam, usia, dan fase padi sawah (Subang)

**Status: DRAF v0.3 (2026-12-21), BELUM DIKUNCI.** (v0.2 menambahkan metode A2 kausal, rencana sampel, dan kriteria kelayakan publik; v0.3 menambahkan analisis sekunder A3 dan strata sampelnya; lihat log amendemen.) Dokumen ini berlaku mengikat hanya setelah bagian "Penguncian" (di akhir) diisi sebelum data lapangan apa pun dilihat. Draf ini ditulis oleh Claude atas permintaan pengguna; semua angka ambang adalah **usulan** yang boleh diubah **sebelum penguncian** dan tidak boleh diubah sesudahnya tanpa catatan amendemen.

Tujuan dokumen: menetapkan algoritma, sumber data, pembagian data, metrik, dan kriteria lulus/gagal **sebelum** ada data lapangan, sehingga ambang tidak disetel sesudah melihat hasil. Ini adalah koreksi langsung atas cacat skripsi lama (ambang EVI tidak pernah dinyatakan, validasi 20 titik purposif, kappa dipakai sebagai bukti akurasi). Dokumen turunan: `VALIDASI_TEORI.md` (bukti), `VALIDASI_DATA.md` (data dan hasil G1), `lapangan/PROTOKOL_LAPANGAN.md` (pengumpulan data).

## 0. Apa yang sudah dilihat sebelum dokumen ini ditulis (keterbukaan)
Keputusan di bawah dipengaruhi oleh hasil berikut. **Tidak satu pun memakai data lapangan** (belum ada).
- Bukti pustaka di `VALIDASI_TEORI.md` (T1–T16), termasuk bahwa aturan genangan Xiao hanya terbaca dari sumber sekunder dengan bentuk berbeda (T3).
- Simulasi sintetis penghalusan (`tools/sim_penghalusan.py`): tanggal tanam dari minimum EVI optik rusak bila ≥70% data hilang.
- Uji piksel G1: aturan offset Sentinel-2, fraksi optik bersih per piksel (Des 49,8% piksel tanpa pengamatan bersih; optik memadai hanya Mei–Okt), kewajaran Sentinel-1 RTC.
- Eksplorasi VH 2024 pada masker sementara SEA-Rice: gabungan tiga orbit menurunkan jarak median antar pengamatan dari 12 ke 5,7 hari; minimum ganda terlihat pada 52% piksel padi (18% dengan satu orbit); **laju minimum palsu di kontrol 22–28% pada prominensi 3 dB dan 3–11% pada 4 dB**.
- Detektor kausal (v0.2): kontrol 500 sel hutan + 500 sel permukiman pada skala 200 m (laju palsu 0,2% pada D=4 dB; rentang VH kontrol hanya ±1,5 dB) dan perbandingan dengan minimum retrospektif pada 1.500 sel padi murni (85–88% event dekat minimum pada D=4). **D=4 dipilih setelah melihat hasil D=2 yang memicu terlalu awal; itu amendemen pasca-hasil pada data eksplorasi, bukan pada data lapangan.**
- Uji rata-rata VH pada piksel padi 10 m (v0.3; `VALIDASI_DATA.md`): kriteria terkunci K2 (tanpa pengenceran) dan K4 (presisi ≥80% pada sel baru) **gagal**; laju penanda turun bersama jumlah piksel padi (21% pada 60–119 piksel padi → 69% pada 300–359 → 93% pada ≥360); presisi internal ≥80% hanya pada ≥300 piksel padi. **Ambang ≥300 piksel dipilih setelah melihat hasil itu (pasca-hasil, data satelit, bukan lapangan)** dan dijadikan hipotesis A3 yang diuji lapangan (bagian 4.7), bukan hasil terbukti.
Bagian eksplorasi itu dipakai hanya untuk memilih kandidat prosedur (bagian 4) dan syarat laju palsu (bagian 6); nilai akhir dipilih pada data latih lapangan, bukan dari eksplorasi.

## 1. Klaim yang boleh dan tidak boleh dibuat
**Boleh (bila kriteria lulus di bagian 6 terpenuhi, dan hanya untuk kondisi yang diuji):** perkiraan tanggal tanam (HST) dan usia padi di petak pada masker sawah yang dipakai, di Kabupaten Subang, musim yang termasuk dalam data lapangan, dengan galat dan selang kepercayaan yang dilaporkan.
**Tidak boleh:** (a) akurasi di luar Subang atau musim yang tidak diuji; (b) luas sawah atau intensitas tanam dari masker sementara; (c) pernyataan "real-time" tanpa menyebut jeda data (jeda akuisisi, jeda proses); (d) prakiraan produktivitas (G5) sebelum pra-registrasi terpisah; (e) memakai makna kelas SEA-Rice (1/2) sebelum dikonfirmasi; (f) klaim bahwa minimum VH = penggenangan = tanggal tanam tanpa uji lapangan.

## 2. Unit, definisi, dan keluaran
- **Unit analisis:** petak (poligon dari lapangan atau LBS). Piksel hanya sebagai antara.
- **Tanggal tanam (T_tanam):** tanggal **pindah tanam** (atau tanam benih langsung/tabela) di petak. **Tanggal sebar semai (T_sebar)** dicatat terpisah. Usia utama = **HST** (hari sejak T_tanam); HSS hanya dihitung dari T_sebar bila ada. Setiap angka usia diberi label HST atau HSS (T16).
- **Usia pada tanggal t:** `usia(t) = t − T̂_tanam` (HST). Ketidakpastian usia = ketidakpastian T̂_tanam (selang dari validasi, bagian 6).
- **Fase (kelas acuan lapangan dan peta):** dari tanggal tanam lapangan dan kelas LAPAN (T4): air/olah (sebelum tanam sampai 0 HST), vegetatif-1 (1–40 HST), vegetatif-2 (41–64), generatif-1 (65–96), generatif-2 (97 HST–panen), bera/panen. Kelas acuan lapangan **dihitung dari tanggal yang dicatat petugas**, tidak dari citra. Catatan: jendela ini dari sumber LAPAN yang diuji di luar Subang (T4); bila varietas Subang berbeda, laporkan sebagai batasan, jangan diubah setelah data uji dilihat.
- **Masker sawah:** primer = LBS Subang (D6) bila tersedia; **jika tidak**, hasil harus berlabel "masker sementara tidak tervalidasi" (SEA-Rice > 0, WorldCover, IO-LULC) dan tidak boleh diberi status LAYAK.
- **Keluaran yang diizinkan:** (T̂_tanam, usia, fase, ketidakpastian, tanda mutu, jumlah dan tanggal pengamatan pendukung) atau "tidak dilaporkan" (bagian 4.5).

## 3. Data dan prapemrosesan (dibekukan)
| Butir | Aturan |
|---|---|
| Sentinel-1 | Planetary Computer `sentinel-1-rtc`, VH (daya linear gamma0 → dB), IW; semua orbit relatif yang menutup petak (ascending dan descending); nodata −32768 dan NaN dibuang; rata-rata 3×3 per piksel, lalu rata-rata piksel murni dalam petak (piksel yang jatuh di tepi dibuang). Orbit dinormalkan dengan mengurangi median per (unit, orbit) pada jendela musim. Nama platform dan orbit disimpan |
| Sentinel-2 | Earth Search `sentinel-2-c1-l2a` (DN×0,0001 − 0,1), atau Planetary Computer dengan offset −0,1 **hanya bila** `s2:processing_baseline` ≥ 04.00; **jangan** memakai offset metadata Earth Search `sentinel-2-l2a` lama. De-duplikasi per (tanggal, tile): pilih baseline terbaru |
| Masker awan | SCL: buang 0, 1, 3, 8, 9, 10; kelas 2 dan 7 diuji sebagai sensitivitas; **kelas 6 (WATER) tidak dibuang** karena sawah tergenang |
| Indeks | EVI = 2,5(NIR−Red)/(NIR+6Red−7,5Blue+1); LSWI = (B8−B11)/(B8+B11) untuk Sentinel-2; band terverifikasi di T2 |
| Periode | Data latih/validasi dan uji ditetapkan di bagian 5; tahun kalender dipakai untuk pelaporan, tetapi deret dipotong ke jendela [T−60, T+180] hari di sekitar tiap kandidat agar siklus awal/akhir tahun tidak terpotong |
| Pencatatan | Tiap run mencatat: tanggal kueri katalog, versi kode, seed, versi paket, ID item |

## 4. Algoritma yang akan diuji
### 4.1 Pembanding (harus dikalahkan)
- **B1 (kalender):** T̂_tanam = median T_tanam data latih dalam strata (irigasi × zona × waktu tanam). Tanpa satelit. Bila A tidak lebih baik daripada B1, tidak ada klaim.
- **B2 (EVI-minimum, mirip PhenoRice):** tanggal EVI minimum siklus sesudah Savitzky-Golay atau penghalus lain yang dipilih di data latih (T9, T8). Dipakai sebagai pembanding optik, **bukan** sebagai metode utama.
- **B3 (aturan genangan optik):** tanggal pertama dalam jendela 90 hari sebelum puncak siklus di mana `LSWI + ε ≥ EVI`, dengan syarat EVI ≤ 0,35 dan LSWI > 0,05; ε ∈ {0; 0,05; 0,10} dan pembanding NDVI vs EVI dipilih/dilaporkan pada data latih (T3: bentuk persis belum dikonfirmasi dari teks primer). **Dilaporkan sebagai hipotesis, bukan sebagai fakta.**

### 4.2 Metode utama A (radar, dengan optik sebagai pelengkap)
1. Deret VH relatif gabungan orbit pada tiap unit; rolling-median 3 pengamatan; interpolasi linear ke grid 6 hari.
2. Minimum kandidat = puncak pada −VH dengan prominensi ≥ P dB dan jarak antar minimum ≥ 48 hari.
3. **T̂_tanam = tanggal minimum terpilih + δ**, dengan δ (hari) satu konstanta per strata, ditaksir **hanya pada data latih** sebagai median selisih (T_tanam lapangan − tanggal minimum) dan dibekukan sebelum data uji dibuka. Alasan: hubungan waktu antara minimum VH dan tanggal pindah tanam belum teruji di Subang (T5 hanya menyatakan minimum terjadi saat pengolahan tanah/penggenangan).
4. Pemilihan minimum bila ada beberapa kandidat: yang terdekat ke tanggal kalender strata dari B1 dan didahului fase bera/olah; aturan tepatnya ditulis dalam kode sebelum penguncian.
5. **Optik sebagai pelengkap:** bila ≥2 pengamatan SCL-bersih dalam ±12 hari dari T̂ dan B3 menyala, beri tanda mutu "terkonfirmasi optik"; **tanggal tidak diubah**. Optik tidak dipakai saat radar tidak ada pengamatan.

### 4.3 Parameter yang boleh dipilih hanya pada data latih (validasi silang blok spasial)
- P ∈ {2, 3, 4, 5} dB; kriteria pemilihan: MAE terkecil **dengan syarat** laju minimum palsu pada blok kontrol ≤ 15% (hutan, permukiman, air; blok baru dari WorldCover, bukan blok eksplorasi).
- Penghalus: rolling-median 3 (baku) vs Whittaker (λ ∈ {10, 100}) vs Savitzky-Golay; pilih satu.
- δ per strata (bagian 4.2).
- Tidak ada parameter lain yang boleh disetel pada data uji.

### 4.4 Usia dan fase
Usia dan fase dihitung dari T̂_tanam dengan jendela LAPAN (bagian 2). Pembaruan harian: usia(t) bertambah setiap hari; **T̂_tanam diperbarui hanya saat pengamatan baru mengubah minimum terpilih**. Setiap keluaran menyertakan "umur data" (selisih hari antara t dan pengamatan radar terakhir) dan tidak boleh disebut "real-time" tanpa angka itu.

### 4.5 Aturan "tidak dilaporkan" (dibekukan)
Unit dilaporkan "tidak dilaporkan" bila: (a) < 8 pengamatan radar valid dalam jendela [T−60, T+60]; (b) tidak ada minimum dengan prominensi ≥ P; (c) minimum jatuh di 12 hari pertama atau terakhir jendela (efek tepi); atau (d) piksel murni dalam petak < 3. Persentase "tidak dilaporkan" wajib dilaporkan dan **metrik dihitung pada semua petak uji (dengan penalti: tidak dilaporkan dihitung sebagai galat maksimum yang dilaporkan terpisah) serta pada subset yang dilaporkan**.

### 4.6 Metode A2: detektor kausal untuk "musim yang baru dimulai" (v0.2)
Metode A (4.2) hanya mengenali minimum sesudah VH naik lagi (jeda 2–4 minggu) sehingga tidak melihat musim yang baru digenangi. A2 tidak menunggu.
1. Unit: sel/petak dengan fraksi masker padi ≥90% (sel yang lebih campuran tidak dilaporkan; pada eksplorasi hanya 6–27% sel campuran berevent).
2. VH relatif per orbit (dB); median 3 pengamatan **terakhir** (kausal); **event** bila VH halus turun ≥ D dB dari maksimum VH halus dalam W=36 hari sebelumnya; event baru hanya bila VH halus telah naik ≥ R=3 dB dari minimum sejak event terakhir.
3. **T̂_olah = tanggal event.** T̂_tanam (A2) = T̂_olah + δ₂, δ₂ per strata ditaksir **hanya pada data latih** dari (T_tanam lapangan − T̂_olah); dibekukan sebelum data uji dibuka.
4. D dipilih pada data latih lapangan dari {3, 4, 5, 6} dB: D terkecil yang memenuhi (i) kontrol non-padi (blok baru, skala sel) ≤10% berevent per periode dan (ii) ≥80% event berada dalam ±21 hari dari `tgl_olah` lapangan. Nilai awal D=4 dB (amendemen pasca-hasil eksplorasi, lihat bagian 0).
5. "Tidak dilaporkan": <8 pengamatan valid dalam 120 hari terakhir, fraksi padi <90%, atau tidak ada event dalam periode.
6. Median normalisasi orbit harus **berjalan** (hanya data sampai hari t) pada operasi nyata dan pada uji.
7. Keluaran: tanggal event, hari sejak event, T̂_tanam, **umur data**, jumlah pengamatan; tanpa angka tunggal tanpa ketidakpastian.
Kriteria A2 (data uji terkunci): (a) MAE(T̂_olah vs `tgl_olah`) ≤ 12 hari; (b) presisi ≥ 80% dan recall ≥ 80% event dalam ±21 hari dari `tgl_olah`; (c) kriteria 6.1 pada T̂_tanam. Lulus (a)+(b) tetapi tidak (c) → rilis hanya sebagai "indikator penggenangan", tanpa angka usia.

### 4.7 Metode A3: analisis SEKUNDER untuk sel campuran (v0.3)
Tujuan: menguji apakah cakupan peta dapat diperluas ke sel yang kini disembunyikan (campuran), karena hanya 39% sel cropland yang tercakup A2. **A3 tidak memengaruhi keputusan G3 untuk A2** dan tidak boleh ditampilkan di peta publik sebelum lulus kriteria di bawah.
1. Strata A3: sel 200 m dengan **≥300 piksel padi SEA-Rice 10 m (≥75% sel)** yang tidak memenuhi syarat A2 (fraksi padi ≥90% dan permukiman/pohon ≤10%). Ambang 300 ditetapkan pasca-hasil eksplorasi satelit (bagian 0); ≈1.890 sel di inti Subang.
2. Deret VH sel = **rata-rata daya linear hanya piksel padi (SEA-Rice >0)** yang valid dalam sel (sel dianggap valid bila piksel valid ≥50% piksel padinya), lalu seluruh prosedur A2 (4.6) tanpa perubahan; D dan δ₂ dibekukan dari A2 (tidak disetel ulang untuk A3).
3. Unit evaluasi: **petak terpilih di dalam sel A3**; event sel dibandingkan dengan `tgl_olah` petak itu. Sel memuat beberapa petak dan sebagian piksel padi dapat berasal dari petak tetangga, sehingga galat A3 diharapkan ≥ galat A2; itu bagian dari yang diuji.
4. Sampel: strata tambahan **≥24 petak di ≥6 blok** dari `lapangan/kandidat_lokasi_a3.csv` (6 blok × 5 utama + 3 cadangan, seed 13, tanpa hasil detektor), **di luar** total A2. Dari itu ≥12 petak di ≥3 blok disisihkan sebagai uji sebelum kunjungan pertama. Di bawah **≥15 petak uji dan ≥4 blok uji**, hasil A3 berlabel **tidak konklusif**. (Angka usulan.)
5. Kriteria A3 (data uji A3 terkunci, dievaluasi sekali): (a) MAE(T̂_olah vs `tgl_olah`) ≤ 15 hari; (b) presisi ≥ 75% dan recall ≥ 75% event dalam ±21 hari; (c) pada `status_lokasi`, ≥85% petak A3 adalah sawah aktif/bera (bukan "bukan sawah"); (d) "tidak dilaporkan" ≤40% sel A3. Longgar sedikit dibanding A2 karena campuran; semua angka usulan.
6. Hasil: lulus semua → sel A3 boleh ditampilkan **dengan kelas dan label terpisah** ("campuran, kurang andal") setelah syarat tingkat 1 (7b) terpenuhi untuk A2; gagal sebagian atau tidak konklusif → A3 tetap tidak ditampilkan dan hasilnya tetap dilaporkan. Ambang 300 piksel tidak boleh diubah sesudah data uji A3 dilihat (kecuali sebagai versi baru berlabel eksploratori).

## 5. Pembagian data (dikunci sebelum modeling)
- Latih/validasi: ±60–70% petak; uji terkunci: ±30–40% petak per strata; **pemisahan berdasarkan blok spasial (desa atau kecamatan), bukan acak per petak**.
- **Satu musim penuh** disisihkan seluruhnya untuk uji lintas musim (tidak dipakai untuk δ atau P).
- Data uji hanya dievaluasi **sekali** per versi algoritma final. Hasil evaluasi uji tidak boleh dipakai untuk menyetel; bila dilihat lalu algoritma diubah, versi baru memerlukan data uji baru atau diberi label eksploratori.
- Ukuran minimum agar hasil dinyatakan konklusif: **≥ 40 petak uji dan ≥ 6 blok spasial berbeda** per keluaran; di bawah itu semua hasil diberi label **tidak konklusif** apa pun nilainya. (Angka ini usulan; bukan dari literatur.)
- Pembagian dibuat dengan seed tetap dan daftar petak uji disimpan sebagai berkas terpisah dengan hash sebelum modeling.
- **Rencana sampel (v0.2):** total ±100–120 petak di ≥14 blok ruang (±2 km); ≥6 blok (≥40 petak) disisihkan sebagai uji **sebelum kunjungan pertama**, dipilih acak dengan seed tercatat dari `lapangan/kandidat_lokasi.csv` dan daftar tambahan dengan aturan yang sama. Pemilihan petak tidak boleh memakai hasil detektor atau kelas peta. Musim latih: rendeng 2026/27; **musim uji lintas musim: gadu 2027** (blok uji baru); konfirmasi tambahan: rendeng 2027/28. Strata minimal: sistem air (teknis/lainnya) dan posisi saluran (hulu/tengah/hilir). **Strata A3 (v0.3):** tambahan ≥24 petak di ≥6 blok (`lapangan/kandidat_lokasi_a3.csv`), di luar total di atas; aturan pembagian, uji terkunci, dan label konklusif A3 ada di bagian 4.7 dan tidak memakai atau mengurangi petak A2.

## 6. Metrik dan kriteria lulus/gagal
Galat = estimasi − acuan lapangan (hari; positif = estimasi terlalu lambat). Selang kepercayaan 95% dengan bootstrap **per blok spasial** (≥1000 ulangan).

### 6.1 Tanggal tanam (kriteria utama G3)
| Hasil | Syarat |
|---|---|
| **LULUS** | MAE ≤ 12 hari **dan** MAE(A) < MAE(B1) dengan selang 95% selisih tidak mencakup 0 **dan** laju "tidak dilaporkan" ≤ 30% **dan** laju minimum palsu kontrol ≤ 15% |
| **BERSYARAT (indikatif)** | 12 < MAE ≤ 18 hari, atau LULUS pada subset yang dilaporkan tetapi tidak pada semua petak; dipublikasikan hanya dengan label "indikatif" |
| **GAGAL** | selain itu, termasuk MAE(A) tidak lebih baik daripada B1 |
Wajib dilaporkan: MAE, median galat absolut, RMSE, bias, persentase petak dengan |galat| ≤ 6, ≤ 12, ≤ 24 hari, per strata irigasi/zona/musim. Dasar 12 hari: setara satu siklus revisit satu satelit Sentinel-1; **bukan** hasil literatur (usulan).

### 6.2 Usia
Karena usia = t − T̂, galat usia = galat tanggal tanam pada hari uji; kriteria sama dengan 6.1. Tambahan: untuk petak dengan T_sebar tercatat, lapor juga usia HSS dan beda terhadap HST (T16).

### 6.3 Fase
OA, UA, PA per kelas dengan selang 95% (Wilson atau bootstrap blok). **Kappa tidak dilaporkan sebagai bukti akurasi** (T13). Penaksir berbasis proporsi luas dipakai bila desain sampel berstrata memungkinkan (T12).
- LULUS: OA ≥ 0,70 **dan** tidak ada kelas dengan UA atau PA < 0,50.
- BERSYARAT: OA 0,60–0,70, atau satu kelas UA/PA < 0,50.
- GAGAL: OA < 0,60 atau lebih dari satu kelas < 0,50.
Patokan literatur yang dibaca: LAPAN/Lombok 53–59% (T10), Thorp 2021 (tahap produksi, bukan usia) uji 75,9%, non-deep ≤ 63,3%; kelas dan sampel berbeda, jadi patokan hanya orientasi.

### 6.4 Lintas musim dan lintas wilayah
Metrik pada musim yang disisihkan: MAE tidak lebih dari pooled MAE + 5 hari, dan OA tidak turun > 10 poin dari rata-rata. Lintas strata: MAE per strata **dilaporkan**; strata dengan MAE > 1,5 × pooled ditandai sebagai "tidak berlaku".

### 6.5 Produktivitas (G5)
**Di luar dokumen ini.** Pra-registrasi terpisah wajib sebelum modeling hasil. Syarat minimal yang sudah disepakati sebagai prinsip: model dibandingkan dengan baseline rata-rata historis; RMSE model < RMSE baseline pada uji terkunci (blok dan tahun); tidak ada klaim per petak tanpa data ubinan terkoordinat (T11).

## 7. Analisis sensitivitas dan transparansi (wajib dilaporkan, bukan opsional)
P = 2/3/4/5 dB; penghalus; ε = 0/0,05/0,10 dan EVI vs NDVI pada B3; satu orbit vs gabungan; dengan dan tanpa kelas SCL 2 dan 7; masker LBS vs SEA-Rice vs WorldCover; efek penghapusan petak kecil (<0,3 ha); distribusi galat per bulan tanam (Des–Mar vs Apr–Okt, karena optik hampir nol Nov–Feb). Hasil yang buruk **tetap dilaporkan** di dokumen yang sama.

## 7b. Kriteria kelayakan publik (v0.2)
Kelayakan bertingkat. Setiap tingkat memerlukan **semua** syaratnya dan **label wajib** pada setiap tampilan.

| Tingkat | Syarat | Label wajib |
|---|---|---|
| **0. Internal (kondisi sekarang)** | tidak ada | "PROTOTIPE EKSPLORASI, BELUM TERVALIDASI"; tidak dipromosikan; tidak dipakai untuk keputusan |
| **1. Rilis terbatas** | (i) G3 LULUS atau BERSYARAT pada uji terkunci (6.1) dengan ≥40 petak uji dan ≥6 blok; (ii) akurasi masker (UA/PA dengan selang 95%) dilaporkan dari `status_lokasi`; (iii) selang ketidakpastian ditampilkan pada setiap sel/petak; (iv) umur data dan cakupan ditampilkan; (v) laporan galat publik di repositori | "EKSPERIMEN: galat rata-rata X hari (selang Y–Z), berlaku untuk musim dan blok yang diuji" |
| **2. Publik** | semua syarat tingkat 1, ditambah: (vi) uji lintas musim lulus (6.4) pada ≥2 musim berbeda; (vii) pipeline otomatis berjalan ≥8 minggu tanpa kegagalan tak tertangani, dengan versi dan catatan data hilang; (viii) lisensi dan ketentuan basemap/data ditinjau dan dipatuhi; (ix) lokasi petani tidak ditampilkan per petak tanpa izin (agregasi bila dipublikasikan); (x) tinjauan sejawat independen atas metode dan hasil; (xi) halaman penjelasan awam dan kanal pelaporan galat | "Perkiraan, bukan data resmi. Galat X hari. Diperbarui <tanggal>." |

Penarikan: bila pemantauan berkelanjutan (≥10 petak baru per musim) menunjukkan MAE melewati 18 hari, atau pipeline gagal >2 minggu, tampilan kembali ke tingkat 0/1 sampai diperbaiki. Hasil G3 yang GAGAL berarti **tidak ada rilis usia**; alternatif jujur: indikator "penanda penggenangan" saja (lihat 4.6) atau agregasi desa/kecamatan, masing-masing dengan pra-registrasi dan uji sendiri.
Status per syarat dipantau di `KESIAPAN_PUBLIK.md`.

## 8. Larangan
1. Mengubah ambang, parameter, atau kriteria setelah data uji dilihat tanpa mencatat amendemen.
2. Memilih subset petak setelah melihat galat.
3. Melaporkan hanya musim, strata, atau tanggal yang baik.
4. Memakai kappa sebagai bukti akurasi.
5. Memakai peta sementara (SEA-Rice, WorldCover, IO-LULC) sebagai kebenaran lapangan.
6. Memakai statistik BPS agregat sebagai kebenaran tanah (hanya uji kewajaran).
7. Menyebut "akurat" tanpa angka galat dan selang kepercayaan.
8. Menampilkan sel A3 (campuran) di peta publik, atau menyebut cakupan "seluruh sawah", sebelum lulus kriteria 4.7.

## 9. Batasan yang sudah diketahui
- Hubungan minimum VH dengan tanggal pindah tanam di Subang belum terbukti; δ menyerap bias rata-rata, tetapi variasi petak (varietas, tabela vs tapin, genangan lama) tidak terhapus.
- Satu tahun eksplorasi (2024); variasi antar tahun belum dilihat.
- Sentinel-1A berakhir 23 Jun 2026; Sentinel-1D aktif; ketersediaan dan frekuensi per orbit sesudah pergantian belum dihitung penuh; Sentinel-1C tidak tercatat di atas Subang.
- Petak <0,3 ha menghasilkan sedikit piksel murni; ukuran petak Subang belum dihitung.
- Jendela fase LAPAN dari lokasi lain; SCL belum divalidasi di sawah tergenang.

## 10. Log amendemen
| Versi | Tanggal | Perubahan | Alasan | Sebelum atau sesudah data uji dilihat |
|---|---|---|---|---|
| 0.1 | 2026-12-21 | Draf awal | — | Sebelum (belum ada data lapangan) |
| 0.2 | 2026-12-21 | (1) Metode A2 kausal (bagian 4.6), D=4 dB; (2) rencana sampel 100–120 petak, ≥14 blok, musim uji gadu 2027 (bagian 5); (3) kriteria kelayakan publik bertingkat (bagian 7b) | A metode lama tidak melihat musim yang baru dimulai; D=4 dipilih **sesudah melihat hasil eksplorasi** (kontrol skala sel + perbandingan dengan minimum retrospektif), bukan data lapangan; syarat publik ditetapkan sebelum ada data lapangan | Sebelum data lapangan; **sesudah** data eksplorasi satelit |
| 0.3 | 2026-12-21 | (1) Analisis sekunder A3 untuk sel campuran (bagian 4.7); (2) strata sampel A3 tambahan ≥24 petak/≥6 blok, daftar `kandidat_lokasi_a3.csv` (bagian 5); (3) larangan 8; (4) butir keterbukaan uji piksel padi (bagian 0) | Dashboard hanya mencakup 39% sel cropland; rata-rata piksel padi memperbaiki sel campuran tetapi kriteria terkunci K2/K4 gagal, jadi A3 diuji lapangan alih-alih dipakai; ambang ≥300 piksel dipilih **sesudah melihat hasil eksplorasi** | Sebelum data lapangan; **sesudah** data eksplorasi satelit; A2 tidak diubah |

## Penguncian (diisi pengguna sebelum data lapangan dibuka)
Langkah: (1) baca dan ubah draf sampai setuju; (2) hitung SHA-256 berkas ini; (3) simpan hash dan tanggal di tempat yang tidak bisa Anda ubah sepihak (mis. kirim ke surel Anda sendiri, deposit OSF/Zenodo sebagai pra-registrasi, atau **tag git yang di-push ke repositori publik, mis. `prareg-v0.3`**, yang stempel waktunya dicatat GitHub); (4) baru sesudah itu akses data lapangan.

| Item | Isi |
|---|---|
| Hash SHA-256 | (kosong) |
| Tanggal dan tempat penyimpanan | (kosong) |
| Pengunci | (kosong) |
