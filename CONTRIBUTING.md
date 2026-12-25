# aturan kerja kelompok di repo ini

biar rapi dan tidak saling menimpa, kita pakai branch per tugas.
branch bukan tempat menyimpan bagian project selamanya, branch
cuma tempat mengerjakan satu tugas sampai selesai.

## branch

- `main` isinya versi final yang sudah digabung. jangan push
  langsung ke `main`.
- mau mengerjakan sesuatu, bikin branch baru dari `main` terbaru:

  | tugas | contoh nama branch |
  | --- | --- |
  | backend / API / hosting | `feat/backend-api` |
  | tampilan web | `feat/frontend-web` |
  | algoritma / model | `feat/model-ml` |
  | laporan / dokumentasi | `docs/laporan` |
  | perbaikan bug | `fix/login-user` |

- satu branch buat satu tugas. kalau tugasnya selesai dan sudah
  di-merge, branch-nya dihapus. tugas berikutnya bikin branch
  baru lagi dari `main` terbaru.
- branch tidak dibuat duluan kalau belum ada yang mengerjakan,
  supaya tidak ada branch kosong yang ketinggalan versi.

## alur kerja

```bash
git checkout main
git pull
git checkout -b feat/backend-api

# kerjakan, lalu:
git add .
git commit -m "jelaskan perubahanmu dengan singkat"
git push -u origin feat/backend-api
```

setelah push, buka GitHub lalu buat **Pull Request** dari
branch-mu ke `main`. minta satu teman kelompok memeriksa,
kalau sudah oke baru di-merge.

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
