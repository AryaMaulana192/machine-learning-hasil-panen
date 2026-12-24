"""Clustering K-Means dengan eksperimen k = 2, 3, dan 4.

Yang dikelompokkan adalah kondisi lahan dan budidayanya: curah hujan,
suhu, kelembapan, pH tanah, pupuk, umur tanam, dan intensitas
matahari. Luas lahan dan hasil panen tidak ikut, karena luas itu
ukuran lahan, bukan kondisi, dan hasil panen adalah targetnya.

Fitur distandarisasi dulu supaya satuan yang angkanya besar (curah
hujan ratusan mm) tidak mendominasi jarak. Kualitas cluster dinilai
dari silhouette score: makin dekat 1 makin terpisah rapi, mendekati
0 artinya clusternya tumpang tindih.
"""

import csv
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import numpy as np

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


def silhouette_score(Z, labels):
    labels = np.array(labels)
    jarak = np.sqrt(((Z[:, None, :] - Z[None, :, :]) ** 2).sum(axis=2))
    nilai = []
    for i in range(len(Z)):
        sekelompok = (labels == labels[i])
        sekelompok[i] = False
        if sekelompok.sum() == 0:
            continue
        a = jarak[i, sekelompok].mean()
        b = min(jarak[i, labels == k].mean() for k in set(labels) if k != labels[i])
        nilai.append((b - a) / max(a, b))
    return float(np.mean(nilai))


def main():
    with open(PATH_DATA, newline="") as f:
        baris = list(csv.DictReader(f))
    data = np.array([[float(b[kolom]) for kolom in FITUR_CLUSTER] for b in baris])
    hasil_panen = np.array([float(b["hasil_panen_ton"]) for b in baris])
    Z = (data - data.mean(axis=0)) / data.std(axis=0)

    print(f"data: {len(baris)} baris, fitur clustering: {FITUR_CLUSTER}")
    for k in [2, 3, 4]:
        model = KMeans(k=k).fit(Z.tolist())
        labels = model.labels_
        ukuran = [labels.count(j) for j in range(k)]
        print(
            f"\nK-Means k={k}: silhouette {silhouette_score(Z, labels):.4f}  "
            f"inertia {model.inertia_:.1f}  ukuran cluster {ukuran}"
        )
        for j in range(k):
            anggota = [i for i, label in enumerate(labels) if label == j]
            rata = data[anggota].mean(axis=0)
            ringkas = ", ".join(
                f"{kolom}={nilai:.1f}" for kolom, nilai in zip(FITUR_CLUSTER, rata)
            )
            print(f"  cluster {j} ({len(anggota)} data): {ringkas}, "
                  f"rata-rata hasil {hasil_panen[anggota].mean():.2f} ton")


if __name__ == "__main__":
    main()
