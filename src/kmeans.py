"""K-Means untuk mengelompokkan data tanpa label (clustering).

Caranya diulang-ulang: tiap titik masuk ke kelompok dengan pusat
(centroid) terdekat, lalu pusatnya digeser ke rata-rata anggotanya,
sampai kelompoknya tidak berubah lagi.

Pusat awal dipilih dengan cara k-means++ (titik awal berikutnya
dipilih yang jauh dari pusat sebelumnya) dan dicoba beberapa kali
(n_init), lalu diambil hasil dengan inertia terkecil. Inertia adalah
total kuadrat jarak titik ke pusat kelompoknya, makin kecil makin
rapat kelompoknya.
"""

import random

try:
    from .utils import jarak_euclidean
except ImportError:
    from utils import jarak_euclidean


class KMeans:
    def __init__(self, k=2, max_iter=100, n_init=10, random_state=42):
        self.k = k
        self.max_iter = max_iter
        self.n_init = n_init
        self.random_state = random_state

    def fit(self, X):
        hasil_terbaik = None
        for percobaan in range(self.n_init):
            rng = random.Random(self.random_state + percobaan)
            centroid, labels = self._satu_percobaan(X, rng)
            inertia = sum(
                jarak_euclidean(x, centroid[label]) ** 2
                for x, label in zip(X, labels)
            )
            if hasil_terbaik is None or inertia < hasil_terbaik[0]:
                hasil_terbaik = (inertia, centroid, labels)
        self.inertia_, self.centroid, self.labels_ = hasil_terbaik
        return self

    def _pusat_awal(self, X, rng):
        centroid = [list(X[rng.randrange(len(X))])]
        while len(centroid) < self.k:
            jarak_kuadrat = [
                min(jarak_euclidean(x, pusat) ** 2 for pusat in centroid) for x in X
            ]
            total = sum(jarak_kuadrat)
            if total == 0:
                centroid.append(list(X[rng.randrange(len(X))]))
                continue
            pilihan = rng.random() * total
            berjalan = 0.0
            for x, jarak in zip(X, jarak_kuadrat):
                berjalan += jarak
                if berjalan >= pilihan:
                    centroid.append(list(x))
                    break
        return centroid

    def _satu_percobaan(self, X, rng):
        centroid = self._pusat_awal(X, rng)
        labels = [-1] * len(X)
        for _ in range(self.max_iter):
            label_baru = [
                min(range(self.k), key=lambda j: jarak_euclidean(x, centroid[j]))
                for x in X
            ]
            if label_baru == labels:
                break
            labels = label_baru
            for kelompok in range(self.k):
                anggota = [x for x, label in zip(X, labels) if label == kelompok]
                if anggota:
                    centroid[kelompok] = [
                        sum(kolom) / len(kolom) for kolom in zip(*anggota)
                    ]
        return centroid, labels

    def predict_one(self, x):
        return min(
            range(self.k), key=lambda j: jarak_euclidean(x, self.centroid[j])
        )

    def predict(self, X):
        return [self.predict_one(x) for x in X]
