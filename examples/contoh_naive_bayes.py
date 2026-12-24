"""Contoh Naive Bayes: prediksi lulus dari jam belajar dan nilai latihan."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.naive_bayes import GaussianNaiveBayes

# fitur: [jam_belajar, nilai_latihan]
X = [
    [1, 40], [2, 45], [2, 50], [3, 55],
    [3, 60], [4, 65], [5, 70], [5, 75],
    [6, 80], [7, 85],
]
y = ["tidak", "tidak", "tidak", "tidak", "ya", "ya", "ya", "ya", "ya", "ya"]

model = GaussianNaiveBayes().fit(X, y)

data_baru = [4, 68]
print("data baru:", data_baru)
print("skor log peluang tiap kelas:")
for kelas, skor in model.hitung_log_peluang(data_baru).items():
    print(f"  {kelas}: {skor:.4f}")
print("prediksi lulus:", model.predict_one(data_baru))
