# PS Rental Hub — Aplikasi Desktop (Electron)

Wrapper desktop untuk dua aplikasi Next.js yang ada di repositori ini:

| Jendela | Aplikasi | Port lokal |
|---|---|---|
| Portal Pelanggan | `ps-rental-client` | `3000` |
| Admin / Back-Office | `ps-rental-admin` | `3001` |

Aplikasi desktop menjalankan keduanya sebagai server Next.js **standalone**
(built dengan `output: 'standalone'`) di `127.0.0.1`, lalu menampilkan halaman
dalam jendela Electron native. Tidak ada koneksi langsung dari renderer ke
database; seluruh akses data tetap melalui API Next.js.

## Prasyarat

- Node.js 20 atau lebih baru
- npm
- Koneksi internet saat installasi (npm registry dan bineri Electron)

## Menjalankan dalam mode pengembangan

```bash
cd desktop
npm install
npm run build:next
npm run dev
```

`npm run build:next` membangun ulang kedua aplikasi Next.js dalam mode
standalone dan menyalin hasilnya ke `desktop/next-apps/`. Proses build tidak
memerlukan `DATABASE_URL` karena pool PostgreSQL dibuat lazy saat request pertama
tiba.

Saat Electron pertama kali terbuka, muncul layar konfigurasi. Isi:

- **DATABASE_URL** (wajib) — connection string Supabase. Pilih Session pooler,
  port `6543`.
- **AUTH_SECRET** (opsional) — secret tanda tangan sesi admin.
- Kolom Supabase tambahan (opsional) — disimpan untuk kompatibilitas; build
  desktop saat ini mengakses data melalui `DATABASE_URL`.

Konfigurasi disimpan di `config.json` di folder `userData` Electron (misalnya
`%APPDATA%\PS Rental Hub\config.json` di Windows) dengan izin khusus pengguna.
Tidak ada kredensial yang dikirim ke mana pun selain Supabase.

## Membuat instalator / paket

```bash
cd desktop
npm run dist:win     # Windows: ZIP + portable .exe
npm run dist:linux   # Linux: AppImage + .deb
npm run dist         # target default dari konfigurasi electron-builder
```

Hasil ada di `desktop/dist/`. Pada Linux, target `AppImage` dan `deb`; pada
Windows, target `zip` dan `portable`. Target `NSIS` (installer `.exe` klasik)
lebih baik dibuat di Windows karena memerlukan Wine jika dijalankan di Linux;
target `dmg` hanya bisa dibuat di macOS.

Contoh output:

```
desktop/dist/PS Rental Hub-1.0.0-win-x64.zip
desktop/dist/PS Rental Hub-1.0.0-win-x64.portable.exe
desktop/dist/PS Rental Hub-1.0.0-linux-x64.AppImage
```

> **Catatan Java:** proyek ini ditulis dengan Next.js/JavaScript, bukan Java.
> Tidak ada langkah `javac` yang berguna di sini — meng-compile ulang dengan
> Java berarti menulis ulang seluruh aplikasi. Bundling desktop yang tepat
> untuk codebase Next.js adalah Electron (atau Tauri); wrapper ini menghasilkan
> executable native untuk platform target.

## Struktur folder

```
desktop/
├── electron/
│   ├── main.js          proses utama Electron, server manager, menu
│   ├── preload.js       jembatan IPC aman
│   ├── config.html      layar konfigurasi awal / pengaturan
│   └── error.html       layar kegagalan dengan aksi restart
├── scripts/
│   ├── build-next.mjs   build standalone kedua aplikasi Next.js
│   └── package-portable.py  bundle portabel Deno (lihat portable/)
├── portable/            varian portabel tanpa instalasi Electron
├── next-apps/           hasil build (tidak di-commit; di-generate)
└── package.json
```

## Troubleshooting

- **`DATABASE_URL` error / halaman kosong data:** cek connection string Supabase.
  Gunakan Session pooler (port 6543) dan pastikan project aktif.
- **Port 3000/3001 dipakai:** tutup aplikasi lain yang menjalan di port itu.
  Launcher akan mencoba port berikutnya hanya pada bundle portabel; aplikasi
  Electron memakai port yang tersedia dan mencatatnya di log.
- **`electron` gagal download saat `npm install`:** jaringan korporat/proxy mungkin
  memblokir GitHub. Atur proxy atau unduh bineri Electron secara manual lalu
  atur `electron_config_cache` (lihat dokumentasi Electron).
- **Build Next.js gagal karena memory:** tambahkan swap atau jalankan satu
  aplikasi per waktu (`node scripts/build-next.mjs` memproses keduanya
  berurutan).

## Varian portabel

`desktop/portable/` berisi launcher Deno yang tidak memerlukan proses build
atau instalasi Electron. Zipe-nya (`desktop/dist/PS-Rental-Hub-Portable-*.zip`)
memuat runtime Deno, server standalone, launcher, dan halaman konfigurasi.
Cukup extract dan jalankan `start.bat` (Windows) atau `start.sh`. Lihat
`portable/README.md`.
