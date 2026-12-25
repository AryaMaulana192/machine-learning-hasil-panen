-- Skema database machine learning hasil panen.
-- Buat databasenya dulu, contoh di phpMyAdmin / TiDB SQL Editor:
--   CREATE DATABASE machine_learning_hasil_panen;
--   USE machine_learning_hasil_panen;
-- lalu jalankan isi file ini. Aman dijalankan ulang karena
-- memakai CREATE TABLE IF NOT EXISTS, data lama tidak dihapus.

CREATE TABLE IF NOT EXISTS users (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(30) NOT NULL UNIQUE,
    password_hash BINARY(32) NOT NULL,
    salt BINARY(16) NOT NULL,
    peran ENUM('user', 'admin') NOT NULL DEFAULT 'user',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS predictions (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id BIGINT UNSIGNED NULL,
    username VARCHAR(30) NOT NULL,
    curah_hujan_mm DECIMAL(12, 4) NOT NULL,
    suhu_rata_rata_c DECIMAL(12, 4) NOT NULL,
    kelembapan_persen DECIMAL(12, 4) NOT NULL,
    ph_tanah DECIMAL(12, 4) NOT NULL,
    pupuk_kg_per_ha DECIMAL(12, 4) NOT NULL,
    luas_lahan_ha DECIMAL(12, 4) NOT NULL,
    umur_tanam_hari DECIMAL(12, 4) NOT NULL,
    intensitas_matahari_jam DECIMAL(12, 4) NOT NULL,
    kategori VARCHAR(20) NOT NULL,
    peluang_rendah DECIMAL(6, 2) NOT NULL,
    peluang_sedang DECIMAL(6, 2) NOT NULL,
    peluang_tinggi DECIMAL(6, 2) NOT NULL,
    perkiraan_ton DECIMAL(12, 2) NOT NULL,
    cluster_id INT NOT NULL,
    nama_cluster VARCHAR(100) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_predictions_user_id (user_id),
    INDEX idx_predictions_created_at (created_at),
    CONSTRAINT fk_predictions_user
        FOREIGN KEY (user_id) REFERENCES users(id)
        ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
