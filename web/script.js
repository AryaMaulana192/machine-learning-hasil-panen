// Tampilkan siapa yang login. Tautan halaman admin hanya muncul
// kalau yang login adalah admin.
async function muatPengguna() {
  const respons = await fetch("/api/me");
  if (!respons.ok) {
    window.location.href = "/login";
    return;
  }
  const saya = await respons.json();
  document.getElementById("info-pengguna").textContent =
    "Login sebagai " + saya.username + " (" + saya.peran + ")";
  if (saya.peran === "admin") {
    document.getElementById("tautan-admin").hidden = false;
  }
}

document.getElementById("tombol-logout").addEventListener("click", async () => {
  await fetch("/api/logout", { method: "POST" });
  window.location.href = "/login";
});

muatPengguna();

// Kirim isian form ke /api/predict, lalu tampilkan hasilnya.
const form = document.getElementById("form-prediksi");
const tombol = document.getElementById("tombol-prediksi");
const bagianHasil = document.getElementById("hasil");

function formatAngka(nilai) {
  return nilai.toLocaleString("id-ID", { maximumFractionDigits: 2 });
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  tombol.disabled = true;
  tombol.textContent = "Menghitung...";

  const data = {};
  for (const [nama, nilai] of new FormData(form).entries()) {
    data[nama] = parseFloat(nilai);
  }

  try {
    const respons = await fetch("/api/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });
    const hasil = await respons.json();
    if (!respons.ok) {
      alert(hasil.error || "Terjadi kesalahan");
      return;
    }

    document.getElementById("hasil-kategori").textContent = hasil.kategori;
    document.getElementById("hasil-ton").textContent = formatAngka(hasil.perkiraan_ton);
    document.getElementById("hasil-cluster").textContent =
      "Cluster " + hasil.cluster + " — " + hasil.nama_cluster;

    const daftar = document.getElementById("daftar-peluang");
    daftar.innerHTML = "";
    for (const kategori of ["Rendah", "Sedang", "Tinggi"]) {
      const peluang = hasil.peluang[kategori] || 0;
      const baris = document.createElement("div");
      baris.className = "baris-peluang";
      baris.innerHTML =
        "<span>" + kategori + "</span>" +
        '<div class="batang"><div class="batang-isi" style="width:' + peluang + '%"></div></div>' +
        "<span>" + formatAngka(peluang) + "%</span>";
      daftar.appendChild(baris);
    }

    const peringatan = document.getElementById("peringatan");
    peringatan.innerHTML = "";
    for (const pesan of hasil.peringatan) {
      const p = document.createElement("p");
      p.textContent = pesan;
      peringatan.appendChild(p);
    }

    bagianHasil.hidden = false;
    bagianHasil.scrollIntoView({ behavior: "smooth", block: "nearest" });
  } catch (error) {
    alert("Tidak bisa menghubungi server: " + error.message);
  } finally {
    tombol.disabled = false;
    tombol.textContent = "Prediksi Hasil Panen";
  }
});
