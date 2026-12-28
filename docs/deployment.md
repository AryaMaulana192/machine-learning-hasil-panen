# panduan hosting web prediksi hasil panen

web ini pakai server bawaan Python. buat hosting server biasa,
cukup menjalankan satu perintah dari folder utama repo:

```bash
python web/app.py
```

server membaca dua environment variable:

| variable | bawaan | keterangan |
| --- | --- | --- |
| `HOST` | `0.0.0.0` | alamat server menerima koneksi |
| `PORT` | `8000` | biasanya diisi otomatis oleh platform hosting |

ada juga endpoint `GET /healthz` yang menjawab
`{"status": "ok"}` buat health check platform hosting.

## sebelum hosting, wajib ganti password demo

akun demo `admin` dan `user` password bawaannya tertulis di
README, jadi siapa pun bisa masuk sebagai admin kalau tidak
diganti. di dashboard hosting, isi environment variable:

```text
ADMIN_PASSWORD=<password admin pilihan kelompok>
USER_PASSWORD=<password user pilihan kelompok>
```

jangan menulis password aslinya di repo, README, atau chat
kelompok. cukup disimpan di dashboard hosting.

buat akun dan riwayat prediksi yang tidak hilang saat restart,
isi juga `DATABASE_URL` Supabase atau environment variable database MySQL/TiDB
(`DB_HOST`, `DB_PORT`, `DB_DATABASE`, `DB_USERNAME`,
`DB_PASSWORD`, `DB_SSL`). panduan lengkapnya ada di
docs/database.md.

## pilihan cara hosting

### 1. Vercel + Supabase (bisa dibuka dari banyak device)

repo ini sudah disiapkan buat Vercel:

- `main.py` menjalankan handler web yang sama sebagai aplikasi WSGI
  Python serverless function.
- `vercel.json` mengarahkan semua halaman dan API ke function
  itu, sekaligus memasukkan folder `web`, `src`, dan `data`.
- akun dan riwayat prediksi disimpan di Supabase lewat
  `DATABASE_URL`, jadi data yang sama terlihat dari laptop, HP,
  dan device lain.
- sesi login memakai cookie bertanda tangan, jadi tidak hilang
  hanya karena request ditangani instance Vercel yang berbeda.

langkah deploy:

1. di Vercel, pilih **Add New > Project**, lalu import repo
   GitHub `AryaMaulana192/machine-learning-hasil-panen`.
2. root directory biarkan folder utama repo. framework preset
   biarkan terdeteksi otomatis/Other, build command dan output
   directory tidak perlu diisi manual.
3. sebelum deploy, isi environment variable berikut untuk
   **Production** (dan Preview kalau mau):

   ```text
   DATABASE_URL=<redacted>
   ADMIN_PASSWORD=<redacted>
   USER_PASSWORD=<redacted>
   SESSION_SECRET=<redacted>
   ```

   `DATABASE_URL` adalah connection string PostgreSQL/pooler
   Supabase yang sama dengan yang dipakai di `.env` lokal.
   jangan memakai publishable key atau anon key di sini.
4. production branch diarahkan ke `main` setelah perubahan
   branch `backend` di-merge lewat pull request. selama masih
   pengujian, production branch bisa diarahkan sementara ke
   `backend` lewat **Settings > Git**.
5. klik **Deploy**. setelah selesai, buka domain
   `*.vercel.app` dari laptop dan HP, daftar/login, buat
   prediksi, lalu cek dashboard admin.

aplikasi sengaja menolak jalan di Vercel kalau salah satu dari
empat environment variable di atas kosong. itu pengaman supaya
versi publik tidak pernah memakai password bawaan lokal.

### 2. platform dari GitHub (Render, Railway, dan sejenisnya)

1. hubungkan repo `machine-learning-hasil-panen` dari GitHub.
2. root directory dikosongkan (folder utama repo).
3. build command boleh dikosongkan, atau
   `pip install -r requirements.txt` (isinya kosong, memang
   tidak ada library tambahan).
4. start command: `python web/app.py`
5. isi environment variable `ADMIN_PASSWORD` dan
   `USER_PASSWORD` seperti di atas. `PORT` biasanya diisi
   otomatis oleh platform, tidak perlu diisi sendiri.
6. deploy dari branch `main`, supaya yang online selalu versi
   final hasil merge pull request.

repo ini juga punya `Procfile` dan `.python-version`, jadi
platform yang membaca file itu langsung tahu perintah jalannya
dan versi Python-nya (3.13).

### 3. Docker (VPS atau platform container)

```bash
docker build -t machine-learning-hasil-panen .
docker run --rm -p 8000:8000 \
  -e ADMIN_PASSWORD=<password admin> \
  -e USER_PASSWORD=<password user> \
  machine-learning-hasil-panen
```

lalu buka `http://127.0.0.1:8000`. di VPS, arahkan domain dan
HTTPS ke port container ini pakai reverse proxy.

### 4. jalan di laptop / komputer mana pun

```bash
git clone https://github.com/AryaMaulana192/machine-learning-hasil-panen.git
cd machine-learning-hasil-panen
python web/app.py
```

lalu buka `http://127.0.0.1:8000`. cukup Python 3.13, tidak
perlu install apa-apa lagi.

## batasan yang perlu diketahui kelompok

- kalau environment variable database tidak diisi, akun hasil
  pendaftaran disimpan di file `web/akun.json` di mesin yang
  menjalankan server dan bisa hilang saat restart/redeploy.
  isi `DATABASE_URL` Supabase atau database MySQL/TiDB supaya akun dan riwayat prediksi
  tersimpan permanen, lihat docs/database.md.
- sesi login memakai cookie bertanda tangan yang berlaku
  7 hari. mengganti `SESSION_SECRET` membuat semua pengguna
  harus login lagi.
- di Vercel, request pertama setelah lama tidak dipakai bisa
  terasa lebih lambat karena function dan model baru dimuat.
  request berikutnya biasanya lebih cepat.
