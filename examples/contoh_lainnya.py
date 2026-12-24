"""Contoh algoritma lain: regresi, decision tree, dan k-means."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.decision_tree import DecisionTree
from src.kmeans import KMeans
from src.linear_regression import LinearRegression
from src.logistic_regression import LogisticRegression
from src.utils import MinMaxScaler, akurasi

# --- Linear Regression: jam belajar -> nilai ujian ---
jam_belajar = [1, 2, 3, 4, 5, 6, 7]
nilai = [45, 52, 58, 65, 72, 78, 85]
regresi = LinearRegression().fit(jam_belajar, nilai)
print("Linear Regression")
print(f"  garisnya: nilai = {regresi.kemiringan:.2f} * jam + {regresi.titik_potong:.2f}")
print(f"  belajar 8 jam, perkiraan nilai: {regresi.predict_one(8):.1f}")

# --- Logistic Regression: peluang lulus (label 1 = lulus) ---
X = [[1, 40], [2, 45], [2, 50], [3, 55], [3, 60],
     [4, 65], [5, 70], [5, 75], [6, 80], [7, 85]]
y = [0, 0, 0, 0, 1, 1, 1, 1, 1, 1]
scaler = MinMaxScaler()
logistik = LogisticRegression(learning_rate=0.5, iterasi=1000)
logistik.fit(scaler.fit_transform(X), y)
peluang = logistik.predict_proba_one(scaler.transform([[4, 68]])[0])
print("\nLogistic Regression")
print(f"  peluang lulus untuk [4 jam, nilai 68]: {peluang:.1%}")

# --- Decision Tree ---
pohon = DecisionTree(max_depth=3).fit(X, ["tidak" if label == 0 else "ya" for label in y])
print("\nDecision Tree")
print("  prediksi [4, 68]:", pohon.predict_one([4, 68]))
print("  prediksi [1, 42]:", pohon.predict_one([1, 42]))
print(f"  akurasi di data latih: {akurasi(['tidak' if label == 0 else 'ya' for label in y], pohon.predict(X)):.0%}")

# --- K-Means: kelompokkan titik jadi 2 kelompok ---
titik = [[1, 1], [1, 2], [2, 1], [8, 8], [8, 9], [9, 8]]
kmeans = KMeans(k=2).fit(titik)
print("\nK-Means")
for titik_ini, kelompok in zip(titik, kmeans.labels_):
    print(f"  {titik_ini} masuk kelompok {kelompok}")
