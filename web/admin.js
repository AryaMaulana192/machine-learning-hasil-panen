// Halaman admin: ambil ringkasan dari /api/admin/ringkasan lalu tampilkan.
function formatAngka(nilai) {
  return nilai.toLocaleString("id-ID", { maximumFractionDigits: 4 });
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
  return html + "</tbody></table>";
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
