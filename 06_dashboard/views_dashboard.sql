-- SQL Views untuk Dashboard Power BI (dw_handphonetiam)
-- Catatan: unit_terjual diambil di level produk (dim_produk), tidak dijumlah dari fact_ulasan.

-- 1. View KPI Ringkasan (terpisah dari filter subkategori)
CREATE OR REPLACE VIEW vw_kpi_ringkasan AS
SELECT
  ROUND(u.avg_rating, 2) AS kpi1_rata_rating,
  4.50 AS kpi1_target,
  CASE WHEN u.avg_rating >= 4.50 THEN 'Tercapai' ELSE 'Tidak Tercapai' END AS kpi1_status,

  ROUND(u.pct_puas, 1) AS kpi2_persen_puas,
  90.0 AS kpi2_target,
  CASE WHEN u.pct_puas >= 90.0 THEN 'Tercapai' ELSE 'Tidak Tercapai' END AS kpi2_status,

  ROUND(u.pct_parah, 1) AS kpi3_persen_parah,
  5.0 AS kpi3_target,
  CASE WHEN u.pct_parah <= 5.0 THEN 'Tercapai' ELSE 'Tidak Tercapai' END AS kpi3_status,

  ROUND(p4.pct_produk_45, 1) AS kpi4_persen_produk_45,
  70.0 AS kpi4_target,
  CASE WHEN p4.pct_produk_45 >= 70.0 THEN 'Tercapai' ELSE 'Tidak Tercapai' END AS kpi4_status,

  ROUND(p5.pct_unit_45, 1) AS kpi5_persen_unit_45,
  60.0 AS kpi5_target,
  CASE WHEN p5.pct_unit_45 >= 60.0 THEN 'Tercapai' ELSE 'Tidak Tercapai' END AS kpi5_status,

  u.total_ulasan
FROM (
  SELECT
    COUNT(*) AS total_ulasan,
    AVG(nilai_rating) AS avg_rating,
    100.0 * SUM(flag_puas) / SUM(jumlah_ulasan) AS pct_puas,
    100.0 * SUM(flag_parah) / SUM(jumlah_ulasan) AS pct_parah
  FROM fact_ulasan
) u
CROSS JOIN (
  SELECT 100.0 * SUM(CASE WHEN avg_r >= 4.5 THEN 1 ELSE 0 END) / COUNT(*) AS pct_produk_45
  FROM (
    SELECT produk_key, AVG(nilai_rating) AS avg_r
    FROM fact_ulasan
    GROUP BY produk_key
    HAVING COUNT(*) >= 20
  ) t
) p4
CROSS JOIN (
  SELECT 100.0 * SUM(CASE WHEN t.avg_r >= 4.5 THEN p.unit_terjual ELSE 0 END) / SUM(p.unit_terjual) AS pct_unit_45
  FROM dim_produk p
  JOIN (
    SELECT produk_key, AVG(nilai_rating) AS avg_r
    FROM fact_ulasan
    GROUP BY produk_key
  ) t ON p.produk_key = t.produk_key
) p5;

-- 2. View Ulasan per Subkategori & Tingkat Kepuasan (untuk Stacked Bar & Donut)
CREATE OR REPLACE VIEW vw_ulasan_subkategori AS
SELECT
  s.nama_subkategori AS subkategori,
  r.tingkat AS tingkat_kepuasan,
  COUNT(*) AS jumlah_ulasan
FROM fact_ulasan f
JOIN dim_subkategori s ON f.subkategori_key = s.subkategori_key
JOIN dim_rating r ON f.rating_key = r.rating_key
GROUP BY s.nama_subkategori, r.tingkat;

-- 3. View Jenis Keluhan (termasuk keluhan tersembunyi pada bintang 4-5)
CREATE OR REPLACE VIEW vw_jenis_keluhan AS
SELECT 'Rusak / tidak berfungsi' AS jenis_keluhan,
  SUM(CASE WHEN flag_keluhan = 1 THEN f_rusak ELSE 0 END) AS keluhan_bintang_1_3,
  SUM(CASE WHEN flag_keluhan = 0 THEN f_rusak ELSE 0 END) AS tersembunyi_bintang_4_5
FROM fact_ulasan
UNION ALL
SELECT 'Tidak sesuai / salah kirim',
  SUM(CASE WHEN flag_keluhan = 1 THEN f_tidak_sesuai ELSE 0 END),
  SUM(CASE WHEN flag_keluhan = 0 THEN f_tidak_sesuai ELSE 0 END)
FROM fact_ulasan
UNION ALL
SELECT 'Kualitas rendah',
  SUM(CASE WHEN flag_keluhan = 1 THEN f_kualitas ELSE 0 END),
  SUM(CASE WHEN flag_keluhan = 0 THEN f_kualitas ELSE 0 END)
FROM fact_ulasan
UNION ALL
SELECT 'Pengiriman lambat',
  SUM(CASE WHEN flag_keluhan = 1 THEN f_lambat ELSE 0 END),
  SUM(CASE WHEN flag_keluhan = 0 THEN f_lambat ELSE 0 END)
FROM fact_ulasan
UNION ALL
SELECT 'Kemasan buruk',
  SUM(CASE WHEN flag_keluhan = 1 THEN f_kemasan ELSE 0 END),
  SUM(CASE WHEN flag_keluhan = 0 THEN f_kemasan ELSE 0 END)
FROM fact_ulasan
UNION ALL
SELECT 'Layanan penjual',
  SUM(CASE WHEN flag_keluhan = 1 THEN f_layanan ELSE 0 END),
  SUM(CASE WHEN flag_keluhan = 0 THEN f_layanan ELSE 0 END)
FROM fact_ulasan;

-- 4. View Prioritas Produk (unit_terjual di level produk, tidak dijumlah dari fakta)
CREATE OR REPLACE VIEW vw_prioritas_produk AS
SELECT
  p.product_id,
  p.nama_produk AS produk,
  s.nama_subkategori AS subkategori,
  COUNT(f.ulasan_key) AS ulasan,
  ROUND(AVG(f.nilai_rating), 2) AS rating,
  SUM(f.flag_keluhan) AS keluhan,
  p.unit_terjual
FROM dim_produk p
JOIN fact_ulasan f ON p.produk_key = f.produk_key
JOIN dim_subkategori s ON f.subkategori_key = s.subkategori_key
GROUP BY p.produk_key, p.product_id, p.nama_produk, s.nama_subkategori, p.unit_terjual;

-- 5. View Ringkasan Data Mining
CREATE OR REPLACE VIEW vw_ringkasan_dm AS
SELECT
  model_name,
  CASE WHEN is_baseline = 1 THEN 'Baseline' ELSE 'Model' END AS tipe,
  ROUND(accuracy * 100, 1) AS accuracy_pct,
  ROUND(precision_keluhan * 100, 1) AS precision_pct,
  ROUND(recall_keluhan * 100, 1) AS recall_pct,
  ROUND(f1_keluhan * 100, 1) AS f1_pct,
  tn, fp, fn, tp,
  CASE WHEN is_best = 1 THEN 'Terbaik' ELSE '' END AS status_model
FROM dm_evaluasi_model;
