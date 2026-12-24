"""Logistic Regression untuk klasifikasi dua kelas (label 0 dan 1).

Hasilnya peluang 0 sampai 1 lewat fungsi sigmoid. Bobotnya dicari
pelan-pelan pakai gradient descent: tiap putaran bobot digeser
sedikit ke arah yang mengurangi kesalahan.
"""

import math


def sigmoid(z):
    return 1 / (1 + math.exp(-z))


class LogisticRegression:
    def __init__(self, learning_rate=0.1, iterasi=1000):
        self.learning_rate = learning_rate
        self.iterasi = iterasi

    def fit(self, X, y):
        jumlah_fitur = len(X[0])
        self.bobot = [0.0] * jumlah_fitur
        self.bias = 0.0

        for _ in range(self.iterasi):
            gradien_bobot = [0.0] * jumlah_fitur
            gradien_bias = 0.0
            for baris, label in zip(X, y):
                peluang = sigmoid(
                    sum(b * nilai for b, nilai in zip(self.bobot, baris)) + self.bias
                )
                selisih = peluang - label
                for i, nilai in enumerate(baris):
                    gradien_bobot[i] += selisih * nilai
                gradien_bias += selisih

            n = len(X)
            for i in range(jumlah_fitur):
                self.bobot[i] -= self.learning_rate * gradien_bobot[i] / n
            self.bias -= self.learning_rate * gradien_bias / n
        return self

    def predict_proba_one(self, x):
        return sigmoid(sum(b * nilai for b, nilai in zip(self.bobot, x)) + self.bias)

    def predict_one(self, x):
        return 1 if self.predict_proba_one(x) >= 0.5 else 0

    def predict(self, X):
        return [self.predict_one(x) for x in X]
