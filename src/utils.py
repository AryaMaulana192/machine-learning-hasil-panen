"""Fungsi bantu yang dipakai beberapa algoritma."""

import math
import random


def jarak_euclidean(a, b):
    """Jarak lurus antara dua titik. Ini yang paling sering dipakai KNN."""
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def jarak_manhattan(a, b):
    """Jarak Manhattan: selisih tiap fitur dijumlahkan apa adanya."""
    return sum(abs(x - y) for x, y in zip(a, b))


def akurasi(y_asli, y_prediksi):
    """Persentase prediksi yang benar, hasil 0 sampai 1."""
    if not y_asli:
        return 0.0
    benar = sum(1 for asli, prediksi in zip(y_asli, y_prediksi) if asli == prediksi)
    return benar / len(y_asli)


def bagi_data(X, y, test_size=0.25, random_state=42):
    """Bagi data jadi data latih dan data uji."""
    indeks = list(range(len(X)))
    random.Random(random_state).shuffle(indeks)
    jumlah_uji = max(1, round(len(X) * test_size))
    indeks_uji = indeks[:jumlah_uji]
    indeks_latih = indeks[jumlah_uji:]
    X_latih = [X[i] for i in indeks_latih]
    y_latih = [y[i] for i in indeks_latih]
    X_uji = [X[i] for i in indeks_uji]
    y_uji = [y[i] for i in indeks_uji]
    return X_latih, X_uji, y_latih, y_uji


class MinMaxScaler:
    """Ubah tiap fitur jadi skala 0-1.

    Penting buat KNN, soalnya fitur yang angkanya besar (misal gaji)
    bakal mendominasi jarak dibanding fitur kecil (misal umur).
    """

    def fit(self, X):
        self.nilai_min = [min(kolom) for kolom in zip(*X)]
        self.nilai_max = [max(kolom) for kolom in zip(*X)]
        return self

    def transform(self, X):
        hasil = []
        for baris in X:
            baris_baru = []
            for nilai, minimum, maksimum in zip(baris, self.nilai_min, self.nilai_max):
                rentang = maksimum - minimum
                baris_baru.append((nilai - minimum) / rentang if rentang else 0.0)
            hasil.append(baris_baru)
        return hasil

    def fit_transform(self, X):
        return self.fit(X).transform(X)
