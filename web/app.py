"""Aplikasi web prediksi hasil panen.

Model yang dipakai adalah model paling optimal dari hasil
perbandingan di folder experiments/:
- Gaussian Naive Bayes untuk kategori hasil panen
  (Rendah / Sedang / Tinggi), akurasi 88,98%.
- Polynomial Regression degree 2 untuk perkiraan hasil panen
  dalam ton, MAE 1,995 ton.
- K-Means k=3 untuk menunjukkan kelompok kondisi lahan yang
  paling mirip dengan data yang dimasukkan.

Aplikasinya punya dua peran login:
- user: hanya bisa memakai halaman prediksi.
- admin: bisa prediksi dan membuka halaman admin yang berisi
  ringkasan dataset dan hasil perbandingan algoritma.
Akun admin dan user bawaan hanya untuk pengembangan lokal.
Di hosting publik, kata sandinya wajib diganti lewat environment
variable ADMIN_PASSWORD dan USER_PASSWORD.

Servernya pakai http.server bawaan Python, jadi tidak perlu
install Flask. Akun dan riwayat prediksi disimpan di Supabase
kalau DATABASE_URL diisi, atau di MySQL kalau DB_HOST,
DB_DATABASE, dan DB_USERNAME diisi (lihat .env.example dan
docs/database.md). Kalau tidak diisi, akun terdaftar disimpan
di file lokal web/akun.json seperti semula.
Cara menjalankan:

    python web/app.py

lalu buka http://127.0.0.1:8000 di browser.

Buat hosting, server membaca HOST dan PORT dari environment
variable. Nilai bawaannya HOST=0.0.0.0 dan PORT=8000, jadi
platform hosting tinggal menjalankan perintah yang sama.
Di Vercel, api/index.py memakai handler yang sama sebagai
serverless function dan sesi login memakai cookie bertanda
tangan agar tetap stabil di banyak device/instance.
"""

import base64
import csv
import hashlib
import hmac
import json
import math
import os
import re
import secrets
import sys
import time
from http import cookies
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src import GaussianNaiveBayes, KMeans, PolynomialRegression

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from database import UsernameSudahDipakai, buat_database_dari_env, muat_file_env

FOLDER_WEB = os.path.dirname(os.path.abspath(__file__))
PATH_DATA = os.path.join(FOLDER_WEB, "..", "data", "dataset_hasil_panen.csv")

# .env lokal (desktop) dibaca kalau ada. Di hosting, environment
# variable diisi dari dashboard, file .env tidak ikut ke GitHub.
muat_file_env(os.path.join(FOLDER_WEB, "..", ".env"))
DATABASE = buat_database_dari_env()

# Di Vercel aplikasi terbuka untuk publik dan berjalan sebagai
# serverless function. Jangan sampai memakai password demo atau
# sesi tanpa kunci rahasia yang stabil antar-instance.
if os.environ.get("VERCEL"):
    _env_wajib = [
        nama
        for nama in (
            "DATABASE_URL",
            "ADMIN_PASSWORD",
            "USER_PASSWORD",
            "SESSION_SECRET",
        )
        if not os.environ.get(nama)
    ]
    if _env_wajib:
        raise RuntimeError(
            "Environment variable Vercel belum lengkap: "
            + ", ".join(_env_wajib)
        )

FITUR = [
    "curah_hujan_mm",
    "suhu_rata_rata_c",
    "kelembapan_persen",
    "ph_tanah",
    "pupuk_kg_per_ha",
    "luas_lahan_ha",
    "umur_tanam_hari",
    "intensitas_matahari_jam",
]
# fitur kondisi lahan untuk clustering, tanpa luas lahan
FITUR_CLUSTER = [fitur for fitur in FITUR if fitur != "luas_lahan_ha"]

# nama kelompok berdasarkan rata-rata tiap cluster di data latih
NAMA_CLUSTER = {
    0: "Panas dan kering, pupuk rendah",
    1: "Sejuk dan lembap, matahari tinggi",
    2: "Pupuk tinggi, umur tanam lama",
}


def _hash_password(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100_000)


def _buat_akun(password, peran):
    salt = secrets.token_bytes(16)
    return {"peran": peran, "salt": salt, "hash": _hash_password(password, salt)}


# Akun demo. Password disimpan sebagai hash, bukan teks biasa, dan
# bisa diganti lewat environment variable sebelum server dijalankan.
AKUN = {
    "admin": _buat_akun(os.environ.get("ADMIN_PASSWORD", "admin123"), "admin"),
    "user": _buat_akun(os.environ.get("USER_PASSWORD", "user123"), "user"),
}

# Akun hasil pendaftaran disimpan di file lokal ini (isinya hash
# password, bukan password asli). File ini tidak ikut ke GitHub,
# lihat .gitignore, jadi akun hanya ada di komputer yang menjalankan.
FILE_AKUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "akun.json")


def _muat_akun_tersimpan():
    try:
        with open(FILE_AKUN, encoding="utf-8") as f:
            tersimpan = json.load(f)
    except (OSError, ValueError):
        return
    for username, data in tersimpan.items():
        if username not in AKUN:
            AKUN[username] = {
                "peran": "user",
                "salt": bytes.fromhex(data["salt"]),
                "hash": bytes.fromhex(data["hash"]),
            }


def _simpan_akun_terdaftar():
    tersimpan = {
        username: {"salt": akun["salt"].hex(), "hash": akun["hash"].hex()}
        for username, akun in AKUN.items()
        if username not in ("admin", "user")
    }
    with open(FILE_AKUN, "w", encoding="utf-8") as f:
        json.dump(tersimpan, f, indent=2)


if DATABASE is None:
    _muat_akun_tersimpan()

# Sesi login stateless: isi cookie ditandatangani HMAC, jadi
# tidak perlu disimpan di memori server. Ini penting di Vercel
# karena request berikutnya bisa ditangani instance yang berbeda.
# SESSION_SECRET wajib stabil di hosting; di lokal, kunci acak
# per proses cukup dan sesi berakhir saat server dimulai ulang.
_KUNCI_SESI = os.environ.get("SESSION_SECRET", "").encode() or secrets.token_bytes(32)
_UMUR_SESI_DETIK = 7 * 24 * 60 * 60


def autentikasi(username, password):
    """Cek username dan password. Mengembalikan peran, atau None kalau salah.

    Akun demo admin/user dicek dari environment variable. Akun
    hasil pendaftaran dicek dari MySQL kalau database aktif,
    atau dari file akun.json kalau tidak.
    """
    akun = AKUN.get(username)
    if akun is None and DATABASE is not None:
        akun = DATABASE.ambil_pengguna(username)
    if akun is None:
        return None
    if hmac.compare_digest(_hash_password(password, akun["salt"]), akun["hash"]):
        return akun["peran"]
    return None


def daftar_akun(username, password):
    """Buat akun user baru. Mengembalikan (berhasil, pesan)."""
    username = username.strip()
    if not re.fullmatch(r"[A-Za-z0-9_.-]{3,30}", username):
        return False, "username harus 3-30 karakter: huruf, angka, titik, strip, atau garis bawah"
    if len(password) < 6:
        return False, "password minimal 6 karakter"
    if username in AKUN:
        return False, "username sudah dipakai, coba username lain"
    akun_baru = _buat_akun(password, "user")
    if DATABASE is not None:
        try:
            DATABASE.buat_pengguna(
                username, akun_baru["salt"], akun_baru["hash"], "user"
            )
        except UsernameSudahDipakai:
            return False, "username sudah dipakai, coba username lain"
    else:
        AKUN[username] = akun_baru
        try:
            _simpan_akun_terdaftar()
        except OSError:
            pass  # akun tetap bisa dipakai selama server berjalan
    return True, "akun berhasil dibuat"


def buat_sesi(username, peran):
    """Buat token sesi bertanda tangan untuk cookie login."""
    isi = {
        "username": username,
        "peran": peran,
        "exp": int(time.time()) + _UMUR_SESI_DETIK,
    }
    payload = base64.urlsafe_b64encode(
        json.dumps(isi, separators=(",", ":")).encode()
    ).decode().rstrip("=")
    tanda_tangan = hmac.new(
        _KUNCI_SESI, payload.encode(), hashlib.sha256
    ).hexdigest()
    return f"{payload}.{tanda_tangan}"


def baca_sesi(token):
    """Baca token sesi. Mengembalikan dict sesi atau None."""
    if not token or "." not in token:
        return None
    payload, tanda_tangan = token.rsplit(".", 1)
    tanda_tangan_benar = hmac.new(
        _KUNCI_SESI, payload.encode(), hashlib.sha256
    ).hexdigest()
    if not hmac.compare_digest(tanda_tangan, tanda_tangan_benar):
        return None
    try:
        isi = json.loads(
            base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4))
        )
    except (ValueError, TypeError):
        return None
    if not isinstance(isi, dict):
        return None
    if int(isi.get("exp", 0)) < int(time.time()):
        return None
    if not isi.get("username") or isi.get("peran") not in ("admin", "user"):
        return None
    return {"username": isi["username"], "peran": isi["peran"]}

def kategori_dari_ton(hasil_ton):
    if hasil_ton < 15:
        return "Rendah"
    if hasil_ton <= 30:
        return "Sedang"
    return "Tinggi"


def latih_model():
    """Latih ketiga model dari dataset, sekali saja saat server mulai."""
    with open(PATH_DATA, newline="") as f:
        baris = list(csv.DictReader(f))

    X = [[float(b[fitur]) for fitur in FITUR] for b in baris]
    y_ton = [float(b["hasil_panen_ton"]) for b in baris]
    y_kategori = [kategori_dari_ton(ton) for ton in y_ton]

    model_klasifikasi = GaussianNaiveBayes().fit(X, y_kategori)
    model_regresi = PolynomialRegression(degree=2).fit(X, y_ton)

    # clustering memakai fitur yang distandarisasi
    data_cluster = [[float(b[fitur]) for fitur in FITUR_CLUSTER] for b in baris]
    rata_rata = []
    simpangan = []
    for kolom in zip(*data_cluster):
        rata = sum(kolom) / len(kolom)
        varians = sum((nilai - rata) ** 2 for nilai in kolom) / len(kolom)
        rata_rata.append(rata)
        simpangan.append(math.sqrt(varians) or 1.0)
    data_standar = [
        [(nilai - rata) / sd for nilai, rata, sd in zip(baris_data, rata_rata, simpangan)]
        for baris_data in data_cluster
    ]
    model_cluster = KMeans(k=3).fit(data_standar)

    rentang_fitur = {
        fitur: (min(baris_data[i] for baris_data in X), max(baris_data[i] for baris_data in X))
        for i, fitur in enumerate(FITUR)
    }
    rata_rata_fitur = {
        fitur: round(sum(baris_data[i] for baris_data in X) / len(X), 2)
        for i, fitur in enumerate(FITUR)
    }
    profil_cluster = []
    for cluster in range(3):
        anggota = [i for i, label in enumerate(model_cluster.labels_) if label == cluster]
        profil_cluster.append(
            {
                "cluster": cluster,
                "nama": NAMA_CLUSTER.get(cluster, f"Cluster {cluster}"),
                "jumlah_data": len(anggota),
                "rata_rata_hasil_ton": round(
                    sum(y_ton[i] for i in anggota) / len(anggota), 2
                ),
            }
        )
    return {
        "klasifikasi": model_klasifikasi,
        "regresi": model_regresi,
        "cluster": model_cluster,
        "cluster_rata_rata": rata_rata,
        "cluster_simpangan": simpangan,
        "rentang_fitur": rentang_fitur,
        "rata_rata_fitur": rata_rata_fitur,
        "profil_cluster": profil_cluster,
        "jumlah_label": {
            label: y_kategori.count(label) for label in ["Rendah", "Sedang", "Tinggi"]
        },
        "rata_rata_hasil_ton": round(sum(y_ton) / len(y_ton), 2),
        "jumlah_data": len(baris),
    }


MODEL = latih_model()


def prediksi(data):
    """data: dict nama fitur -> angka. Mengembalikan dict hasil prediksi."""
    nilai = []
    for fitur in FITUR:
        if fitur not in data:
            raise ValueError(f"fitur {fitur} belum diisi")
        nilai.append(float(data[fitur]))

    # klasifikasi Naive Bayes, skor log diubah jadi peluang dengan softmax
    skor = MODEL["klasifikasi"].hitung_log_peluang(nilai)
    skor_terbesar = max(skor.values())
    eksponensial = {kelas: math.exp(s - skor_terbesar) for kelas, s in skor.items()}
    total = sum(eksponensial.values())
    peluang = {kelas: nilai_exp / total for kelas, nilai_exp in eksponensial.items()}
    kategori = max(peluang, key=peluang.get)

    # regresi Polynomial degree 2
    perkiraan_ton = max(0.0, MODEL["regresi"].predict_one(nilai))

    # cluster kondisi lahan terdekat
    nilai_cluster = [
        (data[fitur] - rata) / sd
        for fitur, rata, sd in zip(
            FITUR_CLUSTER, MODEL["cluster_rata_rata"], MODEL["cluster_simpangan"]
        )
    ]
    cluster = MODEL["cluster"].predict_one(nilai_cluster)

    # peringatan kalau ada isian di luar rentang data latih
    peringatan = []
    for fitur, nilai_fitur in zip(FITUR, nilai):
        minimum, maksimum = MODEL["rentang_fitur"][fitur]
        if nilai_fitur < minimum or nilai_fitur > maksimum:
            peringatan.append(
                f"{fitur} = {nilai_fitur:g} di luar rentang data latih "
                f"({minimum:g} sampai {maksimum:g}), hasil prediksi bisa kurang akurat"
            )

    return {
        "kategori": kategori,
        "peluang": {kelas: round(p * 100, 2) for kelas, p in peluang.items()},
        "perkiraan_ton": round(perkiraan_ton, 2),
        "kategori_dari_perkiraan": kategori_dari_ton(perkiraan_ton),
        "cluster": cluster,
        "nama_cluster": NAMA_CLUSTER.get(cluster, f"Cluster {cluster}"),
        "peringatan": peringatan,
    }


def ringkasan_admin():
    """Data untuk halaman admin: ringkasan dataset dan perbandingan model.

    Angka perbandingannya adalah hasil cross validation 5-fold dari
    script di folder experiments/, bukan dihitung ulang di sini.
    """
    return {
        "jumlah_data": MODEL["jumlah_data"],
        "jumlah_fitur": len(FITUR),
        "fitur": FITUR,
        "rata_rata_fitur": MODEL["rata_rata_fitur"],
        "jumlah_label": MODEL["jumlah_label"],
        "rata_rata_hasil_ton": MODEL["rata_rata_hasil_ton"],
        "klasifikasi": [
            {"algoritma": "Gaussian Naive Bayes", "akurasi": 88.98, "f1_macro": 0.8903, "dipakai": True},
            {"algoritma": "KNN (k=21)", "akurasi": 77.64, "f1_macro": 0.7720, "dipakai": False},
            {"algoritma": "Decision Tree (depth=4)", "akurasi": 88.32, "f1_macro": 0.8828, "dipakai": False},
        ],
        "regresi": [
            {"algoritma": "Linear Regression", "mae": 2.382, "rmse": 3.348, "r2": 0.9416, "dipakai": False},
            {"algoritma": "Polynomial Regression (degree=2)", "mae": 1.995, "rmse": 2.666, "r2": 0.9631, "dipakai": True},
            {"algoritma": "Ridge Regression (alpha=1)", "mae": 2.381, "rmse": 3.348, "r2": 0.9416, "dipakai": False},
        ],
        "clustering": [
            {"k": 2, "silhouette": 0.1095, "dipakai": False},
            {"k": 3, "silhouette": 0.1107, "dipakai": True},
            {"k": 4, "silhouette": 0.1106, "dipakai": False},
        ],
        "profil_cluster": MODEL["profil_cluster"],
        "database": ringkasan_database(),
    }


def ringkasan_database():
    """Status penyimpanan akun dan riwayat prediksi buat halaman admin."""
    if DATABASE is None:
        return {
            "mode": "file-lokal",
            "jumlah_pengguna": len(AKUN),
            "jumlah_prediksi": 0,
            "pengguna_terdaftar": [],
            "riwayat_terbaru": [],
        }
    try:
        return DATABASE.ringkasan()
    except Exception as e:
        return {
            "mode": getattr(DATABASE, "mode", "database"),
            "error": f"database tidak bisa dibaca: {e}",
            "jumlah_pengguna": 0,
            "jumlah_prediksi": 0,
            "pengguna_terdaftar": [],
            "riwayat_terbaru": [],
        }


class PenanganWeb(BaseHTTPRequestHandler):
    def _kirim_file(self, nama_file, tipe_konten):
        path = os.path.join(FOLDER_WEB, nama_file)
        with open(path, "rb") as f:
            isi = f.read()
        self.send_response(200)
        self.send_header("Content-Type", tipe_konten)
        self.send_header("Content-Length", str(len(isi)))
        self.end_headers()
        self.wfile.write(isi)

    def _kirim_json(self, data, status=200):
        isi = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(isi)))
        self.end_headers()
        self.wfile.write(isi)

    def _cookie_sesi(self, token, max_age=None):
        # Di hosting HTTPS, cookie sesi sekalian dikunci Secure.
        # Di lokal (http://127.0.0.1) Secure tidak dipakai supaya
        # login tetap jalan tanpa sertifikat.
        bagian = [f"sesi={token}", "HttpOnly", "Path=/", "SameSite=Lax"]
        if self.headers.get("X-Forwarded-Proto", "").lower() == "https":
            bagian.append("Secure")
        if max_age is not None:
            bagian.append(f"Max-Age={max_age}")
        return "; ".join(bagian)

    def _sesi_login(self):
        kue = cookies.SimpleCookie(self.headers.get("Cookie", ""))
        if "sesi" in kue:
            return baca_sesi(kue["sesi"].value)
        return None

    def _pengguna_login(self):
        """Username dari cookie sesi, atau None kalau belum login."""
        sesi = self._sesi_login()
        return sesi["username"] if sesi else None

    def _peran_login(self):
        sesi = self._sesi_login()
        return sesi["peran"] if sesi else None

    def _redirect(self, tujuan):
        self.send_response(302)
        self.send_header("Location", tujuan)
        self.end_headers()

    def do_GET(self):
        if self.path in ("/healthz", "/api/health"):
            # dicek platform hosting buat memastikan server hidup,
            # tidak perlu login dan tidak membuka data apa pun
            self._kirim_json({"status": "ok"})
        elif self.path in ("/", "/index.html"):
            if not self._pengguna_login():
                self._redirect("/login")
            else:
                self._kirim_file("index.html", "text/html; charset=utf-8")
        elif self.path == "/login":
            # /login khusus user
            if self._peran_login() == "admin":
                self._redirect("/admin")
            elif self._pengguna_login():
                self._redirect("/")
            else:
                self._kirim_file("login.html", "text/html; charset=utf-8")
        elif self.path == "/admin":
            # /admin khusus admin: belum login tampil form login admin,
            # sudah login sebagai admin tampil dashboard admin
            if self._peran_login() == "admin":
                self._kirim_file("admin.html", "text/html; charset=utf-8")
            elif self._pengguna_login():
                self._redirect("/")
            else:
                self._kirim_file("admin-login.html", "text/html; charset=utf-8")
        elif self.path == "/api/me":
            username = self._pengguna_login()
            if not username:
                self._kirim_json({"error": "belum login"}, status=401)
            else:
                self._kirim_json(
                    {"username": username, "peran": self._peran_login()}
                )
        elif self.path == "/api/admin/ringkasan":
            if self._peran_login() != "admin":
                self._kirim_json(
                    {"error": "hanya admin yang bisa melihat ringkasan"}, status=403
                )
            else:
                self._kirim_json(ringkasan_admin())
        elif self.path == "/style.css":
            self._kirim_file("style.css", "text/css; charset=utf-8")
        elif self.path == "/script.js":
            self._kirim_file("script.js", "application/javascript; charset=utf-8")
        elif self.path == "/admin.js":
            self._kirim_file("admin.js", "application/javascript; charset=utf-8")
        elif self.path in (
            "/assets/lahan-hijau.jpg",
            "/assets/panen-bawang.jpg",
            "/assets/login-lahan.jpg",
        ):
            self._kirim_file(self.path.lstrip("/"), "image/jpeg")
        else:
            self._kirim_json({"error": "halaman tidak ditemukan"}, status=404)

    def do_POST(self):
        panjang = int(self.headers.get("Content-Length", 0))
        try:
            data = json.loads(self.rfile.read(panjang) or b"{}")
        except (TypeError, ValueError):
            self._kirim_json({"error": "data tidak valid"}, status=400)
            return

        if self.path == "/api/login":
            username = str(data.get("username", ""))
            peran = autentikasi(username, str(data.get("password", "")))
            if peran is None:
                self._kirim_json(
                    {"error": "username atau password salah"}, status=401
                )
                return
            peran_diminta = str(data.get("peran", ""))
            if peran_diminta in ("admin", "user") and peran != peran_diminta:
                if peran_diminta == "admin":
                    pesan = "akun ini bukan admin, gunakan Login User"
                else:
                    pesan = "akun ini akun admin, gunakan Login Admin"
                self._kirim_json({"error": pesan}, status=403)
                return
            token = buat_sesi(username, peran)
            isi = json.dumps({"username": username, "peran": peran}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(isi)))
            self.send_header("Set-Cookie", self._cookie_sesi(token, max_age=_UMUR_SESI_DETIK))
            self.end_headers()
            self.wfile.write(isi)
        elif self.path == "/api/register":
            username = str(data.get("username", ""))
            berhasil, pesan = daftar_akun(username, str(data.get("password", "")))
            if not berhasil:
                status = 409 if "sudah dipakai" in pesan else 400
                self._kirim_json({"error": pesan}, status=status)
                return
            # setelah daftar, pengguna diarahkan login dulu (tidak
            # langsung masuk), sesuai alur halaman pertama
            self._kirim_json(
                {"username": username.strip(), "peran": "user", "pesan": pesan},
                status=201,
            )
        elif self.path == "/api/logout":
            # Sesi stateless dicabut dari sisi browser dengan
            # menghapus cookie-nya.
            isi = json.dumps({"ok": True}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(isi)))
            self.send_header("Set-Cookie", self._cookie_sesi("", max_age=0))
            self.end_headers()
            self.wfile.write(isi)
        elif self.path == "/api/predict":
            if not self._pengguna_login():
                self._kirim_json({"error": "login dulu"}, status=401)
                return
            isian = {}
            try:
                isian = {fitur: float(data[fitur]) for fitur in FITUR}
                hasil = prediksi(isian)
            except (KeyError, TypeError, ValueError) as e:
                self._kirim_json({"error": f"isian tidak valid: {e}"}, status=400)
                return
            if DATABASE is not None:
                try:
                    DATABASE.simpan_prediksi(self._pengguna_login(), isian, hasil)
                except Exception as e:
                    self._kirim_json(
                        {"error": f"prediksi berhasil tapi gagal disimpan ke database: {e}"},
                        status=500,
                    )
                    return
            self._kirim_json(hasil)
        else:
            self._kirim_json({"error": "halaman tidak ditemukan"}, status=404)

    def log_message(self, format, *args):
        pass  # terminal dibiarkan bersih


def konfigurasi_server():
    """Alamat dan port server dari environment variable.

    HOST bawaan 0.0.0.0 supaya bisa diakses dari luar container
    atau server hosting. Di laptop tetap dibuka lewat
    http://127.0.0.1:8000 seperti biasa. PORT biasanya diisi
    otomatis oleh platform hosting.
    """
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "8000"))
    return host, port


def main():
    if DATABASE is not None:
        DATABASE.siapkan_tabel()
        nama_database = "Supabase" if DATABASE.mode == "supabase" else "MySQL"
        print(
            f"database {nama_database} terhubung, "
            "tabel users dan predictions siap",
            flush=True,
        )
    else:
        print("database belum diisi, akun disimpan di file lokal", flush=True)
    host, port = konfigurasi_server()
    server = ThreadingHTTPServer((host, port), PenanganWeb)
    print(f"model dilatih dari {MODEL['jumlah_data']} data hasil panen", flush=True)
    print(f"server jalan di {host}:{port}  (Ctrl+C untuk berhenti)", flush=True)
    print(f"buka http://127.0.0.1:{port} di browser kalau jalan di laptop", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nberhenti")


if __name__ == "__main__":
    main()
