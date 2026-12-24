"""Perbandingan 3 algoritma klasifikasi pada dataset hasil panen.

Dataset aslinya tidak punya label kelas, targetnya angka
hasil_panen_ton. Jadi label dibuat dari hasil panennya:
  Rendah  : hasil < 15 ton
  Sedang  : 15-30 ton
  Tinggi  : hasil > 30 ton
Kolom hasil_panen_ton sendiri tidak dipakai sebagai fitur, supaya
model tidak "mengintip" jawaban.

Penilaian pakai cross validation 5-fold yang stratified (proporsi
tiap kelas sama di tiap fold), metriknya akurasi, F1 macro, dan
waktu komputasi.
"""

import csv
import os
import random
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src import DecisionTree, GaussianNaiveBayes, KNN
from src.utils import MinMaxScaler

PATH_DATA = os.path.join(os.path.dirname(__file__), "..", "data", "dataset_hasil_panen.csv")


def baca_data():
    with open(PATH_DATA, newline="") as f:
        baris = list(csv.DictReader(f))
    fitur = [kolom for kolom in baris[0] if kolom != "hasil_panen_ton"]
    X = [[float(b[kolom]) for kolom in fitur] for b in baris]
    y = []
    for b in baris:
        hasil = float(b["hasil_panen_ton"])
        y.append("Rendah" if hasil < 15 else "Sedang" if hasil <= 30 else "Tinggi")
    return fitur, X, y


def buat_fold(y, jumlah_fold=5, random_state=42):
    rng = random.Random(random_state)
    folds = [[] for _ in range(jumlah_fold)]
    for kelas in sorted(set(y)):
        indeks = [i for i, label in enumerate(y) if label == kelas]
        rng.shuffle(indeks)
        for urutan, i in enumerate(indeks):
            folds[urutan % jumlah_fold].append(i)
    return folds


def f1_macro(y_asli, y_prediksi):
    nilai = []
    for kelas in sorted(set(y_asli)):
        tp = sum(1 for a, b in zip(y_asli, y_prediksi) if a == kelas and b == kelas)
        fp = sum(1 for a, b in zip(y_asli, y_prediksi) if a != kelas and b == kelas)
        fn = sum(1 for a, b in zip(y_asli, y_prediksi) if a == kelas and b != kelas)
        precision = tp / (tp + fp) if tp + fp else 0
        recall = tp / (tp + fn) if tp + fn else 0
        nilai.append(2 * precision * recall / (precision + recall) if precision + recall else 0)
    return sum(nilai) / len(nilai)


def evaluasi(X, y, folds, buat_model, pakai_scaler=False):
    akurasi_fold = []
    f1_fold = []
    mulai = time.perf_counter()
    for fold in folds:
        indeks_uji = set(fold)
        indeks_latih = [i for i in range(len(X)) if i not in indeks_uji]
        X_latih = [X[i] for i in indeks_latih]
        X_uji = [X[i] for i in fold]
        y_latih = [y[i] for i in indeks_latih]
        y_uji = [y[i] for i in fold]
        if pakai_scaler:
            scaler = MinMaxScaler()
            X_latih = scaler.fit_transform(X_latih)
            X_uji = scaler.transform(X_uji)
        model = buat_model().fit(X_latih, y_latih)
        prediksi = model.predict(X_uji)
        akurasi_fold.append(
            sum(1 for a, b in zip(y_uji, prediksi) if a == b) / len(y_uji)
        )
        f1_fold.append(f1_macro(y_uji, prediksi))
    waktu = time.perf_counter() - mulai
    return sum(akurasi_fold) / len(akurasi_fold), sum(f1_fold) / len(f1_fold), waktu


def main():
    fitur, X, y = baca_data()
    folds = buat_fold(y)
    print(f"data: {len(X)} baris, fitur: {fitur}")
    print("label:", {kelas: y.count(kelas) for kelas in ["Rendah", "Sedang", "Tinggi"]})

    print("\n--- eksperimen parameter KNN ---")
    for k in [3, 5, 7, 9, 11, 15, 21]:
        akurasi, f1, waktu = evaluasi(X, y, folds, lambda k=k: KNN(k=k), pakai_scaler=True)
        print(f"KNN k={k:<3} akurasi {akurasi:.2%}  F1 macro {f1:.4f}  waktu {waktu:.3f} detik")

    print("\n--- eksperimen parameter Decision Tree ---")
    for kedalaman in [3, 4, 5, 6]:
        akurasi, f1, waktu = evaluasi(
            X, y, folds, lambda d=kedalaman: DecisionTree(max_depth=d)
        )
        print(f"Decision Tree depth={kedalaman}  akurasi {akurasi:.2%}  F1 macro {f1:.4f}  waktu {waktu:.3f} detik")

    print("\n--- perbandingan akhir 3 algoritma (parameter terbaik) ---")
    hasil = []
    for nama, buat_model, scaler in [
        ("Gaussian Naive Bayes", lambda: GaussianNaiveBayes(), False),
        ("KNN (k=21)", lambda: KNN(k=21), True),
        ("Decision Tree (depth=4)", lambda: DecisionTree(max_depth=4), False),
    ]:
        akurasi, f1, waktu = evaluasi(X, y, folds, buat_model, pakai_scaler=scaler)
        hasil.append((nama, akurasi, f1, waktu))
        print(f"{nama:<28} akurasi {akurasi:.2%}  F1 macro {f1:.4f}  waktu {waktu:.3f} detik")

    terbaik = max(hasil, key=lambda item: item[1])
    print(f"\nalgoritma klasifikasi paling optimal: {terbaik[0]}")


if __name__ == "__main__":
    main()
