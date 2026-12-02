# CoolYa!

Website kerja kelompok dengan halaman pengingat jadwal melalui WhatsApp.

## Menjalankan pengingat

1. Pasang dependensi dan jalankan migrasi database:

   ```powershell
   python -m pip install -r requirements.txt
   python manage.py migrate
   ```

2. Buat akun lokal jika belum punya:

   ```powershell
   python manage.py createsuperuser
   ```

3. Jalankan website di satu terminal:

   ```powershell
   python manage.py runserver
   ```

4. Jalankan pemeriksa pengingat di terminal kedua:

   ```powershell
   python manage.py process_due_reminders --watch
   ```

   Pemeriksa melihat jadwal setiap 30 detik. Hentikan dengan `Ctrl+C`. Untuk melihat jumlah jadwal yang sudah jatuh tempo tanpa mengirim atau mengubah statusnya, jalankan `python manage.py process_due_reminders --dry-run`.

## Migrasi DB SQlite ke Lokal

1. Jalankan command berikut di powershell untuk migrasi data DB SQlite ke local
   (agar fitur bisa run)

   .\.venv\Scripts\python.exe manage.py migrate

## Menghubungkan WhatsApp Cloud API

Salin `.env.example` menjadi `.env`, lalu isi pengaturan dari akun Meta/WhatsApp Business Platform masing-masing. Jangan commit `.env` atau membagikan access token.

Template pesan WhatsApp harus sudah disetujui dan memiliki dua nilai teks pada isi pesan: `{{1}}` untuk nama pengingat dan `{{2}}` untuk waktu pengingat. Isi nama template, kode bahasanya, ID nomor bisnis, token, dan versi Graph API sesuai konfigurasi Meta.

Tanpa pengaturan WhatsApp, halaman pengingat tetap bisa dipakai, tetapi pengiriman yang jatuh tempo akan berstatus gagal dengan keterangan bahwa konfigurasi belum lengkap. Setelah konfigurasi siap, pengingat gagal dapat dimasukkan kembali ke antrean lewat tombol **Coba lagi**.
