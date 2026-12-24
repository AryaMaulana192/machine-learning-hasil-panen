"""Decision Tree sederhana untuk fitur angka.

Pohon dibuat dengan memilih pemisahan yang paling mengurangi
"ketidakmurnian" data, diukur pakai Gini impurity. Makin kecil
Gini-nya, makin seragam label di kelompok itu.
"""

from collections import Counter


def gini(labels):
    if not labels:
        return 0.0
    total = len(labels)
    return 1 - sum((jumlah / total) ** 2 for jumlah in Counter(labels).values())


class DecisionTree:
    def __init__(self, max_depth=3, min_samples=2):
        self.max_depth = max_depth
        self.min_samples = min_samples

    def fit(self, X, y):
        self.pohon = self._buat_pohon(X, y, kedalaman=0)
        return self

    def _buat_pohon(self, X, y, kedalaman):
        label_terbanyak = Counter(y).most_common(1)[0][0]
        if (
            len(set(y)) == 1
            or kedalaman >= self.max_depth
            or len(y) < self.min_samples
        ):
            return {"label": label_terbanyak}

        pemisahan = self._cari_pemisahan_terbaik(X, y)
        if pemisahan is None:
            return {"label": label_terbanyak}

        fitur, ambang = pemisahan
        kiri_X, kiri_y, kanan_X, kanan_y = [], [], [], []
        for baris, label in zip(X, y):
            if baris[fitur] <= ambang:
                kiri_X.append(baris)
                kiri_y.append(label)
            else:
                kanan_X.append(baris)
                kanan_y.append(label)

        return {
            "fitur": fitur,
            "ambang": ambang,
            "kiri": self._buat_pohon(kiri_X, kiri_y, kedalaman + 1),
            "kanan": self._buat_pohon(kanan_X, kanan_y, kedalaman + 1),
        }

    def _cari_pemisahan_terbaik(self, X, y):
        terbaik = None
        skor_terbaik = None
        for fitur in range(len(X[0])):
            nilai_unik = sorted(set(baris[fitur] for baris in X))
            for i in range(len(nilai_unik) - 1):
                ambang = (nilai_unik[i] + nilai_unik[i + 1]) / 2
                kiri = [label for baris, label in zip(X, y) if baris[fitur] <= ambang]
                kanan = [label for baris, label in zip(X, y) if baris[fitur] > ambang]
                if not kiri or not kanan:
                    continue
                skor = (len(kiri) * gini(kiri) + len(kanan) * gini(kanan)) / len(y)
                if skor_terbaik is None or skor < skor_terbaik:
                    skor_terbaik = skor
                    terbaik = (fitur, ambang)
        return terbaik

    def predict_one(self, x, simpul=None):
        simpul = self.pohon if simpul is None else simpul
        if "label" in simpul:
            return simpul["label"]
        if x[simpul["fitur"]] <= simpul["ambang"]:
            return self.predict_one(x, simpul["kiri"])
        return self.predict_one(x, simpul["kanan"])

    def predict(self, X):
        return [self.predict_one(x) for x in X]
