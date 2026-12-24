"""Contoh KNN: prediksi lulus dari 3 tetangga terdekat."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.knn import KNN
from src.utils import MinMaxScaler

# fitur: [jam_belajar, nilai_latihan]
X = [
    [1, 40], [2, 45], [2, 50], [3, 55],
    [3, 60], [4, 65], [5, 70], [5, 75],
    [6, 80], [7, 85],
]
y = ["tidak", "tidak", "tidak", "tidak", "ya", "ya", "ya", "ya", "ya", "ya"]

# dinormalisasi dulu, biar nilai latihan (puluhan) tidak mendominasi
# jarak dibanding jam belajar (satuan)
scaler = MinMaxScaler()
X_skala = scaler.fit_transform(X)

model = KNN(k=3).fit(X_skala, y)

data_baru = [4, 68]
data_baru_skala = scaler.transform([data_baru])[0]
print("data baru:", data_baru)
print("3 tetangga terdekat (jarak, label):")
for jarak, label in model.tetangga_terdekat(data_baru_skala):
    print(f"  jarak {jarak:.4f} -> {label}")
print("prediksi lulus:", model.predict_one(data_baru_skala))
