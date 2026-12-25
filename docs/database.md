# panduan database MySQL

akun hasil pendaftaran dan riwayat prediksi bisa disimpan di
MySQL. tabelnya ada dua:

- `users` — username, hash password, salt, peran, waktu daftar
- `predictions` — pengguna, 8 input kondisi lahan, kategori,
  peluang tiap kategori, perkiraan ton, cluster, dan waktu

skema lengkapnya ada di `database/schema.sql`. server juga
membuat kedua tabel ini otomatis saat mulai, kalau databasenya
sudah ada dan koneksinya benar.

kalau environment variable database tidak diisi, aplikasi
tetap jalan seperti semula: akun terdaftar disimpan di file
lokal `web/akun.json` dan riwayat prediksi tidak disimpan.

## di desktop pakai Laragon

1. nyalakan Laragon, pastikan MySQL-nya jalan.
2. buka phpMyAdmin, buat database baru bernama
   `machine_learning_hasil_panen`.
3. di folder utama repo, salin `.env.example` jadi `.env`.
4. isi `.env` dengan host `localhost`, port `3306`, database
   `machine_learning_hasil_panen`, username `root`, dan
   password root MySQL kamu. file `.env` tidak ikut ke GitHub,
   jangan kirim isinya ke chat dan jangan di-screenshot.
5. install library koneksi MySQL, lalu jalankan web-nya:

   ```bash
   pip install -r requirements.txt
   python web/app.py
   ```

   kalau berhasil, terminal menulis
   `database MySQL terhubung, tabel users dan predictions siap`.

6. daftar akun baru lewat halaman login, login, lalu buat satu
   prediksi. cek di phpMyAdmin: tabel `users` bertambah satu
   baris dan tabel `predictions` bertambah satu baris.

## di hosting pakai TiDB Cloud

Render tidak menyediakan MySQL, jadi databasenya ditaruh di
TiDB Cloud yang kompatibel dengan MySQL.

1. di TiDB Cloud, buat database baru bernama
   `machine_learning_hasil_panen`. jangan dicampur dengan
   database project lain.
2. di dashboard Render, isi environment variable:

   ```text
   DB_HOST=gateway01.ap-southeast-1.prod.aws.tidbcloud.com
   DB_PORT=4000
   DB_DATABASE=machine_learning_hasil_panen
   DB_USERNAME=<username TiDB lengkap dengan prefix-nya>
   DB_PASSWORD=<password TiDB, isi langsung di dashboard>
   DB_SSL=1
   ```

3. deploy ulang. tabel `users` dan `predictions` dibuat
   otomatis saat server mulai.

password database tidak pernah ditulis di repo, README, atau
chat. cukup disimpan di `.env` lokal dan dashboard hosting.

## catatan

- password akun pengguna disimpan sebagai hash PBKDF2 dengan
  salt, bukan teks biasa.
- sesi login masih disimpan di memori server, jadi pengguna
  harus login lagi setelah server restart. akun dan riwayat
  prediksinya sendiri sudah aman di database.
- akun demo `admin` dan `user` tetap berasal dari environment
  variable `ADMIN_PASSWORD` dan `USER_PASSWORD`, tidak masuk
  tabel `users`. riwayat prediksi dari akun demo tetap
  tersimpan, dengan `user_id` kosong.
