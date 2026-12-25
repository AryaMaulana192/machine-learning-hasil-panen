"""Tes fungsi prediksi aplikasi web."""

import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "web"))

from app import (
    AKUN,
    FILE_AKUN,
    autentikasi,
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
