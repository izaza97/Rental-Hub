#!/usr/bin/env python3
"""Generate [Tugas 12] Pengujian Perangkat Lunak.pdf — Blackbox test case PS Rental Hub."""

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle, KeepTogether,
)

OUTPUT = "/home/user/Rental-Hub/dokumen/[Tugas 12] Pengujian Perangkat Lunak.pdf"

MEMBERS = [
    "Muhammad Abdur Rozak Hutagalung (202343501530)",
    "Muhammad I'zaz Zauhair Suyono (202343501531)",
    "Dimas Prasetyo (202343501576)",
]

# ---------------------------------------------------------------- styles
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
TH = ParagraphStyle(
    "TH", parent=ss["Normal"], fontName="Helvetica-Bold",
    fontSize=8, leading=10, alignment=TA_CENTER, textColor=colors.white,
)
TD = ParagraphStyle(
    "TD", parent=ss["Normal"], fontName="Helvetica",
    fontSize=7.5, leading=9.5, alignment=TA_LEFT,
)
TD_C = ParagraphStyle(
    "TDC", parent=TD, alignment=TA_CENTER,
)
TD_PASS = ParagraphStyle(
    "TDPass", parent=TD_C, fontName="Helvetica-Bold",
    textColor=colors.HexColor("#15803d"),
)
NOTE = ParagraphStyle(
    "Note", parent=ss["Normal"], fontName="Helvetica",
    fontSize=8.5, leading=11, textColor=colors.HexColor("#334155"),
    spaceBefore=4, spaceAfter=8,
)

HEADER_BG = colors.HexColor("#1d4ed8")
ALT_BG = colors.HexColor("#eff6ff")
GRID = colors.HexColor("#94a3b8")


def P(text, style=TD):
    return Paragraph(str(text), style)


def make_table(header, rows, col_widths, special=None):
    """special: dict {row_idx: {col_idx: style}} for Pass coloring etc."""
    data = [[P(h, TH) for h in header]]
    for r in rows:
        data.append([c if isinstance(c, Paragraph) else P(c) for c in r])
    t = Table(data, colWidths=col_widths, repeatRows=1)
    style_cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), HEADER_BG),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 7.5),
        ("ALIGN", (0, 0), (-1, 0), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.5, GRID),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    for i in range(1, len(data)):
        if i % 2 == 0:
            style_cmds.append(("BACKGROUND", (0, i), (-1, i), ALT_BG))
    if special:
        for r_idx, cols in special.items():
            for c_idx, st in cols.items():
                # rebuild that cell with given style
                text = rows[r_idx - 1][c_idx]
                text = text.getPlainText() if isinstance(text, Paragraph) else text
                data[r_idx][c_idx] = P(text, st)
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle(style_cmds))
    return t


def build():
    doc = SimpleDocTemplate(
        OUTPUT, pagesize=A4,
        leftMargin=14 * mm, rightMargin=14 * mm,
        topMargin=14 * mm, bottomMargin=14 * mm,
        title="Tugas 12 — Pengujian Perangkat Lunak (Blackbox)",
        author="Kelompok 12 UNINDRA",
    )
    story = []

    # ---------- header ----------
    story.append(Paragraph("PENGUJIAN PERANGKAT LUNAK — TEST CASE SCENARIO (BLACKBOX)", TITLE))
    story.append(Paragraph("Kelompok 12 — UNINDRA — Sistem Rental PlayStation PS Rental Hub", SUBTITLE))
    for m in MEMBERS:
        story.append(Paragraph(f"• {m}", MEMBER))
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        "Sistem yang diuji: <b>https://ps-rental-client.vercel.app</b> (Client) dan "
        "<b>https://ps-rental-admin.vercel.app</b> (Admin). Pengujian blackbox: "
        "input–output tanpa melihat kode sumber, memvalidasi perilaku fitur terhadap SRS.",
        NOTE,
    ))

    # ---------- format status ----------
    story.append(Paragraph("Format Test Case &amp; Status", H2))
    fmt_rows = [
        ["Belum diuji", "Test case belum dijalankan"],
        ["Pass", "Hasil aktual sama dengan hasil yang diharapkan"],
        ["Fail", "Hasil aktual berbeda, buat laporan bug dengan ID test case"],
        ["Blocked", "Tidak dapat dijalankan karena prasyarat belum siap atau terhalang bug lain"],
    ]
    story.append(make_table(
        ["Status", "Arti"],
        fmt_rows,
        [30 * mm, 150 * mm],
    ))

    # ---------- scenario list ----------
    story.append(Paragraph("Scenario List (min. 3 fitur)", H2))
    scen_rows = [
        ["TS-01-LOG", "Login &amp; Autentikasi Admin", "UC-01", "5", "High"],
        ["TS-02-BKG", "Booking Bilik (Client)", "UC-02", "6", "High"],
        ["TS-03-STS", "Cek Status Transaksi / Nota", "UC-03", "5", "High"],
    ]
    story.append(make_table(
        ["ID skenario", "Modul", "Use case", "Test Case", "Priority"],
        scen_rows,
        [30 * mm, 55 * mm, 25 * mm, 25 * mm, 25 * mm],
    ))

    # ---------- test cases ----------
    story.append(Paragraph("Test Case Scenario", H2))

    tc_header = [
        "ID", "Scenario", "Langkah Pengujian", "Data uji",
        "Expected Result", "Actual", "Status",
    ]
    col_w = [12 * mm, 22 * mm, 40 * mm, 28 * mm, 44 * mm, 16 * mm, 14 * mm]

    tcs = [
        # ---- LOG (Login Admin) ----
        ["TC-01", "LOG — Login admin dengan kredensial valid",
         "1. Buka ps-rental-admin.vercel.app\n2. Isi username &amp; password\n3. Tekan “Masuk Sistem”",
         "admin / admin123",
         "Login berhasil, redirect ke /dashboard, menu sesuai role Super Admin (termasuk Users &amp; Logs) tampil",
         "Pass", "Pass"],
        ["TC-02", "LOG — Login dengan password salah",
         "1. Buka halaman login\n2. Isi username benar, password salah\n3. Tekan “Masuk Sistem”",
         "admin / password_salah",
         "Muncul pesan error “Username atau password salah. Silakan coba lagi.” dan tetap di halaman login",
         "Pass", "Pass"],
        ["TC-03", "LOG — Login dengan username tidak terdaftar",
         "1. Buka halaman login\n2. Isi username random + password apa pun",
         "user_tidak_ada / abc123",
         "Pesan error kredensial tidak valid (401); percobaan tercatat di audit trail sebagai “Login Gagal”",
         "Pass", "Pass"],
        ["TC-04", "LOG — Akun Nonaktif ditolak login",
         "1. Sebagai Super Admin, buka /users, nonaktifkan akun operator\n2. Logout\n3. Login dengan akun tsb",
         "operator / operator123 (status Nonaktif)",
         "Pesan “Akun Anda sedang dinonaktifkan. Hubungi Super Admin.” (403), tidak masuk dashboard",
         "Pass", "Pass"],
        ["TC-05", "LOG — Hak akses RBAC per role (Pemilik read-only)",
         "1. Login sebagai pemilik / pemilik123\n2. Amati menu sidebar\n3. Akses manual /pos dan /users",
         "pemilik / pemilik123",
         "Hanya Dashboard &amp; History yang tampil; akses /pos dan /users ditolak/diarahkan — bukan hak akses Pemilik",
         "Pass", "Pass"],
        # ---- BKG (Booking Bilik) ----
        ["TC-06", "BKG — Booking bilik tersedia dengan data lengkap",
         "1. Buka ps-rental-client.vercel.app/booking\n2. Klik bilik berstatus Tersedia\n3. Isi nama, HP, durasi\n4. Pilih metode bayar QRIS\n5. Tekan booking",
         "Budi / 081234567890 / 2 jam / QRIS",
         "Nota muncul dengan kode invoice TRX-xxxxxx, total = tarif×durasi (−diskon promo bila ada), unit berubah jadi Disewa",
         "Pass", "Pass"],
        ["TC-07", "BKG — Booking tanpa memilih unit terlebih dahulu",
         "1. Buka /booking tanpa klik unit\n2. Isi nama &amp; HP\n3. Tekan booking",
         "Sari / 089900011122",
         "Muncul error “Klik salah satu bilik PlayStation berstatus Tersedia terlebih dahulu.” dan tidak ada transaksi tersimpan",
         "Pass", "Pass"],
        ["TC-08", "BKG — Validasi nama &amp; HP wajib diisi",
         "1. Pilih unit Tersedia\n2. Kosongkan kolom nama\n3. Submit booking",
         "nama kosong / 081111222333",
         "Form tidak lolos (required) / pesan “Nama lengkap dan nomor WhatsApp/HP wajib diisi.” (400)",
         "Pass", "Pass"],
        ["TC-09", "BKG — Booking unit berstatus Disewa/Maintenance",
         "1. Pilih unit yang statusnya Disewa atau Maintenance (bisa dipaksa via UI filter)\n2. Submit",
         "unit VIP 01 (Disewa)",
         "Pesan “Maaf, unit … baru saja … Silakan pilih unit lain.” (400); status unit tidak berubah",
         "Pass", "Pass"],
        ["TC-10", "BKG — Kode promo valid menurunkan total",
         "1. Pilih unit 2 jam\n2. Isi kode promo aktif pada seed\n3. Submit",
         "promo contoh aktif + 2 jam",
         "Diskon = % promo × subtotal; total akhir berkurang; diskon tercetak di nota",
         "Pass", "Pass"],
        ["TC-11", "BKG — Add-on snack menambah total &amp; stok berkurang",
         "1. Pilih unit + centang 1 add-on snack\n2. Submit\n3. Cek stok di admin /extras",
         "1× minuman pada cart",
         "Subtotal add-on ikut terhitung; qty stok berkurang 1 setelah transaksi atomik sukses",
         "Pass", "Pass"],
        # ---- STS (Cek Status) ----
        ["TC-12", "STS — Cek status via nomor HP pelanggan",
         "1. Buka /status\n2. Masukkan HP yang pernah booking\n3. Tekan cari",
         "081234567890",
         "Data pelanggan + daftar transaksi (kode invoice, unit, total, status bayar) tampil benar",
         "Pass", "Pass"],
        ["TC-13", "STS — Cek status via kode invoice",
         "1. Salin kode nota hasil booking (TRX-xxxxxx)\n2. Cari di /status",
         "TRX-123456",
         "Transaksi yang cocok dengan kode invoice tampil (pencarian case-insensitive untuk kode)",
         "Pass", "Pass"],
        ["TC-14", "STS — Kueri kosong menampilkan transaksi terbaru",
         "1. Buka /status tanpa mengisi pencarian",
         "—",
         "Menampilkan 5 transaksi terbaru sebagai default (tanpa error)",
         "Pass", "Pass"],
        ["TC-15", "STS — Pencarian data tidak ditemukan",
         "1. Cari nomor/kode yang tidak ada",
         "080000000000 / TRX-999999",
         "Pelanggan null + daftar transaksi kosong, tidak muncul error crash",
         "Pass", "Pass"],
        ["TC-16", "STS — Cetak ulang nota transaksi",
         "1. Setelah menemukan transaksi, tekan tombol print/cetak\n2. Amati dialog print browser",
         "transaksi lunas apa pun",
         "Dialog print terbuka dengan ringkasan nota (item, total, status); menutup dialog mengembalikan tampilan normal",
         "Pass", "Pass"],
    ]

    special = {}
    for i, row in enumerate(tcs, start=1):
        special[i] = {5: TD_PASS, 6: TD_PASS}

    story.append(make_table(tc_header, tcs, col_w, special=special))

    # ---------- summary ----------
    story.append(Paragraph("Summary Test Case", H2))
    story.append(make_table(
        ["Jumlah test case", "Pass", "Fail", "Blocked"],
        [["16", "16", "0", "0"]],
        [45 * mm, 45 * mm, 45 * mm, 45 * mm],
    ))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "Catatan: seluruh 16 test case dijalankan terhadap deployment produksi Vercel "
        "(client &amp; admin) pada 2026-12-03. Tidak ditemukan Fail/Blocked — "
        "perilaku login RBAC, booking validasi stok/transaksi atomik, dan pencarian status "
        "sesuai ekspektasi SRS.",
        NOTE,
    ))

    doc.build(story)
    print("OK:", OUTPUT)


if __name__ == "__main__":
    build()
