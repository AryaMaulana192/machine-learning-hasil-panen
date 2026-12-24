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

// Parallax halus: isi hero bergerak lebih lambat dari scroll.
const heroIsi = document.querySelector(".hero-isi");
if (heroIsi && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
  window.addEventListener("scroll", () => {
    const geser = Math.min(window.scrollY, 430);
    heroIsi.style.transform = "translateY(" + geser * 0.28 + "px)";
    heroIsi.style.opacity = String(1 - geser / 560);
  }, { passive: true });
}

// Banner panen muncul saat masuk layar.
const banner = document.querySelector(".banner-panen");
if (banner && "IntersectionObserver" in window) {
  banner.classList.add("siap-muncul");
  new IntersectionObserver((entri, pengamat) => {
    for (const e of entri) {
      if (e.isIntersecting) {
        e.target.classList.add("sudah-muncul");
        pengamat.disconnect();
      }
    }
  }, { threshold: 0.18 }).observe(banner);
}

// Efek kartu 3D mengikuti gerakan mouse (hanya di layar lebar).
if (window.matchMedia("(min-width: 821px) and (hover: hover)").matches) {
  for (const kartu of document.querySelectorAll(".kartu")) {
    kartu.addEventListener("mousemove", (event) => {
      const kotak = kartu.getBoundingClientRect();
      const x = (event.clientX - kotak.left) / kotak.width - 0.5;
      const y = (event.clientY - kotak.top) / kotak.height - 0.5;
      kartu.style.transform =
        "rotateY(" + x * 5 + "deg) rotateX(" + -y * 5 + "deg) translateY(-3px)";
    });
    kartu.addEventListener("mouseleave", () => {
      kartu.style.transform = "";
    });
  }
}

// Angka perkiraan ton naik bertahap, biar hasil terasa hidup.
function animasiAngka(elemen, tujuan) {
  const mulai = performance.now();
  const durasi = 900;
  function langkah(sekarang) {
    const kemajuan = Math.min((sekarang - mulai) / durasi, 1);
    const melambat = 1 - Math.pow(1 - kemajuan, 3);
    elemen.textContent = formatAngka(tujuan * melambat);
    if (kemajuan < 1) requestAnimationFrame(langkah);
  }
  requestAnimationFrame(langkah);
}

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

    const elemenKategori = document.getElementById("hasil-kategori");
    elemenKategori.textContent = hasil.kategori;
    elemenKategori.style.color =
      hasil.kategori === "Tinggi" ? "#1b5e20" :
      hasil.kategori === "Sedang" ? "#e65100" : "#b71c1c";
    animasiAngka(document.getElementById("hasil-ton"), hasil.perkiraan_ton);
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
        '<div class="batang"><div class="batang-isi"></div></div>' +
        "<span>" + formatAngka(peluang) + "%</span>";
      daftar.appendChild(baris);
      // lebar batang diisi setelah tampil, supaya animasinya kelihatan
      requestAnimationFrame(() => {
        baris.querySelector(".batang-isi").style.width = peluang + "%";
      });
    }

    const peringatan = document.getElementById("peringatan");
    peringatan.innerHTML = "";
    for (const pesan of hasil.peringatan) {
      const p = document.createElement("p");
      p.textContent = pesan;
      peringatan.appendChild(p);
    }

    bagianHasil.hidden = false;
    bagianHasil.classList.remove("bergerak");
    void bagianHasil.offsetWidth; // mulai ulang animasi hasil
    bagianHasil.classList.add("bergerak");
    bagianHasil.scrollIntoView({ behavior: "smooth", block: "nearest" });
  } catch (error) {
    alert("Tidak bisa menghubungi server: " + error.message);
  } finally {
    tombol.disabled = false;
    tombol.textContent = "Prediksi Hasil Panen";
  }
});
