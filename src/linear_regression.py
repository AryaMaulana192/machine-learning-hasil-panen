"""Linear Regression untuk satu fitur.

Mencari garis y = a*x + b yang paling pas dengan data, pakai rumus
least squares. Cocok buat prediksi angka, misalnya jam belajar
terhadap nilai ujian.
"""


class LinearRegression:
    def fit(self, x, y):
        n = len(x)
        rata_x = sum(x) / n
        rata_y = sum(y) / n
        pembilang = sum((xi - rata_x) * (yi - rata_y) for xi, yi in zip(x, y))
        penyebut = sum((xi - rata_x) ** 2 for xi in x)
        self.kemiringan = pembilang / penyebut if penyebut else 0.0
        self.titik_potong = rata_y - self.kemiringan * rata_x
        return self

    def predict_one(self, x):
        return self.kemiringan * x + self.titik_potong

    def predict(self, x):
        return [self.predict_one(xi) for xi in x]
