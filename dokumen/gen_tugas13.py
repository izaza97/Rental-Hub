#!/usr/bin/env python3
"""Generate [Tugas 13] Manajemen Proyek Perangkat Lunak.pdf — Backlog s/d Retrospective."""

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle,
)

OUTPUT = "/home/user/Rental-Hub/dokumen/[Tugas 13] Manajemen Proyek Perangkat Lunak.pdf"

MEMBERS = [
    "Muhammad Abdur Rozak Hutagalung (202343501530)",
    "Muhammad I'zaz Zauhair Suyono (202343501531)",
    "Dimas Prasetyo (202343501576)",
]

ss = getSampleStyleSheet()
TITLE = ParagraphStyle(
    "TitleC", parent=ss["Title"], fontName="Helvetica-Bold",
    fontSize=13, leading=16, alignment=TA_CENTER, spaceAfter=2,
)
SUBTITLE = ParagraphStyle(
    "SubC", parent=ss["Normal"], fontName="Helvetica",
    fontSize=11, leading=14, alignment=TA_CENTER, spaceAfter=6,
)
MEMBER = ParagraphStyle(
    "Mem", parent=ss["Normal"], fontName="Helvetica",
    fontSize=9.5, leading=13, alignment=TA_LEFT, leftIndent=8,
)
H2 = ParagraphStyle(
    "H2C", parent=ss["Heading2"], fontName="Helvetica-Bold",
    fontSize=11.5, leading=14, spaceBefore=12, spaceAfter=6,
    textColor=colors.HexColor("#0f172a"),
)
H3 = ParagraphStyle(
    "H3C", parent=ss["Heading3"], fontName="Helvetica-Bold",
    fontSize=10, leading=13, spaceBefore=8, spaceAfter=3,
    textColor=colors.HexColor("#1d4ed8"),
)
GOAL = ParagraphStyle(
    "Goal", parent=ss["Normal"], fontName="Helvetica",
    fontSize=8.5, leading=11, leftIndent=4, spaceAfter=2,
)
TH = ParagraphStyle(
    "TH", parent=ss["Normal"], fontName="Helvetica-Bold",
    fontSize=8, leading=10, alignment=TA_CENTER, textColor=colors.white,
)
TD = ParagraphStyle(
    "TD", parent=ss["Normal"], fontName="Helvetica",
    fontSize=7.5, leading=9.5, alignment=TA_LEFT,
)
TD_C = ParagraphStyle("TDC", parent=TD, alignment=TA_CENTER)
NOTE = ParagraphStyle(
    "Note", parent=ss["Normal"], fontName="Helvetica",
    fontSize=8.5, leading=11, textColor=colors.HexColor("#334155"),
    spaceBefore=4, spaceAfter=8,
)

HEADER_BG = colors.HexColor("#1d4ed8")
ALT_BG = colors.HexColor("#eff6ff")
GRID = colors.HexColor("#94a3b8")


def P(text, style=TD):
    return Paragraph(str(text).replace("\n", "<br/>"), style)


def make_table(header, rows, col_widths):
    data = [[P(h, TH) for h in header]]
    for r in rows:
        data.append([c if isinstance(c, Paragraph) else P(c) for c in r])
    t = Table(data, colWidths=col_widths, repeatRows=1)
    cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), HEADER_BG),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.5, GRID),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    for i in range(1, len(data)):
        if i % 2 == 0:
            cmds.append(("BACKGROUND", (0, i), (-1, i), ALT_BG))
    t.setStyle(TableStyle(cmds))
    return t


def build():
    doc = SimpleDocTemplate(
        OUTPUT, pagesize=A4,
        leftMargin=13 * mm, rightMargin=13 * mm,
        topMargin=14 * mm, bottomMargin=14 * mm,
        title="Tugas 13 — Manajemen Proyek Perangkat Lunak",
        author="Kelompok 12 UNINDRA",
    )
    story = []

    story.append(Paragraph("MANAJEMEN PROYEK PERANGKAT LUNAK", TITLE))
    story.append(Paragraph(
        "Simulasi Backlog → Sprint Planning → Daily Scrum → Review → Retrospective — "
        "PS Rental Hub (Kelompok 12)", SUBTITLE,
    ))
    for m in MEMBERS:
        story.append(Paragraph(f"• {m}", MEMBER))
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        "Proyek: Sistem Informasi Pengelolaan Rental PlayStation (client + admin + Supabase). "
        "Metode: Scrum, 5 sprint × 1 minggu (1 semester padat). "
        "Deployment: ps-rental-client.vercel.app &amp; ps-rental-admin.vercel.app.",
        NOTE,
    ))

    # ================= PRODUCT BACKLOG =================
    story.append(Paragraph("PRODUCT BACKLOG", H2))
    pb = [
        ["PB-01",
         "Sebagai pengunjung, saya ingin melihat beranda dengan hero live ketersediaan, kartu paket, dan preview denah bilik agar tahu kondisi rental.",
         "FR-1 s.d. 3 / UC-01", "5", "S1"],
        ["PB-02",
         "Sebagai calon pelanggan, saya ingin membuka halaman booking dengan floor plan, filter tipe ruang, dan tarif per jam yang transparan.",
         "FR-4 s.d. 6 / UC-02", "8", "S1"],
        ["PB-03",
         "Sebagai tim, kami ingin skema database Supabase (users, units, customers, transactions, stock, promos, game_requests, activity_logs) + seed.",
         "SRS 4.1–4.7", "8", "S1"],
        ["PB-04",
         "Sebagai admin, saya ingin login aman (bcrypt + token) dengan 4 role RBAC Super Admin/Manajer/Operator/Pemilik.",
         "NFR-06, 07 / UC-01", "8", "S1"],
        ["PB-05",
         "Sebagai pelanggan, saya ingin mengisi form booking (unit, durasi, promo, add-on, QRIS/cash) dan menerima nota invoice TRX-xxxxxx.",
         "FR-14 s.d. 17 / UC-02", "8", "S2"],
        ["PB-06",
         "Sebagai pelanggan, saya ingin menyewa konsol bawa pulang (Home Rental) dengan data NIK, alamat, dan durasi hari.",
         "FR-18 / UC-03", "5", "S2"],
        ["PB-07",
         "Sebagai pelanggan, saya ingin mencari status transaksi/nota lewat HP atau kode invoice beserta opsi cetak.",
         "FR-19, 20 / UC-04", "5", "S2"],
        ["PB-08",
         "Sebagai pelanggan, saya ingin mengirim request instalasi game (judul, platform, unit) yang terlihat di panel admin.",
         "FR-11 / UC-05", "3", "S2"],
        ["PB-09",
         "Sebagai operator POS, saya ingin membuat transaksi walk-in (pilih pelanggan/unit, durasi, add-on, promo, hitung denda telat) dan mencetak nota.",
         "FR-14 s.d. 17 / UC-06", "8", "S3"],
        ["PB-10",
         "Sebagai Manajer, saya ingin mengelola CRUD unit PlayStation (kode, tipe, ruang, tarif, status) dengan pencarian &amp; filter.",
         "FR-7 s.d. 10 / UC-07", "8", "S3"],
        ["PB-11",
         "Sebagai Super Admin, saya ingin mengelola pelanggan (CRUD, poin member tier Bronze–Platinum).",
         "FR-11 s.d. 13 / UC-08", "5", "S3"],
        ["PB-12",
         "Sebagai tim, kami ingin modul Extras: stok snack/aksesori, katalog game, dan promo diskon.",
         "FR-12, 13 / UC-09", "5", "S3"],
        ["PB-13",
         "Sebagai pemilik, saya ingin dashboard operasional (pendapatan hari/bulan, breakdown status unit, sesi berjalan) read-only.",
         "FR-2 / UC-10", "5", "S4"],
        ["PB-14",
         "Sebagai Manajer, saya ingin riwayat transaksi dengan filter tanggal/pelanggan/status, aksi selesai/sewa, dan halaman invoice cetak.",
         "FR-15, 16 / UC-11", "8", "S4"],
        ["PB-15",
         "Sebagai Super Admin, saya ingin manajemen user (tambah, nonaktif, reset role) + audit trail seluruh aktivitas login &amp; mutasi data.",
         "NFR-06, 07, 08 / UC-12", "8", "S4"],
        ["PB-16",
         "Sebagai tim, kami ingin landing lengkap (paket, promo, member, home rental) + katalog game dengan filter platform.",
         "FR-3, 5 / UC-13", "5", "S4"],
        ["PB-17",
         "Sebagai tim, kami ingin hardening: parameterized query, cookie httpOnly/secure, header keamanan, dan proteksi route admin.",
         "NFR-04, 05 / UC-14", "5", "S5"],
        ["PB-18",
         "Sebagai tim QA, kami ingin pengujian blackbox ≥3 fitur (Tugas 12), perbaikan bug, dokumentasi SRS &amp; deploy Vercel.",
         "Seluruh FR / UC-15", "8", "S5"],
    ]
    story.append(make_table(
        ["ID", "User Story", "REQ / UC", "SP", "Sprint"],
        pb,
        [14 * mm, 92 * mm, 36 * mm, 12 * mm, 14 * mm],
    ))

    # ================= SPRINT PLANNING =================
    story.append(Paragraph("SPRINT PLANNING DAN SPRINT BACKLOG", H2))

    sprints = [
        {
            "name": "Sprint 1",
            "goal": "Fondasi sistem terbentuk: database Supabase, beranda, floor plan booking, dan login admin RBAC berjalan di Vercel.",
            "cap": "26 SP (target 2 minggu dipadatkan jadi 1 minggu — kapasitas disesuaikan)",
            "rows": [
                ["PB-03", "Setup Supabase PostgreSQL, jalankan migration 0001_init.sql, seed unit/promo/user, koneksi pg di client &amp; admin", "Dimas", "8", "Selesai"],
                ["PB-01", "Landing page hero live ketersediaan + preview denah + kartu paket (API /api/catalog)", "Izaz", "6", "Selesai"],
                ["PB-02", "Halaman /booking: floor plan interaktif, filter ruang, kalkulasi tarif per jam", "Rozak", "8", "Selesai"],
                ["PB-04", "Login admin: bcrypt, HMAC token, cookie httpOnly, RBAC 4 role, route guard", "Izaz, Dimas", "8", "Selesai"],
            ],
        },
        {
            "name": "Sprint 2",
            "goal": "Pelanggan dapat booking online, sewa bawa pulang, cek status/nota, dan request instalasi game.",
            "cap": "29 SP",
            "rows": [
                ["PB-05", "API POST /api/booking: validasi unit &amp; stok, transaksi atomik (pelanggan+trx+addon+poin), nota TRX-xxxxxx", "Rozak", "10", "Selesai"],
                ["PB-06", "Halaman /home-rental: form NIK+alamat, durasi hari, invoice HOME-xxxxxx", "Dimas", "6", "Selesai"],
                ["PB-07", "Halaman /status: cari HP/invoice, 5 trx terbaru default, cetak nota", "Izaz", "6", "Selesai"],
                ["PB-08", "Katalog game + form request instalasi → tabel game_requests &amp; audit log", "Dimas", "4", "Selesai"],
                ["PB-05b", "Integrasi promo diskon + add-on cart pada booking client", "Rozak", "3", "Selesai"],
            ],
        },
        {
            "name": "Sprint 3",
            "goal": "Back-office operasional: POS kasir, manajemen unit, pelanggan, dan extras siap dipakai harian.",
            "cap": "26 SP",
            "rows": [
                ["PB-09", "POS Admin: pilih pelanggan/walk-in, unit, waktu, add-on, promo, hitung denda telat, cetak nota", "Rozak", "10", "Selesai"],
                ["PB-10", "CRUD /units + filter status/ps_type + pencarian kode", "Izaz", "8", "Selesai"],
                ["PB-11", "CRUD /customers + poin member tier", "Dimas", "5", "Selesai"],
                ["PB-12", "Halaman /extras: stok snack, katalog game, promo", "Izaz, Dimas", "5", "Selesai"],
            ],
        },
        {
            "name": "Sprint 4",
            "goal": "Dashboard monitoring, riwayat transaksi, manajemen user + audit trail, dan konten landing lengkap.",
            "cap": "29 SP",
            "rows": [
                ["PB-13", "Dashboard: kartu pendapatan, breakdown status unit, grafik harian, refresh", "Dimas", "6", "Selesai"],
                ["PB-14", "History trx: filter tanggal/pelanggan/status, aksi selesai/sewa, halaman invoice/[id]", "Rozak", "8", "Selesai"],
                ["PB-15", "Users CRUD + toggle status + audit trail /logs dengan pencarian", "Izaz", "8", "Selesai"],
                ["PB-16", "Landing paket/promo/member/home-rental + katalog game filter platform", "Rozak, Dimas", "7", "Selesai"],
            ],
        },
        {
            "name": "Sprint 5",
            "goal": "Hardening keamanan, pengujian blackbox (Tugas 12), perbaikan bug, dan rilis produksi Vercel.",
            "cap": "21 SP",
            "rows": [
                ["PB-17", "Parameterized query semua API, cookie secure di HTTPS, proteksi /api/* tanpa token", "Dimas", "6", "Selesai"],
                ["PB-17b", "Uji RBAC lintas role + audit login gagal/nonaktif", "Izaz", "4", "Selesai"],
                ["PB-18", "Blackbox test case ≥3 fitur (Login, Booking, Status), laporan Pass/Fail, dokumentasi SRS &amp; deployment", "Semua", "8", "Selesai"],
                ["—", "Deploy 2 project Vercel + wiring Supabase + checklist pasca-deploy (DEPLOYMENT-VERCEL.md)", "Rozak", "3", "Selesai"],
            ],
        },
    ]

    for s in sprints:
        story.append(Paragraph(s["name"], H3))
        story.append(Paragraph(f"<b>Sprint Goal:</b> {s['goal']}", GOAL))
        story.append(Paragraph(f"<b>Kapasitas/target:</b> {s['cap']}", GOAL))
        story.append(make_table(
            ["PBI", "Task", "Penanggung jawab", "Estimasi (jam)", "Status akhir"],
            s["rows"],
            [14 * mm, 88 * mm, 28 * mm, 22 * mm, 26 * mm],
        ))

    # ================= DAILY SCRUM =================
    story.append(Paragraph("DAILY SCRUM (15 menit, stand-up)", H2))
    daily = [
        ["Senin, 24 Nov", "Dimas", "Analisis SRS &amp; skema tabel lama", "Migration Supabase 0001_init.sql + seed", "Format connection string Supabase pooler belum final"],
        ["Senin, 24 Nov", "Izaz", "Wireframe beranda", "Hero + preview denah dari /api/catalog", "Tidak ada"],
        ["Senin, 24 Nov", "Rozak", "Riset floor plan UI", "Grid bilik &amp; filter tipe ruang", "Sinkron status unit real-time belum ada"],
        ["Selasa, 25 Nov", "Dimas", "Seed 12 unit + 4 user demo", "Koneksi pg client &amp; admin", "SSL Supabase butuh rejectUnauthorized:false"],
        ["Selasa, 25 Nov", "Izaz", "Halaman beranda selesai", "Login page + API bcrypt + cookie", "Belum ada AUTH_SECRET di env Vercel"],
        ["Selasa, 25 Nov", "Rozak", "Booking page state unit", "Kalkulasi tarif + validasi wajib unit", "Belum ada API POST booking"],
        ["Rabu, 26 Nov", "Rozak", "API POST /api/booking atomik", "Transaksi DB + invoice TRX + poin", "Race condition unit Disewa perlu lock/status check"],
        ["Rabu, 26 Nov", "Izaz", "Route guard dashboard", "Halaman /status search + print", "URL ?q= belum terhubung otomatis"],
        ["Rabu, 26 Nov", "Dimas", "Home rental form NIK", "Request game + audit log", "Belum ada tampilan menunggu di admin"],
        ["Kamis, 27 Nov", "Rozak", "POS multi-step form", "Denda telat + cetak nota", "Waktu server vs lokal berbeda timezone"],
        ["Kamis, 27 Nov", "Izaz", "CRUD units + filter", "CRUD customers + poin", "Belum ada validasi kode unit unik di UI"],
        ["Kamis, 27 Nov", "Dimas", "Extras stok/promo", "Dashboard kartu pendapatan", "Agregat hari vs bulan perlu dicek ulang"],
        ["Jumat, 28 Nov", "Semua", "Review lintas role", "Perbaikan bug + audit trail /logs", "Pemilik masih bisa membuka menu tersembunyi"],
        ["Senin, 1 Des", "Semua", "Hardening keamanan query", "Blackbox test case 16 skenario", "Butuh staging data untuk kasus promo"],
        ["Selasa, 2 Des", "Semua", "Eksekusi blackbox Tugas 12", "Fix bug minor + deploy final Vercel", "Menunggu konfirmasi domain live"],
    ]
    story.append(make_table(
        ["Tanggal", "Anggota", "Kemarin", "Hari ini", "Hambatan"],
        daily,
        [22 * mm, 18 * mm, 46 * mm, 46 * mm, 46 * mm],
    ))

    # ================= SPRINT REVIEW =================
    story.append(Paragraph("SPRINT REVIEW", H2))
    review = [
        ["Sprint 1",
         "Database Supabase + seed, beranda live ketersediaan, floor plan /booking, login admin 4 role",
         "Beranda sudah informatif; login RBAC wajib diuji lintas role sebelum POS dibuka",
         "Login PB-04 diterima; lanjut booking client di S2"],
        ["Sprint 2",
         "Booking client (promo + add-on + nota TRX), Home Rental (HOME-), status/nota + cetak, request game",
         "Alur booking mulus; poin member otomatis bagus; minta filter status di riwayat admin",
         "Ditambahkan task kecil: integrasi promo di booking; PB-09 POS masuk S3"],
        ["Sprint 3",
         "POS kasir + denda telat, CRUD unit, pelanggan + poin, extras (stok/game/promo)",
         "POS sudah layak harian; kode unit unik perlu pesan error yang lebih jelas",
         "Perbaikan pesan error duplikasi kode unit dibawa ke S4"],
        ["Sprint 4",
         "Dashboard monitoring, history + invoice cetak, users + audit trail, landing &amp; katalog game lengkap",
         "Dashboard read-only untuk Pemilik sudah benar; audit trail lengkap siap rilis",
         "Hardening keamanan &amp; pengujian digabung di S5"],
        ["Sprint 5",
         "Hardening query/cookie, blackbox 16 TC Pass, dokumentasi, deploy Vercel client+admin",
         "Lulus pengujian blackbox Login/Booking/Status; siap demo ke dosen",
         "Rilis produksi; backlog tindak lanjut: notifikasi WA &amp; laporan Excel"],
    ]
    story.append(make_table(
        ["Sprint", "Increment yang didemokan", "Masukan Product Owner", "Keputusan backlog"],
        review,
        [16 * mm, 62 * mm, 55 * mm, 45 * mm],
    ))

    # ================= RETROSPECTIVE =================
    story.append(Paragraph("SPRINT RETROSPECTIVE", H2))
    story.append(Paragraph("Retrospective per Sprint", H3))
    retro = [
        ["S1",
         "Database + seed terpusat; login dan floor plan selesai di awal sehingga sprint lanjutan stabil",
         "Estimasi setup Supabase meleset ~2 jam karena urutan SSL/pooler",
         "Buat checklist env (DATABASE_URL, AUTH_SECRET) sebagai template"],
        ["S2",
         "Transaksi booking atomik membuat bug stok ganda tidak terjadi",
         "Timezone waktu server vs browser di POS &amp; booking belum konsisten",
         "Standarisasi waktu lokal (WIB) di form dan API"],
        ["S3",
         "POS + CRUD cepat dipakai karena pola halaman seragam",
         "Validasi duplikasi kode unit baru ketahuan saat testing manual",
         "Tambah test case unik constraint di blackbox S5"],
        ["S4",
         "Audit trail menangkap login gagal/nonaktif sesuai NFR-08",
         "Menu RBAC masih bisa diakses langsung via URL sebelum guard tuntas",
         "Guard route di layout admin per role, bukan per halaman"],
        ["S5",
         "Blackbox 16 TC Pass; 2 app Vercel live dan saling terhubung DB",
         "Dokumentasi SRS vs implementasi sempat ada selisih minor (label status)",
         "Cocokkan SRS ↔ UI di akhir tiap sprint (Definition of Done)"],
    ]
    story.append(make_table(
        ["Sprint", "Berjalan baik", "Perlu diperbaiki", "Action item"],
        retro,
        [14 * mm, 58 * mm, 58 * mm, 48 * mm],
    ))

    story.append(Paragraph("Retrospective Akhir (Start – Stop – Continue)", H3))
    ssc = [
        ["Start",
         "Unit test untuk logika kalkulasi tarif/denda; pengecekan SRS otomatis per sprint; template env Vercel"],
        ["Stop",
         "Menunda hardening keamanan ke sprint akhir; menggabungkan 2 PBI besar dalam satu sprint tanpa buffer"],
        ["Continue",
         "Daily Scrum 15 menit; review PR antar-anggota; menautkan task ke ID FR/UC di SRS; pair testing lintas role"],
    ]
    story.append(make_table(
        ["Kategori", "Butir"],
        ssc,
        [28 * mm, 150 * mm],
    ))

    story.append(Spacer(1, 8))
    story.append(Paragraph(
        "Velocity: S1 = 26 SP, S2 = 29 SP, S3 = 26 SP, S4 = 29 SP, S5 = 21 SP (total 131 SP). "
        "Rata-rata 26 SP/sprint — stabil sebagai baseline planning sprint berikutnya.",
        NOTE,
    ))

    doc.build(story)
    print("OK:", OUTPUT)


if __name__ == "__main__":
    build()
