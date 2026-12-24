"""Tes fungsi prediksi aplikasi web."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "web"))

from app import prediksi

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

    def test_peringatan_di_luar_rentang(self):
        data = dict(CONTOH_RATA_RATA, curah_hujan_mm=500)
        hasil = prediksi(data)
        self.assertTrue(any("curah_hujan_mm" in p for p in hasil["peringatan"]))


if __name__ == "__main__":
    unittest.main()
