"""Clustering K-Means dengan eksperimen k = 2, 3, dan 4.

Yang dikelompokkan adalah kondisi lahan dan budidayanya: curah hujan,
suhu, kelembapan, pH tanah, pupuk, umur tanam, dan intensitas
matahari. Luas lahan dan hasil panen tidak ikut, karena luas itu
ukuran lahan, bukan kondisi, dan hasil panen adalah targetnya.

Fitur distandarisasi dulu supaya satuan yang angkanya besar (curah
hujan ratusan mm) tidak mendominasi jarak. Kualitas cluster dinilai
dari silhouette score: makin dekat 1 makin terpisah rapi, mendekati
0 artinya clusternya tumpang tindih.

Script ini memakai Python bawaan saja, tidak perlu install library
tambahan seperti numpy.
"""

import csv
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src import KMeans

PATH_DATA = os.path.join(os.path.dirname(__file__), "..", "data", "dataset_hasil_panen.csv")
FITUR_CLUSTER = [
    "curah_hujan_mm",
    "suhu_rata_rata_c",
    "kelembapan_persen",
    "ph_tanah",
    "pupuk_kg_per_ha",
    "umur_tanam_hari",
    "intensitas_matahari_jam",
]


def _jarak(a, b):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def silhouette_score(Z, labels):
    # jarak tiap data ke semua data lain, dihitung sekali saja
    jarak = [[_jarak(Z[i], Z[j]) for j in range(len(Z))] for i in range(len(Z))]
    nilai = []
    for i in range(len(Z)):
        sekelompok = [j for j in range(len(Z)) if labels[j] == labels[i] and j != i]
        if not sekelompok:
            continue
        a = sum(jarak[i][j] for j in sekelompok) / len(sekelompok)
        b = min(
            sum(jarak[i][j] for j in range(len(Z)) if labels[j] == k)
            / labels.count(k)
            for k in set(labels)
            if k != labels[i]
        )
        nilai.append((b - a) / max(a, b))
    return sum(nilai) / len(nilai)


def _standardisasi(data):
    hasil = []
    rata_rata = [sum(kolom) / len(kolom) for kolom in zip(*data)]
    simpangan = []
    for kolom, rata in zip(zip(*data), rata_rata):
        varians = sum((nilai - rata) ** 2 for nilai in kolom) / len(kolom)
        simpangan.append(math.sqrt(varians) or 1.0)
    for baris in data:
        hasil.append(
            [(nilai - rata) / sd for nilai, rata, sd in zip(baris, rata_rata, simpangan)]
        )
    return hasil


def main():
    with open(PATH_DATA, newline="") as f:
        baris = list(csv.DictReader(f))
    data = [[float(b[kolom]) for kolom in FITUR_CLUSTER] for b in baris]
    hasil_panen = [float(b["hasil_panen_ton"]) for b in baris]
    Z = _standardisasi(data)

    print(f"data: {len(baris)} baris, fitur clustering: {FITUR_CLUSTER}")
    for k in [2, 3, 4]:
        model = KMeans(k=k).fit(Z)
        labels = model.labels_
        ukuran = [labels.count(j) for j in range(k)]
        print(
            f"\nK-Means k={k}: silhouette {silhouette_score(Z, labels):.4f}  "
            f"inertia {model.inertia_:.1f}  ukuran cluster {ukuran}"
        )
        for j in range(k):
            anggota = [i for i, label in enumerate(labels) if label == j]
            rata = [
                sum(data[i][kolom] for i in anggota) / len(anggota)
                for kolom in range(len(FITUR_CLUSTER))
            ]
            ringkas = ", ".join(
                f"{kolom}={nilai:.1f}" for kolom, nilai in zip(FITUR_CLUSTER, rata)
            )
            rata_hasil = sum(hasil_panen[i] for i in anggota) / len(anggota)
            print(f"  cluster {j} ({len(anggota)} data): {ringkas}, "
                  f"rata-rata hasil {rata_hasil:.2f} ton")


if __name__ == "__main__":
    main()
