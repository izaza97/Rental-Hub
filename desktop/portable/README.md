# PS Rental Hub — bundle portabel (Deno)

Ini versi desktop portabel tanpa proses instalasi. Bundle ini menjalankan
kedua aplikasi Next.js (portal pelanggan dan admin) sebagai server lokal, lalu
membuka portal di browser default.

## Isi bundle

```
PS-Rental-Hub-Portable/
├── deno.exe            (Windows) atau deno (Linux/macOS)
├── launcher.js         menjaga dua server + membuka browser
├── config-server.js    halaman pengaturan awal
├── config.html         form koneksi Supabase
├── config.json         ditulis otomatis setelah mengisi form
├── next/
│   ├── client/server.js   (port 3000)
│   └── admin/server.js    (port 3001)
└── start.bat / start.sh
```

## Menjalankan

1. Extract zip.
2. Double-click `start.bat` (Windows) atau `start.sh` (Linux/macOS).
3. Jika `config.json` belum ada, browser akan terbuka ke halaman pengaturan.
   Masukkan connection string Supabase dari **Settings → Database → Connection string**
   (pilih Session pooler, port 6543) lalu klik **Simpan & Mulai Aplikasi**.
4. Setelah itu portal pelanggan terbuka di `http://127.0.0.1:3000`.
   Admin/back-office di `http://127.0.0.1:3001/login`.

Konfigurasi disimpan di `config.json` di folder bundle. Untuk mengubah koneksi,
hentikan aplikasi (tutup jendela terminal), edit `config.json`, lalu jalankan
`start.bat` / `start.sh` lagi.

## Catatan

- Bundle ini **tidak** menyimpan kredensial Supabase di kode atau zip; konfigurasi
  hanya ada di mesin pengguna.
- Server Next.js berjalan di `127.0.0.1` (tidak terekspos ke jaringan lokal).
- Jika port 3000/3001 sedang dipakai aplikasi lain, hentikan aplikasi itu dulu.
- Untuk aplikasi desktop native (jendela Electron + installer), lihat folder
  `../` dan README utama di `desktop/README.md`.
