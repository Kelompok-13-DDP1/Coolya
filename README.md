# CoolYa!

Website kerja kelompok dengan pengingat jadwal melalui WhatsApp dan bantuan AI untuk menyusun teks pengingat.

## Menjalankan pengingat

1. Pasang dependensi dan jalankan migrasi database:

       python -m pip install -r requirements.txt
       python manage.py migrate

2. Buat akun lokal jika belum punya:

       python manage.py createsuperuser

3. Jalankan website di satu terminal:

       python manage.py runserver

4. Jalankan pemeriksa pengingat di terminal kedua setelah WhatsApp Cloud API dikonfigurasi:

       python manage.py process_due_reminders --watch

   Pemeriksa melihat jadwal setiap 30 detik. Hentikan dengan Ctrl+C. Untuk melihat jumlah jadwal yang sudah jatuh tempo tanpa mengirim atau mengubah statusnya, jalankan python manage.py process_due_reminders --dry-run.

## Membuat teks pengingat dengan AI

Di halaman Pengingat, tulis topik atau catatan singkat, lalu pilih Buatkan teks dengan AI. Hasilnya masuk ke kolom isi pesan dan masih bisa kamu edit sebelum disimpan. Catatan dikirim ke Gemini untuk dibuatkan draf. Gemini 3.7 Flash tercantum di free tier Google dengan kuota terbatas. Pada free tier, Google dapat menggunakan isi permintaan untuk meningkatkan produknya, jadi jangan masukkan data pribadi. Tanpa kunci API, kamu masih bisa menulis pesan sendiri dan menyimpan jadwal.

Salin .env.example menjadi .env, lalu isi GEMINI_API_KEY dengan kunci dari https://aistudio.google.com/apikey. Model default adalah gemini-3.7-flash; ubah GEMINI_MODEL jika ingin memakai model Gemini lain yang tersedia. Free tier memiliki batas kuota yang dapat berubah. Jangan commit atau membagikan file .env.

## Menghubungkan WhatsApp Cloud API

Isi WHATSAPP_ACCESS_TOKEN, WHATSAPP_PHONE_NUMBER_ID, WHATSAPP_API_VERSION, WHATSAPP_TEMPLATE_NAME, dan WHATSAPP_TEMPLATE_LANGUAGE di file .env dengan pengaturan dari akun Meta/WhatsApp Business Platform. Jangan commit token.

Template pesan WhatsApp harus sudah disetujui dan memiliki dua nilai teks pada isi pesan: {{1}} untuk isi pesan pengingat dan {{2}} untuk waktu jadwal. Isi pesan AI maupun pesan yang ditulis sendiri dikirim sebagai nilai {{1}}; waktu dikirim sebagai {{2}}.

Tanpa pengaturan WhatsApp, halaman pengingat dan pembuatan draf AI tetap bisa dipakai, tetapi pengiriman yang jatuh tempo akan berstatus gagal. Setelah konfigurasi siap, pengingat gagal dapat dimasukkan kembali ke antrean lewat tombol Coba lagi.
