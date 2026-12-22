# 00 — Ringkasan Proyek Data Warehouse & Business Intelligence

## A. Tujuan Tahapan
Dokumen ini menyajikan gambaran menyeluruh proyek Tugas Besar Mata Kuliah Data Warehouse & Business Intelligence (DWBI) pada studi kasus toko **handphonetiam** (`shop_id = 113813`), mulai dari perumusan masalah bisnis, pengumpulan data, perancangan star schema, implementasi ETL Pentaho, pemodelan data mining prediktif, hingga perancangan dashboard Business Intelligence.

## B. Tools dan Teknologi
- **Basis Data:** MySQL 8.0.30 (port `3307`, charset `utf8mb4`, engine `InnoDB`).
- **ETL:** Pentaho Data Integration (`Spoon.bat`, versi 10.2.0.0-222) + `mysql-connector-java-8.0.28.jar`.
- **Analisis & Data Mining:** Python 3.12 (`pandas`, `numpy`, `scikit-learn`, `pymysql`, `openpyxl`).
- **Visualisasi:** Power BI Desktop dan Tableau Desktop / Tableau Public (`1600 x 900` piksel).
- **Perancangan & Acuan:** Microsoft Excel (`DWBI_handphonetiam.xlsx`), SQL (`ddl_dw.sql`, `validasi_dw.sql`, `views_dashboard.sql`).

## C. Input
- Acuan tugas: [Instruksi Tugas Besar DWBI.pdf](../../01_instruksi/Instruksi%20Tugas%20Besar%20DWBI.pdf).
- Dataset utama: [Dataset tokopedia-product-reviews-2019.csv](../../02_data/utama/Dataset%20tokopedia-product-reviews-2019.csv) (`40.607` baris).
- Dataset pendukung: `alay.csv`, `positive.tsv`, `negative.tsv`, `subkategori_produk.csv`.

## D. Dasar Pertimbangan dan Pengambilan Keputusan
- **Pemilihan toko `handphonetiam` (`shop_id = 113813`):** Memiliki porsi ulasan keluhan (bintang 1–3) tertinggi di antara lima toko dengan jumlah ulasan terbanyak (`16,2%` atau `521` dari `3.226` ulasan), sehingga relevan untuk analisis peningkatan kepuasan pelanggan.
- **Perspektif Balanced Scorecard:** Memilih **Pelanggan (Customer)** karena dataset hanya memuat ulasan, rating, dan unit terjual produk tanpa data harga, biaya, maupun tanggal transaksi.
- **Grain tanpa dimensi waktu:** Dataset tidak memiliki kolom tanggal ulasan, sehingga grain ditetapkan pada **1 baris `fact_ulasan` = 1 ulasan**.

## E. Langkah-Langkah Pengerjaan
1. Penataan struktur folder proyek (`01_instruksi` hingga `07_laporan`) dan pemeriksaan kesesuaian rancangan awal terhadap PDF instruksi.
2. Perbaikan logika transformasi teks (pembuatan `lexicon_override.csv` untuk `1.142` kata konflik InSet, `alay_override.csv`, perbaikan negasi dan 6 flag keluhan).
3. Implementasi DDL MySQL (`ddl_dw.sql`) dan pipeline ETL Pentaho (`job_etl_dw.kjb` + 5 file `.ktr`).
4. Validasi Data Warehouse (`validasi_dw.sql`) terhadap jumlah baris, integritas FK, duplikasi, dan 5 nilai KPI.
5. Pelatihan model klasifikasi keluhan (`train_klasifikasi_keluhan.py`) dan penyimpanan hasil ke tabel `dm_evaluasi_model` serta `dm_prediksi_keluhan`.
6. Pembuatan 5 SQL view (`views_dashboard.sql`), panduan Power BI, dan workbook Tableau (`.twbx`).

## F. Output dan Hasil
- **Data Warehouse (`dw_handphonetiam`):** `dim_toko` (`1`), `dim_subkategori` (`10`), `dim_produk` (`291`), `dim_rating` (`5`), `fact_ulasan` (`3.226`).
- **5 KPI Aktual (semua berstatus Tidak Tercapai terhadap target usulan):**
  - `KPI-1` Rata-rata rating: `4,32` (target `>= 4,50`)
  - `KPI-2` Ulasan puas (bintang 4–5): `83,8%` (target `>= 90,0%`)
  - `KPI-3` Ulasan parah (bintang 1–2): `7,9%` (target `<= 5,0%`)
  - `KPI-4` Produk (min. 20 ulasan) rating `>= 4,5`: `31,0%` (target `>= 70,0%`)
  - `KPI-5` Unit terjual dari produk rating `>= 4,5`: `29,4%` (target `>= 60,0%`)
- **Data Mining Terbaik:** `Logistic Regression (balanced)` dengan `F1 = 0,5878`, `Recall = 0,7404`, `Precision = 0,4873` (`TN=461, FP=81, FN=27, TP=77`).

## G. Validasi dan Pengujian
Seluruh artefak database, ETL, data mining, dan SQL view telah diuji langsung terhadap MySQL port `3307`. Pengujian visual dashboard `.twbx` di Tableau, publikasi tautan online, serta penyusunan laporan PDF akhir masih memerlukan konfirmasi dan kelengkapan dari tim.

## H. Kendala dan Penanganan
- Konflik 1.142 kata InSet yang sebelumnya dirata-rata (misalnya `bagus` menjadi `-1`) ditangani dengan `lexicon_override.csv`.
- Salah-peta kamus slang (`brg -> bareng`, `dah -> deh`) ditangani dengan `alay_override.csv`.
- Error path `%20` dan Rhino `java.lang.String.replace` di Pentaho `fact_ulasan.ktr` ditangani dengan `URLDecoder` dan `String(line)`.
- Kendala koneksi MySQL Connector/NET di Power BI Desktop ditangani dengan penyediaan opsi alternatif Tableau `.twbx` berbasis ekspor CSV dari 5 SQL view.

## I. Kesimpulan Tahapan
Seluruh fondasi teknis DWBI (Data Warehouse, ETL, Data Mining, dan artefak Dashboard) telah terbangun dan konsisten. Tahap selanjutnya adalah verifikasi visual akhir di Tableau/Power BI, publikasi tautan online, serta penyusunan laporan PDF dan pembagian tugas 4 anggota.

## J. Bukti Pengerjaan
- Ringkasan status dan hal yang perlu dikonfirmasi: [catatan_proyek.md](../catatan_proyek.md).
- Indeks dokumentasi lengkap: [07_laporan/README.md](../README.md).
