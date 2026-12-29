"""Tes lapisan database Supabase/MySQL tanpa server beneran.

Koneksinya diganti objek palsu yang mencatat SQL dan parameter,
jadi yang diuji adalah query dan pemetaan datanya.
"""

import os
import sys
import unittest
from datetime import datetime
from decimal import Decimal

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "web"))

from database import (
    DatabaseMySQL,
    DatabaseSupabase,
    UsernameSudahDipakai,
    buat_database_dari_env,
    konfigurasi_database,
    konfigurasi_supabase,
)


class KursorPalsu:
    def __init__(self, koneksi):
        self.koneksi = koneksi
        self.lastrowid = 7

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def execute(self, sql, parameter=()):
        self.koneksi.catatan.append((sql, parameter))
        if self.koneksi.gagal_duplikat and "INSERT INTO users" in sql:
            if getattr(self.koneksi, "duplikat_postgres", False):
                error = Exception("duplicate key value")
                error.sqlstate = "23505"
                raise error
            raise Exception(1062, "Duplicate entry")

    def fetchone(self):
        return self.koneksi.hasil_one

    def fetchall(self):
        return self.koneksi.hasil_all


class KoneksiPalsu:
    def __init__(
        self,
        hasil_one=None,
        hasil_all=None,
        gagal_duplikat=False,
        duplikat_postgres=False,
    ):
        self.catatan = []
        self.hasil_one = hasil_one
        self.hasil_all = hasil_all or []
        self.gagal_duplikat = gagal_duplikat
        self.duplikat_postgres = duplikat_postgres
        self.commit_dipanggil = False
        self.rollback_dipanggil = False

    def cursor(self):
        return KursorPalsu(self)

    def commit(self):
        self.commit_dipanggil = True

    def rollback(self):
        self.rollback_dipanggil = True

    def close(self):
        pass


def buat_db(koneksi):
    return DatabaseMySQL({}, pabrik_koneksi=lambda: koneksi)


class TestDatabase(unittest.TestCase):
    def test_konfigurasi_kosong_berarti_tidak_pakai_database(self):
        self.assertIsNone(konfigurasi_database({}))
        self.assertIsNone(konfigurasi_database({"DB_HOST": "localhost"}))

    def test_konfigurasi_dari_environment(self):
        konfigurasi = konfigurasi_database(
            {
                "DB_HOST": "localhost",
                "DB_PORT": "3306",
                "DB_DATABASE": "machine_learning_hasil_panen",
                "DB_USERNAME": "root",
                "DB_PASSWORD": "rahasia",
                "DB_SSL": "1",
            }
        )
        self.assertEqual(konfigurasi["database"], "machine_learning_hasil_panen")
        self.assertEqual(konfigurasi["port"], 3306)
        self.assertTrue(konfigurasi["ssl"])

    def test_siapkan_tabel_membuat_users_dan_predictions(self):
        koneksi = KoneksiPalsu()
        buat_db(koneksi).siapkan_tabel()
        sql_semua = " ".join(sql for sql, _ in koneksi.catatan)
        self.assertIn("CREATE TABLE IF NOT EXISTS users", sql_semua)
        self.assertIn("CREATE TABLE IF NOT EXISTS predictions", sql_semua)

    def test_buat_pengguna_dan_username_duplikat(self):
        koneksi = KoneksiPalsu()
        db = buat_db(koneksi)
        id_baru = db.buat_pengguna("petani", b"s" * 16, b"h" * 32)
        self.assertEqual(id_baru, 7)
        sql, parameter = koneksi.catatan[0]
        self.assertIn("INSERT INTO users", sql)
        self.assertEqual(parameter[0], "petani")

        db_duplikat = buat_db(KoneksiPalsu(gagal_duplikat=True))
        with self.assertRaises(UsernameSudahDipakai):
            db_duplikat.buat_pengguna("petani", b"s" * 16, b"h" * 32)

    def test_simpan_prediksi_memakai_id_pengguna(self):
        koneksi = KoneksiPalsu(
            hasil_one={
                "id": 3,
                "username": "petani",
                "password_hash": b"h" * 32,
                "salt": b"s" * 16,
                "peran": "user",
            }
        )
        data = {
            "curah_hujan_mm": 156.7,
            "suhu_rata_rata_c": 27.4,
            "kelembapan_persen": 65.7,
            "ph_tanah": 6.24,
            "pupuk_kg_per_ha": 101,
            "luas_lahan_ha": 2.55,
            "umur_tanam_hari": 100,
            "intensitas_matahari_jam": 6.23,
        }
        hasil = {
            "kategori": "Sedang",
            "peluang": {"Rendah": 1.0, "Sedang": 94.94, "Tinggi": 4.06},
            "perkiraan_ton": 27.94,
            "cluster": 1,
            "nama_cluster": "Sejuk dan lembap, matahari tinggi",
        }
        buat_db(koneksi).simpan_prediksi("petani", data, hasil)
        sql, parameter = koneksi.catatan[-1]
        self.assertIn("INSERT INTO predictions", sql)
        self.assertEqual(parameter[0], 3)
        self.assertEqual(parameter[1], "petani")
        self.assertIn("Sedang", parameter)
        self.assertIn(27.94, parameter)

    def test_riwayat_prediksi_siap_jadi_json(self):
        koneksi = KoneksiPalsu(
            hasil_all=[
                {
                    "id": 1,
                    "user_id": 3,
                    "username": "petani",
                    "curah_hujan_mm": Decimal("156.7"),
                    "luas_lahan_ha": Decimal("2.55"),
                    "kategori": "Sedang",
                    "perkiraan_ton": Decimal("27.94"),
                    "cluster_id": 1,
                    "nama_cluster": "Sejuk",
                    "created_at": datetime(2026, 12, 25, 22, 30, 0),
                }
            ]
        )
        riwayat = buat_db(koneksi).riwayat_prediksi()
        self.assertEqual(riwayat[0]["curah_hujan_mm"], 156.7)
        self.assertEqual(riwayat[0]["luas_lahan_ha"], 2.55)
        self.assertEqual(riwayat[0]["perkiraan_ton"], 27.94)
        self.assertEqual(riwayat[0]["created_at"], "2026-12-25 22:30:00")

    def test_konfigurasi_supabase_mengurai_host_pooler(self):
        konfigurasi = konfigurasi_supabase(
            {
                "DATABASE_URL": (
                    "postgresql://postgres.abc:p%40ss%23word@"
                    "aws-0-ap-southeast-1.pooler.supabase.com:6543/postgres"
                )
            }
        )
        self.assertEqual(
            konfigurasi["host"], "aws-0-ap-southeast-1.pooler.supabase.com"
        )
        self.assertEqual(konfigurasi["port"], 6543)
        self.assertEqual(konfigurasi["user"], "postgres.abc")
        self.assertEqual(konfigurasi["password"], "p@ss#word")
        self.assertEqual(konfigurasi["sslmode"], "require")

    def test_konfigurasi_supabase_tanpa_host_ditolak(self):
        with self.assertRaises(ValueError):
            konfigurasi_supabase({"DATABASE_URL": "postgresql:///postgres"})

    def test_konfigurasi_supabase_dan_prioritas_database_url(self):
        self.assertIsNone(konfigurasi_supabase({}))
        with self.assertRaises(ValueError):
            konfigurasi_supabase({"DATABASE_URL": "https://contoh.supabase.co"})
        db = buat_database_dari_env(
            {
                "DATABASE_URL": "postgresql://postgres.abc:rahasia@aws-0-ap-southeast-1.pooler.supabase.com:6543/postgres",
                "DB_HOST": "localhost",
                "DB_DATABASE": "machine_learning_hasil_panen",
                "DB_USERNAME": "root",
            }
        )
        self.assertIsInstance(db, DatabaseSupabase)
        self.assertEqual(db.mode, "supabase")
        hasil = konfigurasi_supabase(
            {"DATABASE_URL": "DATABASE_URL=postgresql://postgres.abc:rahasia@aws-0-ap-southeast-1.pooler.supabase.com:6543/postgres"}
        )
        self.assertEqual(hasil["url"], "postgresql://postgres.abc:rahasia@aws-0-ap-southeast-1.pooler.supabase.com:6543/postgres")
        self.assertEqual(hasil["host"], "aws-0-ap-southeast-1.pooler.supabase.com")

    def test_supabase_insert_returning_id_dan_duplikat(self):
        koneksi = KoneksiPalsu(hasil_one={"id": 11})
        db = DatabaseSupabase({"url": "postgresql://x"}, pabrik_koneksi=lambda: koneksi)
        self.assertEqual(db.buat_pengguna("petani", b"s" * 16, b"h" * 32), 11)
        self.assertIn("RETURNING id", koneksi.catatan[0][0])

        koneksi_duplikat = KoneksiPalsu(
            gagal_duplikat=True, duplikat_postgres=True
        )
        db_duplikat = DatabaseSupabase(
            {"url": "postgresql://x"}, pabrik_koneksi=lambda: koneksi_duplikat
        )
        with self.assertRaises(UsernameSudahDipakai):
            db_duplikat.buat_pengguna("petani", b"s" * 16, b"h" * 32)

    def test_daftar_pengguna_admin_tanpa_hash(self):
        koneksi = KoneksiPalsu(
            hasil_all=[
                {
                    "id": 1,
                    "username": "petani",
                    "peran": "user",
                    "created_at": datetime(2026, 12, 28, 19, 30, 0),
                    "jumlah_prediksi": 2,
                    "prediksi_terakhir": datetime(2026, 12, 28, 19, 35, 0),
                }
            ]
        )
        daftar = buat_db(koneksi).daftar_pengguna()
        self.assertEqual(daftar[0]["username"], "petani")
        self.assertEqual(daftar[0]["jumlah_prediksi"], 2)
        self.assertNotIn("password_hash", daftar[0])
        self.assertNotIn("salt", daftar[0])
        self.assertIn("LEFT JOIN predictions", koneksi.catatan[0][0])


if __name__ == "__main__":
    unittest.main()
