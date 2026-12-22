-- Validasi Data Warehouse dw_handphonetiam

-- 1. Jumlah baris per tabel
SELECT 'dim_toko' AS tabel, COUNT(*) AS jumlah_baris FROM dim_toko
UNION ALL SELECT 'dim_subkategori', COUNT(*) FROM dim_subkategori
UNION ALL SELECT 'dim_produk', COUNT(*) FROM dim_produk
UNION ALL SELECT 'dim_rating', COUNT(*) FROM dim_rating
UNION ALL SELECT 'fact_ulasan', COUNT(*) FROM fact_ulasan;

-- 2. Cek Foreign Key kosong (harus 0 semua)
SELECT
  SUM(produk_key IS NULL) AS fk_produk_null,
  SUM(subkategori_key IS NULL) AS fk_subkategori_null,
  SUM(toko_key IS NULL) AS fk_toko_null,
  SUM(rating_key IS NULL) AS fk_rating_null
FROM fact_ulasan;

-- 3. Cek duplikat key (harus 0 baris)
SELECT 'dup_ulasan' AS cek, COUNT(*) - COUNT(DISTINCT ulasan_key) AS jumlah_duplikat FROM fact_ulasan
UNION ALL SELECT 'dup_produk', COUNT(*) - COUNT(DISTINCT product_id) FROM dim_produk
UNION ALL SELECT 'dup_subkategori', COUNT(*) - COUNT(DISTINCT nama_subkategori) FROM dim_subkategori
UNION ALL SELECT 'dup_toko', COUNT(*) - COUNT(DISTINCT shop_id) FROM dim_toko;

-- 4. Cek 5 KPI (bandingkan dengan acuan)
SELECT
  ROUND(AVG(nilai_rating), 2) AS kpi1_rata_rating,
  ROUND(100.0 * SUM(flag_puas) / SUM(jumlah_ulasan), 1) AS kpi2_persen_puas,
  ROUND(100.0 * SUM(flag_parah) / SUM(jumlah_ulasan), 1) AS kpi3_persen_parah
FROM fact_ulasan;

SELECT
  ROUND(100.0 * SUM(CASE WHEN avg_rating >= 4.5 THEN 1 ELSE 0 END) / COUNT(*), 1) AS kpi4_persen_produk_45
FROM (
  SELECT f.produk_key, COUNT(*) AS jml_ulasan, AVG(f.nilai_rating) AS avg_rating
  FROM fact_ulasan f
  GROUP BY f.produk_key
  HAVING COUNT(*) >= 20
) t;

SELECT
  ROUND(100.0 * SUM(CASE WHEN t.avg_rating >= 4.5 THEN p.unit_terjual ELSE 0 END) / SUM(p.unit_terjual), 1) AS kpi5_persen_unit_45
FROM dim_produk p
JOIN (
  SELECT produk_key, AVG(nilai_rating) AS avg_rating
  FROM fact_ulasan
  GROUP BY produk_key
) t ON p.produk_key = t.produk_key;
