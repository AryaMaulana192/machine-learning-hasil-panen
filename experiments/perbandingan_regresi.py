"""Perbandingan 3 algoritma regresi untuk memprediksi hasil panen (ton).

Yang dibandingkan: Linear Regression, Polynomial Regression, dan
Ridge Regression. Penilaian pakai cross validation 5-fold, metriknya
MAE dan RMSE (makin kecil makin bagus) serta R2 (makin dekat 1 makin
bagus). Sekalian ada eksperimen parameter degree dan alpha.
"""

import csv
import os
import random
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src import PolynomialRegression, RidgeRegression

PATH_DATA = os.path.join(os.path.dirname(__file__), "..", "data", "dataset_hasil_panen.csv")


def baca_data():
    with open(PATH_DATA, newline="") as f:
        baris = list(csv.DictReader(f))
    fitur = [kolom for kolom in baris[0] if kolom != "hasil_panen_ton"]
    X = [[float(b[kolom]) for kolom in fitur] for b in baris]
    y = [float(b["hasil_panen_ton"]) for b in baris]
    return fitur, X, y


def buat_fold(jumlah_data, jumlah_fold=5, random_state=42):
    indeks = list(range(jumlah_data))
    random.Random(random_state).shuffle(indeks)
    return [indeks[i::jumlah_fold] for i in range(jumlah_fold)]


def evaluasi(X, y, folds, buat_model):
    mae_fold, rmse_fold, r2_fold = [], [], []
    mulai = time.perf_counter()
    for fold in folds:
        indeks_uji = set(fold)
        indeks_latih = [i for i in range(len(X)) if i not in indeks_uji]
        model = buat_model().fit([X[i] for i in indeks_latih], [y[i] for i in indeks_latih])
        prediksi = model.predict([X[i] for i in fold])
        asli = [y[i] for i in fold]
        mae_fold.append(sum(abs(a - b) for a, b in zip(asli, prediksi)) / len(asli))
        rmse_fold.append((sum((a - b) ** 2 for a, b in zip(asli, prediksi)) / len(asli)) ** 0.5)
        rata = sum(asli) / len(asli)
        ss_res = sum((a - b) ** 2 for a, b in zip(asli, prediksi))
        ss_tot = sum((a - rata) ** 2 for a in asli)
        r2_fold.append(1 - ss_res / ss_tot)
    waktu = time.perf_counter() - mulai
    rata = lambda nilai: sum(nilai) / len(nilai)
    return rata(mae_fold), rata(rmse_fold), rata(r2_fold), waktu


def tampil(nama, hasil):
    mae, rmse, r2, waktu = hasil
    print(f"{nama:<34} MAE {mae:.3f} ton  RMSE {rmse:.3f}  R2 {r2:.4f}  waktu {waktu:.3f} detik")


def main():
    fitur, X, y = baca_data()
    folds = buat_fold(len(X))
    print(f"data: {len(X)} baris, fitur: {fitur}, target: hasil_panen_ton")

    print("\n--- eksperimen parameter degree (Polynomial) ---")
    for degree in [1, 2, 3]:
        tampil(f"Polynomial degree={degree}", evaluasi(X, y, folds, lambda d=degree: PolynomialRegression(degree=d)))

    print("\n--- eksperimen parameter alpha (Ridge) ---")
    for alpha in [0.01, 0.1, 1, 10, 100]:
        tampil(f"Ridge alpha={alpha}", evaluasi(X, y, folds, lambda a=alpha: RidgeRegression(alpha=a)))

    print("\n--- perbandingan akhir 3 algoritma ---")
    hasil = []
    for nama, buat_model in [
        ("Linear Regression", lambda: PolynomialRegression(degree=1)),
        ("Polynomial Regression (degree=2)", lambda: PolynomialRegression(degree=2)),
        ("Ridge Regression (alpha=1)", lambda: RidgeRegression(alpha=1)),
    ]:
        nilai = evaluasi(X, y, folds, buat_model)
        hasil.append((nama, nilai))
        tampil(nama, nilai)

    terbaik = min(hasil, key=lambda item: item[1][0])
    print(f"\nalgoritma regresi paling optimal: {terbaik[0]}")


if __name__ == "__main__":
    main()
