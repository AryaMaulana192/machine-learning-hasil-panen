# aturan kerja kelompok di repo ini

biar rapi dan tidak saling menimpa, kerjaan backend dipusatkan
di branch `backend` dan kerjaan tampilan dipusatkan di branch
`frontend`. tugas lain pakai branch per tugas. `main` hanya
menerima hasil yang sudah diperiksa lewat pull request.

## branch

- `main` isinya versi final yang sudah digabung. jangan push
  langsung ke `main`.
- `backend` branch khusus backend, database, API, dan hosting.
  branch ini tidak dihapus setelah merge. pekerjaan backend
  dikumpulkan dulu di sini, lalu dibuatkan pull request
  `backend` ke `main` kalau sudah stabil dan sudah diperiksa.
- tugas backend berikutnya bikin branch tugas dari `backend`
  terbaru, lalu pull request-nya ke `backend`, bukan langsung
  ke `main`. contoh: `feat/backend-login`, `fix/backend-api`.
- `frontend` branch khusus tampilan web: HTML, CSS, JavaScript,
  gambar, dan animasi. branch ini juga tidak dihapus setelah
  merge. pekerjaan tampilan dikumpulkan dulu di sini, lalu
  dibuatkan pull request `frontend` ke `main` kalau sudah
  stabil dan sudah diperiksa.
- tugas frontend berikutnya bikin branch tugas dari `frontend`
  terbaru, lalu pull request-nya ke `frontend`, bukan langsung
  ke `main`. contoh: `feat/frontend-dashboard`,
  `fix/frontend-login`.
- tugas di luar backend dan frontend bikin branch baru dari
  `main` terbaru:

  | tugas | contoh nama branch |
  | --- | --- |
  | backend / API / hosting | `feat/backend-login` |
  | tampilan web | `feat/frontend-dashboard` |
  | algoritma / model | `feat/model-ml` |
  | laporan / dokumentasi | `docs/laporan` |
  | perbaikan bug | `fix/login-user` |

- satu branch tugas buat satu tugas. kalau tugasnya selesai dan
  sudah di-merge, branch tugasnya dihapus. pengecualiannya
  `backend` dan `frontend`, karena dua branch itu branch tetap
  sesuai bidangnya.
- supaya tidak ketinggalan jauh dari `main`, branch `backend`
  dan `frontend` disamakan lagi dengan `main` secara berkala
  sebelum pull request berikutnya.

## alur kerja

alur tugas backend:

```bash
git fetch origin
git checkout backend
git pull
git checkout -b feat/backend-login

# kerjakan, lalu:
git add .
git commit -m "jelaskan perubahanmu dengan singkat"
git push -u origin feat/backend-login
```

setelah push, buka GitHub lalu buat **Pull Request** dari
branch tugas backend ke `backend`. kalau kumpulan perubahan
backend sudah stabil, buat pull request dari `backend` ke
`main`, minta satu teman kelompok memeriksa, baru di-merge.

alur tugas frontend sama, tapi branch tugasnya dibuat dari
`frontend` dan pull request-nya ke `frontend`. kalau kumpulan
perubahan tampilan sudah stabil, buat pull request dari
`frontend` ke `main`.

alur tugas di luar backend dan frontend sama, tapi branch
tugasnya dibuat dari `main` dan pull request-nya langsung
ke `main`.

sebelum pull request, jalankan tes dulu:

```bash
python -m unittest discover -s tests
```

## struktur folder

- `src/` algoritma machine learning-nya
- `experiments/` script perbandingan algoritma
- `web/` aplikasi web: `app.py` itu server/backend-nya,
  file `.html`, `.css`, dan `.js` itu frontend-nya
- `data/` dataset
- `tests/` tes otomatis
- `docs/` panduan, misalnya panduan hosting

## yang tidak boleh ikut ke GitHub

- file `.env` dan password/token apa pun
- `web/akun.json` (isinya hash password akun terdaftar)
- folder `__pycache__` dan `.venv`

semuanya sudah masuk `.gitignore`, jadi jangan dipaksa add.
