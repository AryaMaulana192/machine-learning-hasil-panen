"""Aplikasi web prediksi hasil panen.

Model yang dipakai adalah model paling optimal dari hasil
perbandingan di folder experiments/:
- Gaussian Naive Bayes untuk kategori hasil panen
  (Rendah / Sedang / Tinggi), akurasi 88,98%.
- Polynomial Regression degree 2 untuk perkiraan hasil panen
  dalam ton, MAE 1,995 ton.
- K-Means k=3 untuk menunjukkan kelompok kondisi lahan yang
  paling mirip dengan data yang dimasukkan.

Servernya pakai http.server bawaan Python, jadi tidak perlu
install Flask atau library lain. Cara menjalankan:

    python web/app.py

lalu buka http://127.0.0.1:8000 di browser.
"""

import csv
import json
import math
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src import GaussianNaiveBayes, KMeans, PolynomialRegression

FOLDER_WEB = os.path.dirname(os.path.abspath(__file__))
PATH_DATA = os.path.join(FOLDER_WEB, "..", "data", "dataset_hasil_panen.csv")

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
    return {
        "klasifikasi": model_klasifikasi,
        "regresi": model_regresi,
        "cluster": model_cluster,
        "cluster_rata_rata": rata_rata,
        "cluster_simpangan": simpangan,
        "rentang_fitur": rentang_fitur,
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

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._kirim_file("index.html", "text/html; charset=utf-8")
        elif self.path == "/style.css":
            self._kirim_file("style.css", "text/css; charset=utf-8")
        elif self.path == "/script.js":
            self._kirim_file("script.js", "application/javascript; charset=utf-8")
        else:
            self._kirim_json({"error": "halaman tidak ditemukan"}, status=404)

    def do_POST(self):
        if self.path != "/api/predict":
            self._kirim_json({"error": "halaman tidak ditemukan"}, status=404)
            return
        panjang = int(self.headers.get("Content-Length", 0))
        try:
            data = json.loads(self.rfile.read(panjang) or b"{}")
            hasil = prediksi({fitur: float(data[fitur]) for fitur in FITUR})
        except (KeyError, TypeError, ValueError) as e:
            self._kirim_json({"error": f"isian tidak valid: {e}"}, status=400)
            return
        self._kirim_json(hasil)

    def log_message(self, format, *args):
        pass  # terminal dibiarkan bersih


def main():
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer(("127.0.0.1", port), PenanganWeb)
    print(f"model dilatih dari {MODEL['jumlah_data']} data hasil panen")
    print(f"aplikasi jalan di http://127.0.0.1:{port}  (Ctrl+C untuk berhenti)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nberhenti")


if __name__ == "__main__":
    main()
