"""Buat XLSForm (ODK/KoboToolbox) dari lapangan/PROTOKOL_LAPANGAN.md. Keluaran: lapangan/form_petak_padi.xlsx
Jalankan dengan Python sistem yang memiliki openpyxl: py tools/buat_xlsform.py
"""
import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

OUT = os.path.join(os.path.dirname(__file__), "..", "lapangan", "form_petak_padi.xlsx")

SURVEY_HDR = ["type", "name", "label", "hint", "required", "relevant", "constraint", "constraint_message", "appearance", "calculation", "default"]


def r(type_, name="", label="", hint="", required="", relevant="", constraint="", cmsg="", appearance="", calc="", default=""):
    return [type_, name, label, hint, required, relevant, constraint, cmsg, appearance, calc, default]


AWAL = "${jenis_kunjungan}='awal' and ${persetujuan}='ya'"
PANTAU = "${jenis_kunjungan}='pantau' and ${persetujuan}='ya'"
PANEN = "${jenis_kunjungan}='panen' and ${persetujuan}='ya'"
LAHAN_OK = "${jenis_kunjungan}='awal' and ${persetujuan}='ya' and (${status_lokasi}='sawah_aktif' or ${status_lokasi}='sawah_bera')"

survey = [
    r("start", "start"), r("end", "end"), r("today", "today"),
    # --- identitas ---
    r("begin_group", "g_identitas", "Identitas kunjungan"),
    r("select_one persetujuan", "persetujuan", "Petani sudah menyetujui pencatatan (lisan atau tertulis) setelah dijelaskan tujuannya?",
      "Jika tidak, berhenti di sini. Jangan mencatat nama atau kontak petani di formulir ini.", "yes"),
    r("note", "n_stop", "Persetujuan tidak ada: jangan lanjutkan dan jangan simpan data petak ini.", relevant="${persetujuan}='tidak'"),
    r("text", "kode_pencacah", "Kode pencacah (inisial 2-3 huruf)", "", "yes", "${persetujuan}='ya'", "regex(., '^[A-Za-z]{2,3}$')", "Gunakan 2 atau 3 huruf."),
    r("select_one jenis", "jenis_kunjungan", "Jenis kunjungan", "Awal = pertama kali petak dicatat; pantau = tiap 12-14 hari; panen = saat atau sesudah panen.", "yes", "${persetujuan}='ya'"),
    r("date", "tanggal_kunjungan", "Tanggal kunjungan", "", "yes", "${persetujuan}='ya'", ". <= today()", "Tidak boleh tanggal masa depan.", default="today()"),
    r("text", "id_petak", "ID petak (tetap, sama di semua kunjungan)", "Format P001, P002, ... Tulis persis sama pada kunjungan berikutnya.", "yes", "${persetujuan}='ya'", "regex(., '^P[0-9]{3}$')", "Gunakan format P dan tiga angka, mis. P007."),
    r("text", "id_sel", "ID sel dari daftar kandidat (kolom id_sel)", "Kosongkan bila petak dipilih di luar daftar.", "", AWAL),
    r("text", "kode_petani", "Kode petani (bukan nama)", "Kode dari buku kontak terpisah milik Anda. Nama dan nomor telepon tidak boleh diisi di sini.", "", "${persetujuan}='ya'"),
    r("end_group"),
    # --- awal musim ---
    r("begin_group", "g_awal", "Kunjungan awal", relevant=AWAL),
    r("select_one status", "status_lokasi", "Kondisi lokasi pada saat kunjungan", "Dipakai untuk menguji peta sawah. Jawab apa adanya, termasuk jika di titik itu bukan sawah.", "yes"),
    r("note", "n_stop2", "Lokasi bukan sawah atau tidak dapat diakses: ambil foto dan titik GPS, lalu selesai.", relevant="${status_lokasi}='bukan_sawah' or ${status_lokasi}='tidak_dapat_diakses'"),
    r("geopoint", "titik_gps", "Titik GPS di pinggir atau tengah petak", "Tunggu akurasi lebih kecil dari 10 m.", "yes"),
    r("text", "kecamatan", "Kecamatan", "", "", "${status_lokasi}!='tidak_dapat_diakses'"),
    r("text", "desa", "Desa", "", "", "${status_lokasi}!='tidak_dapat_diakses'"),
    r("image", "foto_lokasi", "Foto lokasi (lebar, menunjukkan kondisi petak)", "", "yes", appearance="new"),
    r("begin_group", "g_petak", "Data petak", relevant=LAHAN_OK),
    r("geoshape", "poligon", "Poligon petak (jejak GPS tepi petak)", "Berjalan mengelilingi petak atau gambar di peta. Wajib; titik tunggal tidak cukup untuk piksel 10 m.", "yes"),
    r("calculate", "luas_m2", calc="round(area(${poligon}), 0)"),
    r("note", "n_luas", "Perkiraan luas: ${luas_m2} m2 (ODK Collect/KoBo Collect saja; kosong di formulir web)."),
    r("select_one sistem_air", "sistem_air", "Sistem pengairan", "", "yes"),
    r("select_one zona", "zona_saluran", "Posisi di saluran irigasi", "Hulu, tengah, atau hilir saluran tersier.", "yes"),
    r("select_one musim", "musim", "Musim tanam", "Rendeng = musim hujan; gadu = musim kemarau.", "yes"),
    r("integer", "tahun_musim", "Tahun musim (tahun mulai tanam)", "", "yes", constraint=". >= 2024 and . <= 2030", cmsg="Tahun tidak masuk akal.", default="2026"),
    r("select_one kondisi", "kondisi_lahan", "Kondisi lahan saat kunjungan awal", "", "yes"),
    r("end_group"),
    r("begin_group", "g_tanggal", "Tanggal penting (catat dua tanggal terpisah)", relevant=LAHAN_OK),
    r("select_one sumber_tgl", "sumber_tanggal", "Dari mana tanggal-tanggal ini diperoleh?", "", "yes"),
    r("select_one akurasi", "akurasi_tanggal", "Seberapa yakin tanggalnya?", "Dipakai untuk menimbang data nanti. Jujur lebih berguna daripada tampak pasti.", "yes"),
    r("date", "tgl_olah", "Tanggal mulai olah tanah atau penggenangan pertama", "Penting: inilah peristiwa yang paling mungkin ditangkap radar. Bukan tanggal tanam.", "", constraint=". <= today()", cmsg="Tidak boleh masa depan."),
    r("date", "tgl_sebar", "Tanggal sebar benih di semai (HSS dihitung dari sini)", "Kosongkan hanya bila benar-benar tidak diketahui.", "", constraint=". <= today()", cmsg="Tidak boleh masa depan."),
    r("select_one metode", "metode", "Metode tanam", "Tapin = pindah tanam dari semai; tabela = tanam benih langsung.", "yes"),
    r("date", "tgl_tanam", "Tanggal tanam pindah (HST dihitung dari sini)", "Hanya untuk tapin. Untuk tabela, isi tanggal tebar benih di lahan pada kolom tgl_sebar.", "", "${metode}='tapin'",
      "(. <= today()) and (${tgl_sebar}='' or . >= ${tgl_sebar})", "Tanggal tanam harus sesudah tanggal sebar dan tidak di masa depan."),
    r("calculate", "umur_bibit_hari", calc="if(${metode}='tapin' and ${tgl_tanam}!='' and ${tgl_sebar}!='', int(${tgl_tanam} - ${tgl_sebar}), '')"),
    r("note", "n_umur", "Umur bibit saat pindah tanam: ${umur_bibit_hari} hari (biasanya 15-25).", relevant="${umur_bibit_hari}!=''"),
    r("text", "varietas", "Varietas", "Mis. Ciherang, Inpari 32, atau tulis nama yang disebut petani.", ""),
    r("end_group"),
    r("end_group"),
    # --- pantau ---
    r("begin_group", "g_pantau", "Pemantauan (tiap 12-14 hari)", relevant=PANTAU),
    r("select_one fase", "fase", "Fase tanaman saat ini", "", "yes"),
    r("integer", "tinggi_tanaman_cm", "Tinggi tanaman (cm)", "Dari permukaan tanah ke ujung daun tertinggi. Kosongkan bila belum ada tanaman.", "", constraint=". >= 0 and . <= 200", cmsg="Di luar rentang wajar."),
    r("decimal", "tinggi_air_cm", "Tinggi genangan air (cm)", "0 jika tidak tergenang; kosong bila tidak diukur.", "", constraint=". >= 0 and . <= 60", cmsg="Di luar rentang wajar."),
    r("date", "tgl_olah_pantau", "Jika petak baru diolah/digenangi sejak kunjungan lalu: tanggalnya", "", "", constraint=". <= today()", cmsg="Tidak boleh masa depan."),
    r("image", "foto_pantau", "Foto petak", "", "", appearance="new"),
    r("end_group"),
    # --- panen ---
    r("begin_group", "g_panen", "Panen dan hasil", relevant=PANEN),
    r("date", "tgl_panen", "Tanggal panen", "", "yes", constraint=". <= today()", cmsg="Tidak boleh masa depan."),
    r("select_one metode_panen", "metode_panen", "Metode panen", "", "yes"),
    r("decimal", "luas_ubin_m2", "Luas ubinan (m2)", "Praktik BPS: 2,5 x 2,5 m = 6,25 m2.", "", constraint=". > 0 and . <= 100", cmsg="Luas ubinan tidak masuk akal.", default="6.25"),
    r("decimal", "hasil_ubinan_kg", "Berat hasil ubinan (kg)", "Tulis jenisnya pada catatan (GKP atau GKG).", "", constraint=". >= 0 and . <= 20", cmsg="Berat ubinan tidak masuk akal."),
    r("select_one jenis_gabah", "jenis_gabah", "Jenis gabah yang ditimbang", "", "", "${hasil_ubinan_kg}!=''"),
    r("decimal", "kadar_air_persen", "Kadar air (%)", "Dari moisture meter bila ada.", "", constraint=". >= 5 and . <= 40", cmsg="Di luar rentang wajar."),
    r("calculate", "hasil_t_ha", calc="if(${luas_ubin_m2}>0 and ${hasil_ubinan_kg}!='', round(${hasil_ubinan_kg} div ${luas_ubin_m2} * 10, 2), '')"),
    r("note", "n_hasil", "Perkiraan hasil: ${hasil_t_ha} ton/ha (sesuai jenis gabah yang ditimbang).", relevant="${hasil_t_ha}!=''"),
    r("image", "foto_panen", "Foto panen atau ubinan", "", "", appearance="new"),
    r("end_group"),
    # --- gangguan dan catatan ---
    r("begin_group", "g_gangguan", "Gangguan dan catatan", relevant="${persetujuan}='ya' and ${status_lokasi}!='bukan_sawah' and ${status_lokasi}!='tidak_dapat_diakses'"),
    r("select_multiple gangguan", "gangguan", "Gangguan yang terlihat atau diceritakan petani", "", ""),
    r("text", "catatan", "Catatan lain", "Mis. petak diganti karena tidak dapat diakses, jarak ke titik kandidat, dll.", "", appearance="multiline"),
    r("end_group"),
]

# kolom parameters: batasi ukuran foto agar ringan di ponsel dan kuota
SURVEY_HDR.append("parameters")
for row in survey:
    row.append("max-pixels=1024" if row[0] == "image" else "")

CHOICES_HDR = ["list_name", "name", "label"]
choices = []
def lst(name, items):
    for k, v in items: choices.append([name, k, v])
lst("persetujuan", [("ya", "Ya"), ("tidak", "Tidak")])
lst("jenis", [("awal", "Awal (petak baru)"), ("pantau", "Pemantauan"), ("panen", "Panen")])
lst("status", [("sawah_aktif", "Sawah, ada tanaman padi atau sedang digarap"), ("sawah_bera", "Sawah, bera atau belum digarap"), ("bukan_sawah", "Bukan sawah (permukiman, kebun, tambak, dll.)"), ("tidak_dapat_diakses", "Tidak dapat diakses")])
lst("sistem_air", [("irigasi_teknis", "Irigasi teknis"), ("setengah_teknis", "Irigasi setengah teknis"), ("tadah_hujan", "Tadah hujan"), ("lainnya", "Lainnya (pompa, sungai, dll.)")])
lst("zona", [("hulu", "Hulu saluran"), ("tengah", "Tengah saluran"), ("hilir", "Hilir saluran"), ("tidak_tahu", "Tidak tahu")])
lst("musim", [("rendeng", "Rendeng (musim hujan)"), ("gadu1", "Gadu 1"), ("gadu2", "Gadu 2")])
lst("kondisi", [("bera_kering", "Bera, kering"), ("jerami", "Bekas panen, jerami"), ("olah_tanah", "Sedang diolah"), ("tergenang", "Tergenang, belum tanam"), ("semai", "Sudah ada tanaman padi muda"), ("tanaman", "Tanaman padi tumbuh")])
lst("sumber_tgl", [("catatan", "Catatan tertulis petani"), ("ingatan", "Ingatan petani"), ("observasi", "Saya melihat langsung")])
lst("akurasi", [("pasti", "Pasti (tanggal tepat)"), ("kira3", "Perkiraan, selisih paling banyak 3 hari"), ("kira7", "Perkiraan, selisih paling banyak 7 hari"), ("tebak", "Tebakan kasar")])
lst("metode", [("tapin", "Tapin (pindah tanam)"), ("tabela", "Tabela (tanam benih langsung)")])
lst("fase", [("air_olah", "Air/olah tanah (belum tanam)"), ("anakan", "Anakan"), ("bunting", "Bunting (primordia)"), ("berbunga", "Berbunga"), ("pengisian", "Pengisian bulir"), ("masak", "Masak"), ("panen", "Panen"), ("bera", "Bera")])
lst("metode_panen", [("combine", "Mesin combine"), ("sabit", "Sabit manual"), ("lainnya", "Lainnya")])
lst("jenis_gabah", [("gkp", "Gabah kering panen (GKP)"), ("gkg", "Gabah kering giling (GKG)")])
lst("gangguan", [("banjir", "Banjir"), ("kekeringan", "Kekeringan"), ("hama", "Hama (wereng, penggerek, tikus, dll.)"), ("penyakit", "Penyakit"), ("rebah", "Tanaman rebah"), ("gagal_tanam", "Gagal tanam atau replanting"), ("lainnya", "Lainnya")])

settings_hdr = ["form_title", "form_id", "version", "default_language", "style"]
settings = [["Petak padi Subang (validasi satelit)", "petak_padi_subang", "2026122101", "Indonesia", "pages"]]

wb = Workbook()
for name, hdr, rows in (("survey", SURVEY_HDR, survey), ("choices", CHOICES_HDR, choices), ("settings", settings_hdr, settings)):
    ws = wb.create_sheet(name) if name != "survey" else wb.active
    ws.title = name
    ws.append(hdr)
    for c in ws[1]:
        c.font = Font(bold=True); c.fill = PatternFill("solid", fgColor="DDDDDD")
    for row in rows:
        ws.append(row)
    for i, col in enumerate(hdr, start=1):
        w = max(len(str(col)), *(len(str(rw[i - 1])) for rw in rows)) if rows else 12
        ws.column_dimensions[get_column_letter(i)].width = min(w + 2, 60)
    ws.freeze_panes = "A2"
os.makedirs(os.path.dirname(OUT), exist_ok=True)
wb.save(OUT)
print("tersimpan:", os.path.abspath(OUT), "| baris survey:", len(survey), "| pilihan:", len(choices))
