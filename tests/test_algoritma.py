"""Tes sederhana buat memastikan semua algoritma jalan."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src import (
    DecisionTree,
    GaussianNaiveBayes,
    KMeans,
    KNN,
    LinearRegression,
    LogisticRegression,
    PolynomialRegression,
    RidgeRegression,
)
from src.utils import MinMaxScaler, akurasi, bagi_data, jarak_euclidean

X = [[1, 40], [2, 45], [2, 50], [3, 55], [3, 60],
     [4, 65], [5, 70], [5, 75], [6, 80], [7, 85]]
y = ["tidak", "tidak", "tidak", "tidak", "ya",
     "ya", "ya", "ya", "ya", "ya"]


class TestAlgoritma(unittest.TestCase):
    def test_naive_bayes(self):
        model = GaussianNaiveBayes().fit(X, y)
        self.assertEqual(model.predict_one([6, 82]), "ya")
        self.assertEqual(model.predict_one([1, 42]), "tidak")

    def test_knn(self):
        scaler = MinMaxScaler()
        model = KNN(k=3).fit(scaler.fit_transform(X), y)
        self.assertEqual(model.predict_one(scaler.transform([[6, 82]])[0]), "ya")
        self.assertEqual(model.predict_one(scaler.transform([[1, 42]])[0]), "tidak")

    def test_linear_regression(self):
        model = LinearRegression().fit([1, 2, 3, 4], [3, 5, 7, 9])
        self.assertAlmostEqual(model.predict_one(5), 11.0)

    def test_logistic_regression(self):
        scaler = MinMaxScaler()
        label = [0 if nilai == "tidak" else 1 for nilai in y]
        model = LogisticRegression(learning_rate=0.5, iterasi=1000)
        model.fit(scaler.fit_transform(X), label)
        self.assertEqual(model.predict_one(scaler.transform([[6, 82]])[0]), 1)
        self.assertEqual(model.predict_one(scaler.transform([[1, 42]])[0]), 0)

    def test_decision_tree(self):
        model = DecisionTree(max_depth=3).fit(X, y)
        self.assertEqual(model.predict_one([6, 82]), "ya")
        self.assertEqual(model.predict_one([1, 42]), "tidak")

    def test_polynomial_regression(self):
        # y = x^2, degree 2 harus bisa menangkap lengkungannya
        X_latih = [[float(x)] for x in range(10)]
        y_latih = [float(x * x) for x in range(10)]
        model = PolynomialRegression(degree=2).fit(X_latih, y_latih)
        self.assertAlmostEqual(model.predict_one([10.0]), 100.0, places=4)

    def test_ridge_regression(self):
        model = RidgeRegression(alpha=0.01).fit(
            [[1.0], [2.0], [3.0], [4.0]], [3.0, 5.0, 7.0, 9.0]
        )
        self.assertAlmostEqual(model.predict_one([5.0]), 11.0, delta=0.1)

    def test_kmeans(self):
        titik = [[1, 1], [1, 2], [2, 1], [8, 8], [8, 9], [9, 8]]
        model = KMeans(k=2).fit(titik)
        self.assertEqual(model.labels_[0], model.labels_[1])
        self.assertNotEqual(model.labels_[0], model.labels_[3])

    def test_utils(self):
        self.assertAlmostEqual(jarak_euclidean([0, 0], [3, 4]), 5.0)
        self.assertEqual(akurasi(["ya", "tidak"], ["ya", "ya"]), 0.5)
        X_latih, X_uji, y_latih, y_uji = bagi_data(X, y, test_size=0.2)
        self.assertEqual(len(X_latih) + len(X_uji), len(X))
        self.assertEqual(len(y_latih) + len(y_uji), len(y))


if __name__ == "__main__":
    unittest.main()
