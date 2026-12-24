"""KNN (K-Nearest Neighbors).

Idenya simpel: data baru dikasih label yang paling banyak dimiliki
oleh k data latih yang jaraknya paling dekat.
"""

from collections import Counter

try:
    from .utils import jarak_euclidean, jarak_manhattan
except ImportError:  # kalau file ini dijalankan langsung, bukan sebagai package
    from utils import jarak_euclidean, jarak_manhattan


class KNN:
    def __init__(self, k=3, jarak="euclidean"):
        self.k = k
        self.fungsi_jarak = jarak_manhattan if jarak == "manhattan" else jarak_euclidean

    def fit(self, X, y):
        # KNN tidak benar-benar "belajar", datanya cuma disimpan
        self.X_latih = X
        self.y_latih = y
        return self

    def tetangga_terdekat(self, x):
        """Daftar (jarak, label) dari yang paling dekat, sebanyak k."""
        semua = [
            (self.fungsi_jarak(x, baris), label)
            for baris, label in zip(self.X_latih, self.y_latih)
        ]
        semua.sort(key=lambda item: item[0])
        return semua[: self.k]

    def predict_one(self, x):
        tetangga = self.tetangga_terdekat(x)
        suara = Counter(label for _, label in tetangga)
        return suara.most_common(1)[0][0]

    def predict(self, X):
        return [self.predict_one(x) for x in X]
