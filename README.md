# machine learning hasil panen

machine learning pakai python, datasetnya hasil panen.
aplikasi webnya fokus ke perhitungan regresi buat memperkirakan
hasil panen dalam ton. perbandingan algoritma regresinya ada di
notebook folder `regresi-hasil-panen/`, dan model paling
optimalnya, Polynomial Regression degree 2, yang dipakai di web.
klasifikasi dan clustering pernah dicoba sebagai eksperimen
pembanding saja, tidak dipakai di aplikasi web.

semua algoritmanya dihitung dari nol pakai python biasa, belum pakai
scikit-learn, jadi rumus di dalamnya masih kelihatan dan bisa
dijelaskan satu-satu. akun dan riwayat prediksi bisa disimpan di
Supabase atau MySQL, panduannya ada di docs/database.md.
dashboard admin menampilkan siapa saja yang mendaftar dan
input prediksi lengkap tiap user, tanpa password/hash.

## dataset

`data/dataset_hasil_panen.csv`, 300 baris dan 9 kolom, tidak ada data
kosong. 8 kolom jadi fitur: curah hujan, suhu rata-rata, kelembapan,
pH tanah, pupuk, luas lahan, umur tanam, dan intensitas matahari.
targetnya `hasil_panen_ton`.

## metode yang dipakai

### 1. regresi (dipakai di web)

targetnya angka hasil panen dalam ton, jadi regresi memang cocok
buat dataset ini. 3 algoritma dibandingkan pakai cross validation
5-fold, perhitungan lengkapnya ada di notebook
`regresi-hasil-panen/regresi_hasil_panen.ipynb`:

| algoritma | MAE | RMSE | R2 |
| --- | --- | --- | --- |
| Linear Regression | 2,382 ton | 3,348 | 0,9416 |
| Polynomial Regression (degree=2) | 1,995 ton | 2,666 | 0,9631 |
| Ridge Regression (alpha=1) | 2,381 ton | 3,348 | 0,9416 |

yang paling optimal **Polynomial Regression degree 2**, itu yang
dipakai buat perhitungan di aplikasi web. degree 3 sudah
overfitting, MAE-nya naik ke 3,409 ton. model terbaiknya juga
disimpan sebagai pickle di
`regresi-hasil-panen/model_regresi_hasil_panen.pkl`.

### 2. klasifikasi (eksperimen pembanding, tidak dipakai di web)

datasetnya tidak punya label kelas, jadi waktu eksperimen label
dibuat dari hasil panennya: **Rendah** di bawah 15 ton (95 data),
**Sedang** 15-30 ton (98 data), **Tinggi** di atas 30 ton
(107 data). kolom hasil panen sendiri tidak dipakai sebagai fitur.

3 algoritma dibandingkan pakai cross validation 5-fold:

| algoritma | akurasi | F1 macro |
| --- | --- | --- |
| Gaussian Naive Bayes | 88,98% | 0,8903 |
| KNN (k=21) | 77,64% | 0,7720 |
| Decision Tree (depth=4) | 88,32% | 0,8828 |

yang paling optimal **Gaussian Naive Bayes**, sekalian paling
cepat. tapi karena labelnya bukan label asli dari dataset,
klasifikasi ini hanya jadi eksperimen perbandingan di
`experiments/perbandingan_klasifikasi.py`, tidak dipakai di
aplikasi web.

### 3. clustering (eksperimen pembanding, tidak dipakai)

pakai **K-Means** buat mengelompokkan kondisi lahan dan budidaya
(curah hujan, suhu, kelembapan, pH, pupuk, umur tanam, intensitas
matahari). luas lahan dan hasil panen tidak ikut. eksperimennya
k = 2, 3, dan 4:

| k | silhouette | ukuran cluster |
| --- | --- | --- |
| 2 | 0,1095 | 151, 149 |
| 3 | 0,1107 | 93, 90, 117 |
| 4 | 0,1106 | 75, 59, 76, 90 |

k=3 silhouette-nya paling tinggi, tapi selisihnya tipis dan nilainya
kecil, artinya kelompoknya memang tumpang tindih, tidak terpisah
tegas. itu wajar karena kondisi lahannya menyebar merata.

## aplikasi web

aplikasi webnya ada di folder `web/` dan fokus ke perhitungan
regresi: Polynomial Regression degree 2 buat perkiraan hasil
panen dalam ton.
pengguna mengisi 8 fitur kondisi lahan, web menampilkan
hasilnya. kalau ada isian di luar rentang data latih, web memberi
peringatan. tampilannya memakai foto lahan dan panen bawang merah
supaya dekat dengan tema petani, lengkap dengan efek 3D di tombol
dan kartu, animasi teks, dan animasi hasil prediksi.

aplikasinya punya dua peran login. ini tambahan saja, tugasnya
sendiri tidak mewajibkan login, tapi biar aplikasinya lebih lengkap
seperti aplikasi beneran:

| peran | username | password | bisa apa |
| --- | --- | --- | --- |
| admin | `admin` | diatur lewat `ADMIN_PASSWORD` | prediksi + halaman admin berisi ringkasan dataset dan tabel perbandingan algoritma |
| user | `user` | diatur lewat `USER_PASSWORD` | halaman prediksi saja |

password itu akun demo buat presentasi, disimpan sebagai hash dan
bisa diganti lewat environment variable `ADMIN_PASSWORD` dan
`USER_PASSWORD` sebelum server dijalankan.

halamannya dipisah dua alamat: `http://127.0.0.1:8000/login`
khusus user (masuk ke dashboard prediksi, ada tombol **Daftar
Akun** untuk yang belum terdaftar, dan keterangan cara memakai
web prediksi di bagian bawah), sedangkan
`http://127.0.0.1:8000/admin` khusus admin (form login admin,
lalu dashboard ringkasan dataset dan perbandingan model). akun
user tidak bisa masuk lewat halaman admin, begitu juga
sebaliknya. setelah daftar, pengguna kembali ke halaman login
lalu masuk ke dashboardnya. akun yang terdaftar tersimpan
sebagai hash di `web/akun.json` di komputer yang menjalankan
server (file ini tidak ikut ke GitHub), jadi akunnya tetap ada
setelah server dimatikan dan dijalankan lagi.

servernya pakai `http.server` bawaan python, jadi tidak perlu
install Flask. cara menjalankannya:

```bash
python web/app.py
```

lalu buka http://127.0.0.1:8000 di browser.

## struktur folder

```text
machine-learning-hasil-panen/
├── data/
│   ├── dataset_hasil_panen.csv   dataset project, 300 baris
│   └── contoh.csv                dataset kecil buat latihan
├── regresi-hasil-panen/
│   ├── regresi_hasil_panen.ipynb notebook perhitungan regresi
│   ├── dataset_hasil_panen.csv
│   ├── model_regresi.py
│   ├── model_regresi_hasil_panen.pkl
│   └── hasil_perbandingan_regresi.csv
├── experiments/
│   ├── perbandingan_klasifikasi.py
│   ├── perbandingan_regresi.py
│   └── clustering_kmeans.py
├── examples/
│   ├── contoh_naive_bayes.py
│   ├── contoh_knn.py
│   └── contoh_lainnya.py
├── src/
│   ├── naive_bayes.py
│   ├── knn.py
│   ├── decision_tree.py
│   ├── linear_regression.py
│   ├── polynomial_regression.py  polynomial + ridge
│   ├── logistic_regression.py
│   ├── kmeans.py
│   └── utils.py                  jarak, akurasi, bagi data, normalisasi
├── main.py                       entrypoint serverless Vercel
├── vercel.json                   konfigurasi function Vercel dari main.py
├── web/
│   ├── assets/                   foto lahan dan panen buat tampilan
│   ├── app.py                    server, login, model prediksi
│   ├── database.py               koneksi Supabase/MySQL akun dan riwayat
│   ├── index.html                dashboard prediksi (user)
│   ├── login.html                login dan daftar khusus user
│   ├── admin-login.html          login khusus admin
│   ├── admin.html                dashboard ringkasan dataset dan model
│   ├── style.css
│   ├── script.js
│   └── admin.js
├── tests/
│   ├── test_algoritma.py
│   ├── test_database.py
│   ├── test_vercel.py
│   └── test_web.py
├── database/
│   ├── supabase_schema.sql       query tabel buat SQL Editor Supabase
│   └── schema.sql                skema tabel MySQL users dan predictions
├── docs/
│   ├── database.md               panduan database Supabase dan MySQL
│   └── deployment.md             panduan hosting web-nya
├── Dockerfile                    buat jalanin web di container
├── Procfile                      perintah jalan buat platform hosting
├── CONTRIBUTING.md               aturan branch buat kerja kelompok
├── requirements.txt
└── README.md
```

## cara jalanin

```bash
pip install -r requirements.txt
# notebook regresi dibuka di VS Code: regresi-hasil-panen/regresi_hasil_panen.ipynb
python experiments/perbandingan_klasifikasi.py
python experiments/perbandingan_regresi.py
python experiments/clustering_kmeans.py
python web/app.py
python -m unittest discover -s tests
```

contoh kecil buat belajar tiap algoritma ada di folder `examples/`.

## hosting

web-nya sudah online di https://machine-learning-hasil-panen.vercel.app
dan disiapkan buat di-hosting: server membaca `HOST`
dan `PORT` dari environment variable, ada endpoint `/healthz`
buat cek server hidup, dan ada `Dockerfile` kalau platformnya
pakai container. panduan lengkapnya di
[docs/deployment.md](docs/deployment.md).

kalau kerja kelompok, aturan branch-nya ada di
[CONTRIBUTING.md](CONTRIBUTING.md). intinya `main` jangan
di-push langsung, bikin branch sesuai tugas lalu pull request.
