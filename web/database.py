"""Penyimpanan MySQL untuk akun dan riwayat prediksi.

Database dipakai hanya kalau environment variable DB_HOST,
DB_DATABASE, dan DB_USERNAME diisi. Kalau tidak diisi, aplikasi
tetap jalan dengan akun demo dan file akun.json seperti semula,
jadi demo di laptop tidak wajib menyalakan MySQL.

Di desktop, MySQL-nya bisa dari Laragon. Di hosting, pakai
database MySQL online seperti TiDB Cloud. Password database
tidak pernah ditulis di kode, selalu dari environment variable
atau file .env lokal yang tidak ikut ke GitHub.
"""

import os
from decimal import Decimal


class UsernameSudahDipakai(Exception):
    """Username sudah ada di tabel users."""


SCHEMA = [
    """
    CREATE TABLE IF NOT EXISTS users (
        id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
        username VARCHAR(30) NOT NULL UNIQUE,
        password_hash BINARY(32) NOT NULL,
        salt BINARY(16) NOT NULL,
        peran ENUM('user', 'admin') NOT NULL DEFAULT 'user',
        created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,
    """
    CREATE TABLE IF NOT EXISTS predictions (
        id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
        user_id BIGINT UNSIGNED NULL,
        username VARCHAR(30) NOT NULL,
        curah_hujan_mm DECIMAL(12, 4) NOT NULL,
        suhu_rata_rata_c DECIMAL(12, 4) NOT NULL,
        kelembapan_persen DECIMAL(12, 4) NOT NULL,
        ph_tanah DECIMAL(12, 4) NOT NULL,
        pupuk_kg_per_ha DECIMAL(12, 4) NOT NULL,
        luas_lahan_ha DECIMAL(12, 4) NOT NULL,
        umur_tanam_hari DECIMAL(12, 4) NOT NULL,
        intensitas_matahari_jam DECIMAL(12, 4) NOT NULL,
        kategori VARCHAR(20) NOT NULL,
        peluang_rendah DECIMAL(6, 2) NOT NULL,
        peluang_sedang DECIMAL(6, 2) NOT NULL,
        peluang_tinggi DECIMAL(6, 2) NOT NULL,
        perkiraan_ton DECIMAL(12, 2) NOT NULL,
        cluster_id INT NOT NULL,
        nama_cluster VARCHAR(100) NOT NULL,
        created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
        INDEX idx_predictions_user_id (user_id),
        INDEX idx_predictions_created_at (created_at),
        CONSTRAINT fk_predictions_user
            FOREIGN KEY (user_id) REFERENCES users(id)
            ON DELETE SET NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,
]

FITUR_PREDIKSI = [
    "curah_hujan_mm",
    "suhu_rata_rata_c",
    "kelembapan_persen",
    "ph_tanah",
    "pupuk_kg_per_ha",
    "luas_lahan_ha",
    "umur_tanam_hari",
    "intensitas_matahari_jam",
]


def muat_file_env(path):
    """Baca file .env sederhana tanpa menimpa environment yang ada."""
    try:
        with open(path, encoding="utf-8") as f:
            baris_baris = f.readlines()
    except OSError:
        return
    for baris in baris_baris:
        baris = baris.strip()
        if not baris or baris.startswith("#") or "=" not in baris:
            continue
        kunci, nilai = baris.split("=", 1)
        kunci = kunci.strip()
        nilai = nilai.strip().strip('"').strip("'")
        if kunci and kunci not in os.environ:
            os.environ[kunci] = nilai


def konfigurasi_database(env=None):
    """Konfigurasi MySQL dari environment, atau None kalau belum diisi."""
    env = os.environ if env is None else env
    host = env.get("DB_HOST", "").strip()
    database = env.get("DB_DATABASE", "").strip()
    username = env.get("DB_USERNAME", "").strip()
    if not (host and database and username):
        return None
    return {
        "host": host,
        "port": int(env.get("DB_PORT", "3306")),
        "database": database,
        "username": username,
        "password": env.get("DB_PASSWORD", ""),
        "ssl": env.get("DB_SSL", "0").strip().lower() in ("1", "true", "yes"),
    }


def _nilai_json(nilai):
    if isinstance(nilai, Decimal):
        return float(nilai)
    if hasattr(nilai, "isoformat"):
        return nilai.isoformat(sep=" ")
    return nilai


class DatabaseMySQL:
    """Akses tabel users dan predictions.

    pabrik_koneksi bisa diganti saat tes, jadi logika SQL bisa
    diuji tanpa server MySQL beneran.
    """

    def __init__(self, konfigurasi, pabrik_koneksi=None):
        self.konfigurasi = konfigurasi
        self._pabrik_koneksi = pabrik_koneksi or self._koneksi_pymysql

    def _koneksi_pymysql(self):
        import pymysql
        from pymysql.cursors import DictCursor

        argumen = {
            "host": self.konfigurasi["host"],
            "port": self.konfigurasi["port"],
            "user": self.konfigurasi["username"],
            "password": self.konfigurasi["password"],
            "database": self.konfigurasi["database"],
            "charset": "utf8mb4",
            "cursorclass": DictCursor,
            "autocommit": False,
            "connect_timeout": 10,
        }
        if self.konfigurasi.get("ssl"):
            # TiDB Cloud mewajibkan koneksi TLS.
            import ssl

            argumen["ssl"] = ssl.create_default_context()
        return pymysql.connect(**argumen)

    def _jalankan(self, sql, parameter=None, ambil="none"):
        koneksi = self._pabrik_koneksi()
        try:
            with koneksi.cursor() as kursor:
                kursor.execute(sql, parameter or ())
                if ambil == "one":
                    hasil = kursor.fetchone()
                elif ambil == "all":
                    hasil = kursor.fetchall()
                elif ambil == "id":
                    hasil = kursor.lastrowid
                else:
                    hasil = None
            koneksi.commit()
            return hasil
        except Exception:
            koneksi.rollback()
            raise
        finally:
            koneksi.close()

    def siapkan_tabel(self):
        for sql in SCHEMA:
            self._jalankan(sql)

    def ambil_pengguna(self, username):
        baris = self._jalankan(
            "SELECT id, username, password_hash, salt, peran "
            "FROM users WHERE username = %s",
            (username,),
            ambil="one",
        )
        if not baris:
            return None
        return {
            "id": baris["id"],
            "username": baris["username"],
            "hash": bytes(baris["password_hash"]),
            "salt": bytes(baris["salt"]),
            "peran": baris["peran"],
        }

    def buat_pengguna(self, username, salt, hash_password, peran="user"):
        try:
            return self._jalankan(
                "INSERT INTO users (username, password_hash, salt, peran) "
                "VALUES (%s, %s, %s, %s)",
                (username, hash_password, salt, peran),
                ambil="id",
            )
        except Exception as e:
            # 1062 = duplicate entry di MySQL/TiDB.
            if e.args and e.args[0] == 1062:
                raise UsernameSudahDipakai(username) from e
            raise

    def simpan_prediksi(self, username, data, hasil):
        pengguna = self.ambil_pengguna(username)
        peluang = hasil.get("peluang", {})
        kolom = ", ".join(
            ["user_id", "username"]
            + FITUR_PREDIKSI
            + [
                "kategori",
                "peluang_rendah",
                "peluang_sedang",
                "peluang_tinggi",
                "perkiraan_ton",
                "cluster_id",
                "nama_cluster",
            ]
        )
        penanda = ", ".join(["%s"] * (2 + len(FITUR_PREDIKSI) + 7))
        parameter = (
            [pengguna["id"] if pengguna else None, username]
            + [float(data[fitur]) for fitur in FITUR_PREDIKSI]
            + [
                hasil["kategori"],
                float(peluang.get("Rendah", 0)),
                float(peluang.get("Sedang", 0)),
                float(peluang.get("Tinggi", 0)),
                float(hasil["perkiraan_ton"]),
                int(hasil["cluster"]),
                hasil["nama_cluster"],
            ]
        )
        return self._jalankan(
            f"INSERT INTO predictions ({kolom}) VALUES ({penanda})",
            tuple(parameter),
            ambil="id",
        )

    def riwayat_prediksi(self, batas=20):
        baris_baris = self._jalankan(
            "SELECT id, username, kategori, perkiraan_ton, cluster_id, "
            "nama_cluster, created_at FROM predictions "
            "ORDER BY created_at DESC, id DESC LIMIT %s",
            (int(batas),),
            ambil="all",
        )
        return [
            {kunci: _nilai_json(nilai) for kunci, nilai in baris.items()}
            for baris in baris_baris
        ]

    def ringkasan(self):
        pengguna = self._jalankan(
            "SELECT COUNT(*) AS jumlah FROM users", ambil="one"
        )
        prediksi = self._jalankan(
            "SELECT COUNT(*) AS jumlah FROM predictions", ambil="one"
        )
        return {
            "mode": "mysql",
            "jumlah_pengguna": int(pengguna["jumlah"]),
            "jumlah_prediksi": int(prediksi["jumlah"]),
            "riwayat_terbaru": self.riwayat_prediksi(20),
        }


def buat_database_dari_env(env=None):
    konfigurasi = konfigurasi_database(env)
    if konfigurasi is None:
        return None
    return DatabaseMySQL(konfigurasi)
