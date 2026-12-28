# panduan hosting web prediksi hasil panen

web ini pakai server bawaan Python, tidak ada library yang
perlu diinstall. jadi hostingnya cukup menjalankan satu
perintah dari folder utama repo:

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

### 1. platform dari GitHub (Render, Railway, dan sejenisnya)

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

### 2. Docker (VPS atau platform container)

```bash
docker build -t machine-learning-hasil-panen .
docker run --rm -p 8000:8000 \
  -e ADMIN_PASSWORD=<password admin> \
  -e USER_PASSWORD=<password user> \
  machine-learning-hasil-panen
```

lalu buka `http://127.0.0.1:8000`. di VPS, arahkan domain dan
HTTPS ke port container ini pakai reverse proxy.

### 3. jalan di laptop / komputer mana pun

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
- sesi login disimpan di memori server, jadi semua pengguna
  harus login lagi setelah server restart.
- jalankan satu instance server saja. kalau nanti penggunanya
  banyak, akun dan sesi perlu dipindah ke database beneran.
  itu tugas branch backend berikutnya, bukan sekarang.
