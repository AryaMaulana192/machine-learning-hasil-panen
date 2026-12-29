# Regresi Hasil Panen

Folder ini khusus regresi, jalur pendamping. Isinya perhitungan dari dataset hasil panen untuk laporan. Folder ini berdiri sendiri, tidak menyentuh klasifikasi dan tidak masuk web.

## Isi folder

- `dataset_hasil_panen.csv` — dataset aslinya, 300 baris, 8 fitur kondisi lahan dan target `hasil_panen_ton`. File ini hanya dibaca, isinya tidak diubah.
- `regresi_hasil_panen.ipynb` — notebook perhitungannya, dari baca dataset sampai simpan model.
- `model_regresi.py` — rumus regresinya, ditulis pakai Python murni.
- `hasil_perbandingan_regresi.csv` — tabel hasil perbandingan algoritma, keluar setelah notebook dijalankan.
- `model_regresi_hasil_panen.pkl` — model final hasil training, keluar setelah notebook dijalankan.

Tidak perlu install library tambahan, cukup Python 3 saja.

## Langkah menjalankan

1. Buka folder `regresi-hasil-panen` ini di VS Code.
2. Buka file `regresi_hasil_panen.ipynb`.
3. Pilih kernel Python 3 kalau ditanya.
4. Jalankan semua cell dari atas ke bawah, bisa pakai tombol Run All.
5. Lihat output tiap cell, tabel perbandingannya tersimpan di `hasil_perbandingan_regresi.csv`.
6. Cell terakhir melatih model final dan menyimpannya ke `model_regresi_hasil_panen.pkl`, sekalian contoh prediksi.

## Alur perhitungannya

Dataset dibaca, lalu dipisah jadi fitur X (8 kolom kondisi lahan) dan target y (`hasil_panen_ton`). Tiap fitur distandarisasi karena skala angkanya beda jauh. Setelah itu dibandingkan Linear Regression, Polynomial degree 1, 2, 3, dan Ridge beberapa alpha memakai 5-fold cross validation. Metriknya MAE dan RMSE dalam ton serta R2.

Hasilnya Polynomial degree 2 yang paling optimal, MAE 1,995 ton dan R2 0,9631. Model itu yang dilatih ulang memakai semua 300 data lalu disimpan sebagai pickle.
