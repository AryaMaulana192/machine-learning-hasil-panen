"""Tes fungsi prediksi aplikasi web."""

import json
import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "web"))

import app as aplikasi
from app import (
    AKUN,
    FILE_AKUN,
    autentikasi,
    baca_sesi,
    buat_sesi,
    daftar_akun,
    konfigurasi_server,
    prediksi,
    ringkasan_admin,
)

CONTOH_RATA_RATA = {
    "curah_hujan_mm": 156.7,
    "suhu_rata_rata_c": 27.4,
    "kelembapan_persen": 65.7,
    "ph_tanah": 6.24,
    "pupuk_kg_per_ha": 101,
    "luas_lahan_ha": 2.55,
    "umur_tanam_hari": 100,
    "intensitas_matahari_jam": 6.23,
}


class TestWeb(unittest.TestCase):
    def test_prediksi_rata_rata(self):
        hasil = prediksi(CONTOH_RATA_RATA)
        self.assertIn(hasil["kategori"], ["Rendah", "Sedang", "Tinggi"])
        self.assertGreater(hasil["perkiraan_ton"], 0)
        self.assertAlmostEqual(sum(hasil["peluang"].values()), 100.0, delta=0.1)
        self.assertIn(hasil["cluster"], [0, 1, 2])
        self.assertEqual(hasil["peringatan"], [])

    def test_lahan_luas_hasil_tinggi(self):
        data = dict(CONTOH_RATA_RATA, luas_lahan_ha=4.8)
        hasil = prediksi(data)
        self.assertEqual(hasil["kategori"], "Tinggi")
        self.assertGreater(hasil["perkiraan_ton"], 30)

    def test_lahan_sempit_hasil_rendah(self):
        data = dict(CONTOH_RATA_RATA, luas_lahan_ha=0.5)
        hasil = prediksi(data)
        self.assertEqual(hasil["kategori"], "Rendah")
        self.assertLess(hasil["perkiraan_ton"], 15)

    def test_login_admin_dan_user(self):
        self.assertEqual(autentikasi("admin", "admin123"), "admin")
        self.assertEqual(autentikasi("user", "user123"), "user")
        self.assertIsNone(autentikasi("admin", "salah"))
        self.assertIsNone(autentikasi("tidak-ada", "admin123"))

    def test_daftar_akun_baru(self):
        berhasil, _ = daftar_akun("petani_uji", "rahasia123")
        self.assertTrue(berhasil)
        self.assertEqual(autentikasi("petani_uji", "rahasia123"), "user")
        # username yang sama tidak bisa didaftarkan dua kali
        berhasil, pesan = daftar_akun("petani_uji", "rahasia123")
        self.assertFalse(berhasil)
        self.assertIn("sudah dipakai", pesan)
        # password terlalu pendek ditolak
        berhasil, _ = daftar_akun("petani_lain", "123")
        self.assertFalse(berhasil)
        AKUN.pop("petani_uji", None)
        # bersihkan file akun yang dibuat selama tes
        if os.path.exists(FILE_AKUN):
            os.remove(FILE_AKUN)

    def test_konfigurasi_server_buat_hosting(self):
        # tanpa environment variable: siap hosting di port 8000
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(konfigurasi_server(), ("0.0.0.0", 8000))
        # platform hosting biasanya mengisi PORT sendiri
        with patch.dict(os.environ, {"HOST": "127.0.0.1", "PORT": "9000"}):
            self.assertEqual(konfigurasi_server(), ("127.0.0.1", 9000))

    def test_sesi_bertanda_tangan_buat_vercel(self):
        token = buat_sesi("dika123", "user")
        self.assertEqual(
            baca_sesi(token), {"username": "dika123", "peran": "user"}
        )
        # token yang diubah isinya harus ditolak
        payload, tanda_tangan = token.rsplit(".", 1)
        self.assertIsNone(baca_sesi(payload + "x." + tanda_tangan))
        self.assertIsNone(baca_sesi("token-ngawur"))

    def test_konfigurasi_vercel(self):
        folder = os.path.join(os.path.dirname(__file__), "..")
        with open(os.path.join(folder, "vercel.json"), encoding="utf-8") as f:
            konfigurasi = json.load(f)
        self.assertIn("api/index.py", konfigurasi["functions"])
        self.assertEqual(
            konfigurasi["rewrites"][0]["destination"], "/api/index.py"
        )
        self.assertTrue(os.path.exists(os.path.join(folder, "api", "index.py")))

    def test_ringkasan_admin(self):
        ringkasan = ringkasan_admin()
        self.assertEqual(ringkasan["jumlah_data"], 300)
        self.assertEqual(len(ringkasan["klasifikasi"]), 3)
        self.assertEqual(len(ringkasan["regresi"]), 3)
        self.assertEqual(len(ringkasan["profil_cluster"]), 3)

    def test_peringatan_di_luar_rentang(self):
        data = dict(CONTOH_RATA_RATA, curah_hujan_mm=500)
        hasil = prediksi(data)
        self.assertTrue(any("curah_hujan_mm" in p for p in hasil["peringatan"]))


if __name__ == "__main__":
    unittest.main()


class DatabasePalsu:
    """Database bohongan buat memastikan app memakai MySQL kalau aktif."""

    def __init__(self):
        self.pengguna = {}
        self.prediksi_tersimpan = []

    def ambil_pengguna(self, username):
        return self.pengguna.get(username)

    def buat_pengguna(self, username, salt, hash_password, peran="user"):
        from database import UsernameSudahDipakai

        if username in self.pengguna:
            raise UsernameSudahDipakai(username)
        self.pengguna[username] = {
            "id": len(self.pengguna) + 1,
            "username": username,
            "salt": salt,
            "hash": hash_password,
            "peran": peran,
        }
        return self.pengguna[username]["id"]

    def simpan_prediksi(self, username, data, hasil):
        self.prediksi_tersimpan.append((username, data, hasil))
        return len(self.prediksi_tersimpan)

    def ringkasan(self):
        return {
            "mode": "supabase",
            "jumlah_pengguna": len(self.pengguna),
            "jumlah_prediksi": len(self.prediksi_tersimpan),
            "pengguna_terdaftar": [
                {"username": nama, "peran": data["peran"]}
                for nama, data in self.pengguna.items()
            ],
            "riwayat_terbaru": [],
        }


class TestWebDenganDatabase(unittest.TestCase):
    def setUp(self):
        self.database_asli = aplikasi.DATABASE
        aplikasi.DATABASE = DatabasePalsu()

    def tearDown(self):
        aplikasi.DATABASE = self.database_asli

    def test_daftar_dan_login_lewat_database(self):
        berhasil, _ = daftar_akun("petani_db", "rahasia123")
        self.assertTrue(berhasil)
        self.assertEqual(autentikasi("petani_db", "rahasia123"), "user")
        self.assertIsNone(autentikasi("petani_db", "salah"))
        berhasil, pesan = daftar_akun("petani_db", "rahasia123")
        self.assertFalse(berhasil)
        self.assertIn("sudah dipakai", pesan)

    def test_ringkasan_admin_memuat_status_database(self):
        ringkasan = ringkasan_admin()
        self.assertEqual(ringkasan["database"]["mode"], "supabase")
        self.assertIn("pengguna_terdaftar", ringkasan["database"])
