# Membangun bundle portabel

Bundle portabel dibuat dengan:

```bash
python3 scripts/package-portable.py
```

Skrip ini:

1. Salin `desktop/next-apps/client` dan `desktop/next-apps/admin` (hasil
   `npm run build:next`) ke stage.
2. Salin runtime Deno dari `desktop/portable/vendor/win/deno.exe` atau
   `vendor/linux/deno` (binary tidak di-commit; unduh dari PyPI package
   `deno` atau letakkan manual).
3. Tambahkan `launcher.js`, `config-server.js`, `config.html`, `README.md`,
   dan skrip start.
4. Buat ZIP di `desktop/dist/`:
   - `PS-Rental-Hub-Portable-Windows.zip`
   - `PS-Rental-Hub-Portable-Linux.zip`

Skrip ini tidak membuat build Next.js; jalankan `npm run build:next` dulu.
ZIP tidak berisi kredensial Supabase; konfigurasi dibuat pengguna di
`config.json` saat aplikasi pertama kali dijalankan.
