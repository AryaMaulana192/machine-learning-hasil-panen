"""Regresi linear banyak fitur, polynomial, dan ridge.

Dataset hasil panen punya 8 fitur, jadi regresi satu fitur saja tidak
cukup. Di sini fiturnya distandarisasi dulu (rata-rata 0, simpangan
baku 1), lalu koefisiennya dicari dengan menyelesaikan persamaan
normal (X^T X) b = X^T y memakai eliminasi Gauss.

- PolynomialRegression(degree=1) sama dengan regresi linear biasa.
- degree=2 menambahkan kuadrat dan perkalian antarfitur, jadi model
  bisa menangkap hubungan seperti luas lahan x umur tanam.
- RidgeRegression menambahkan hukuman alpha pada koefisien supaya
  model tidak terlalu liar mengikuti data latih.
"""

import itertools
import math


def _selesaikan_persamaan(A, b):
    """Eliminasi Gauss dengan pivot parsial. A matriks persegi, b vektor."""
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for kolom in range(n):
        pivot = max(range(kolom, n), key=lambda r: abs(M[r][kolom]))
        if abs(M[pivot][kolom]) < 1e-12:
            continue
        M[kolom], M[pivot] = M[pivot], M[kolom]
        for baris in range(kolom + 1, n):
            faktor = M[baris][kolom] / M[kolom][kolom]
            for c in range(kolom, n + 1):
                M[baris][c] -= faktor * M[kolom][c]
    x = [0.0] * n
    for baris in range(n - 1, -1, -1):
        sisa = M[baris][n] - sum(M[baris][c] * x[c] for c in range(baris + 1, n))
        x[baris] = sisa / M[baris][baris] if abs(M[baris][baris]) > 1e-12 else 0.0
    return x


class PolynomialRegression:
    def __init__(self, degree=2, alpha=1e-6):
        self.degree = degree
        # alpha kecil hanya untuk kestabilan hitungan; ridge yang
        # sesungguhnya memakai alpha lebih besar di kelas sebelah
        self.alpha = alpha

    def _fitur_polynomial(self, baris_standar):
        hasil = [1.0]
        jumlah_fitur = len(baris_standar)
        for derajat in range(1, self.degree + 1):
            for kombinasi in itertools.combinations_with_replacement(
                range(jumlah_fitur), derajat
            ):
                nilai = 1.0
                for indeks in kombinasi:
                    nilai *= baris_standar[indeks]
                hasil.append(nilai)
        return hasil

    def _standarisasi(self, baris):
        return [
            (nilai - rata) / simpangan
            for nilai, rata, simpangan in zip(baris, self.rata_rata, self.simpangan_baku)
        ]

    def fit(self, X, y):
        jumlah_fitur = len(X[0])
        self.rata_rata = []
        self.simpangan_baku = []
        for kolom in zip(*X):
            rata = sum(kolom) / len(kolom)
            varians = sum((nilai - rata) ** 2 for nilai in kolom) / len(kolom)
            self.rata_rata.append(rata)
            self.simpangan_baku.append(math.sqrt(varians) or 1.0)

        Phi = [self._fitur_polynomial(self._standarisasi(baris)) for baris in X]
        jumlah_suku = len(Phi[0])

        # persamaan normal: (Phi^T Phi + alpha I) b = Phi^T y
        A = [[0.0] * jumlah_suku for _ in range(jumlah_suku)]
        b = [0.0] * jumlah_suku
        for baris_phi, target in zip(Phi, y):
            for i in range(jumlah_suku):
                b[i] += baris_phi[i] * target
                for j in range(jumlah_suku):
                    A[i][j] += baris_phi[i] * baris_phi[j]
        for i in range(1, jumlah_suku):  # intersep tidak dihukum
            A[i][i] += self.alpha

        self.koefisien = _selesaikan_persamaan(A, b)
        return self

    def predict_one(self, x):
        phi = self._fitur_polynomial(self._standarisasi(x))
        return sum(k * nilai for k, nilai in zip(self.koefisien, phi))

    def predict(self, X):
        return [self.predict_one(x) for x in X]


class RidgeRegression(PolynomialRegression):
    """Regresi linear (degree 1) dengan hukuman alpha."""

    def __init__(self, alpha=1.0):
        super().__init__(degree=1, alpha=alpha)
