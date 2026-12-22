CREATE DATABASE IF NOT EXISTS dw_handphonetiam CHARACTER SET utf8mb4;
USE dw_handphonetiam;

CREATE TABLE dim_toko (
    toko_key INT PRIMARY KEY,
    shop_id BIGINT NOT NULL UNIQUE,
    nama_toko VARCHAR(100) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE dim_produk (
    produk_key INT PRIMARY KEY,
    product_id BIGINT NOT NULL UNIQUE,
    nama_produk VARCHAR(255) NOT NULL,
    url VARCHAR(500),
    unit_terjual INT
) ENGINE=InnoDB;

CREATE TABLE dim_subkategori (
    subkategori_key INT PRIMARY KEY,
    nama_subkategori VARCHAR(60) NOT NULL UNIQUE
) ENGINE=InnoDB;

CREATE TABLE dim_rating (
    rating_key SMALLINT PRIMARY KEY,
    rating SMALLINT NOT NULL CHECK (rating BETWEEN 1 AND 5),
    label_kepuasan VARCHAR(20) NOT NULL,
    tingkat VARCHAR(30) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE fact_ulasan (
    ulasan_key INT PRIMARY KEY,
    produk_key INT NOT NULL,
    subkategori_key INT NOT NULL,
    toko_key INT NOT NULL,
    rating_key SMALLINT NOT NULL,
    teks_ulasan TEXT,
    jumlah_ulasan SMALLINT NOT NULL DEFAULT 1,
    nilai_rating SMALLINT NOT NULL,
    flag_puas SMALLINT NOT NULL,
    flag_parah SMALLINT NOT NULL,
    flag_keluhan SMALLINT NOT NULL,
    skor_inset DECIMAL(8,2),
    f_rusak SMALLINT NOT NULL DEFAULT 0,
    f_tidak_sesuai SMALLINT NOT NULL DEFAULT 0,
    f_kualitas SMALLINT NOT NULL DEFAULT 0,
    f_lambat SMALLINT NOT NULL DEFAULT 0,
    f_layanan SMALLINT NOT NULL DEFAULT 0,
    f_kemasan SMALLINT NOT NULL DEFAULT 0,
    INDEX idx_fact_produk (produk_key),
    INDEX idx_fact_rating (rating_key),
    FOREIGN KEY (produk_key) REFERENCES dim_produk(produk_key),
    FOREIGN KEY (subkategori_key) REFERENCES dim_subkategori(subkategori_key),
    FOREIGN KEY (toko_key) REFERENCES dim_toko(toko_key),
    FOREIGN KEY (rating_key) REFERENCES dim_rating(rating_key)
) ENGINE=InnoDB;