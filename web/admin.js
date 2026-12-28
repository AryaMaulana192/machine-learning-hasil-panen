// Halaman admin: ambil ringkasan dari /api/admin/ringkasan lalu tampilkan.
function formatAngka(nilai) {
  return nilai.toLocaleString("id-ID", { maximumFractionDigits: 4 });
}

function teksAman(nilai) {
  return String(nilai)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function buatTabel(kolom, baris) {
  let html = '<table class="tabel"><thead><tr>';
  for (const judul of kolom) html += "<th>" + judul + "</th>";
  html += "</tr></thead><tbody>";
  for (const isi of baris) {
    html += '<tr class="' + (isi.dipakai ? "baris-dipakai" : "") + '">';
    for (const sel of isi.sel) html += "<td>" + sel + "</td>";
    html += "</tr>";
  }
  return '<div class="tabel-wrap">' + html + "</tbody></table></div>";
}

async function muatRingkasan() {
  const responsMe = await fetch("/api/me");
  if (responsMe.ok) {
    const saya = await responsMe.json();
    document.getElementById("info-pengguna").textContent =
      "Login sebagai " + saya.username + " (" + saya.peran + ")";
  }

  const respons = await fetch("/api/admin/ringkasan");
  if (!respons.ok) {
    document.querySelector("main").innerHTML =
      '<section class="kartu"><p>Halaman ini hanya untuk admin.</p></section>';
    return;
  }
  const data = await respons.json();

  document.getElementById("ringkasan-dataset").innerHTML =
    '<div class="hasil-blok"><span class="hasil-label">Jumlah data</span>' +
    '<span class="hasil-nilai">' + data.jumlah_data + '</span>' +
    '<span class="hasil-sub">' + data.jumlah_fitur + " fitur, target hasil_panen_ton</span></div>" +
    '<div class="hasil-blok"><span class="hasil-label">Rata-rata hasil panen</span>' +
    '<span class="hasil-nilai">' + formatAngka(data.rata_rata_hasil_ton) + ' ton</span>' +
    '<span class="hasil-sub">Rendah ' + data.jumlah_label.Rendah +
    " data, Sedang " + data.jumlah_label.Sedang +
    " data, Tinggi " + data.jumlah_label.Tinggi + " data</span></div>";

  document.getElementById("rata-rata-fitur").innerHTML = buatTabel(
    ["Fitur", "Rata-rata"],
    Object.entries(data.rata_rata_fitur).map(([fitur, nilai]) => ({
      sel: [fitur, formatAngka(nilai)],
    }))
  );

  const db = data.database || {};
  const namaMode =
    db.mode === "supabase" ? "Supabase" : db.mode === "mysql" ? "MySQL" : "File lokal";
  document.getElementById("ringkasan-database").innerHTML =
    '<div class="hasil-blok"><span class="hasil-label">Penyimpanan</span>' +
    '<span class="hasil-nilai">' + namaMode + '</span>' +
    '<span class="hasil-sub">' + teksAman(db.error || (db.mode === "file-lokal"
      ? "database belum diisi, akun disimpan di file lokal"
      : "akun dan riwayat prediksi tersimpan di database")) + '</span></div>' +
    '<div class="hasil-blok"><span class="hasil-label">Akun terdaftar</span>' +
    '<span class="hasil-nilai">' + (db.jumlah_pengguna || 0) + '</span>' +
    '<span class="hasil-sub">' + (db.jumlah_prediksi || 0) + ' prediksi tersimpan</span></div>';

  const akun = db.pengguna_terdaftar || [];
  document.getElementById("akun-terdaftar").innerHTML = akun.length
    ? buatTabel(
        ["Username", "Peran", "Waktu daftar", "Jumlah prediksi", "Prediksi terakhir"],
        akun.map((b) => ({
          sel: [
            teksAman(b.username),
            teksAman(b.peran),
            teksAman(b.created_at || "-"),
            b.jumlah_prediksi || 0,
            teksAman(b.prediksi_terakhir || "belum pernah"),
          ],
        }))
      )
    : '<p class="keterangan">Belum ada akun user yang terdaftar di database.</p>';

  const riwayat = db.riwayat_terbaru || [];
  document.getElementById("riwayat-prediksi").innerHTML = riwayat.length
    ? buatTabel(
        [
          "Waktu", "Pengguna", "Curah hujan (mm)", "Suhu (°C)",
          "Kelembapan (%)", "pH tanah", "Pupuk (kg/ha)",
          "Luas lahan (ha)", "Umur tanam (hari)", "Matahari (jam)",
          "Kategori", "Peluang R/S/T (%)", "Perkiraan", "Cluster",
        ],
        riwayat.map((b) => ({
          sel: [
            teksAman(b.created_at),
            teksAman(b.username),
            formatAngka(b.curah_hujan_mm),
            formatAngka(b.suhu_rata_rata_c),
            formatAngka(b.kelembapan_persen),
            formatAngka(b.ph_tanah),
            formatAngka(b.pupuk_kg_per_ha),
            formatAngka(b.luas_lahan_ha),
            formatAngka(b.umur_tanam_hari),
            formatAngka(b.intensitas_matahari_jam),
            teksAman(b.kategori),
            formatAngka(b.peluang_rendah) + " / " +
              formatAngka(b.peluang_sedang) + " / " +
              formatAngka(b.peluang_tinggi),
            formatAngka(b.perkiraan_ton) + " ton",
            teksAman(b.nama_cluster),
          ],
        }))
      )
    : '<p class="keterangan">Belum ada riwayat prediksi yang tersimpan.</p>';

  document.getElementById("tabel-klasifikasi").innerHTML = buatTabel(
    ["Algoritma", "Akurasi", "F1 macro", "Keterangan"],
    data.klasifikasi.map((b) => ({
      dipakai: b.dipakai,
      sel: [b.algoritma, formatAngka(b.akurasi) + "%", formatAngka(b.f1_macro),
            b.dipakai ? "dipakai di aplikasi" : ""],
    }))
  );

  document.getElementById("tabel-regresi").innerHTML = buatTabel(
    ["Algoritma", "MAE (ton)", "RMSE", "R2", "Keterangan"],
    data.regresi.map((b) => ({
      dipakai: b.dipakai,
      sel: [b.algoritma, formatAngka(b.mae), formatAngka(b.rmse), formatAngka(b.r2),
            b.dipakai ? "dipakai di aplikasi" : ""],
    }))
  );

  document.getElementById("tabel-clustering").innerHTML = buatTabel(
    ["Jumlah cluster (k)", "Silhouette", "Keterangan"],
    data.clustering.map((b) => ({
      dipakai: b.dipakai,
      sel: [b.k, formatAngka(b.silhouette), b.dipakai ? "dipakai di aplikasi" : ""],
    }))
  );

  document.getElementById("profil-cluster").innerHTML = buatTabel(
    ["Cluster", "Nama kelompok", "Jumlah data", "Rata-rata hasil"],
    data.profil_cluster.map((b) => ({
      sel: [b.cluster, b.nama, b.jumlah_data, formatAngka(b.rata_rata_hasil_ton) + " ton"],
    }))
  );
}

document.getElementById("tombol-logout").addEventListener("click", async () => {
  await fetch("/api/logout", { method: "POST" });
  window.location.href = "/admin";
});

muatRingkasan();
