# 11 — Integrasi Hasil Data Mining ke MySQL

## A. Tujuan Tahapan
Tahap ini mengintegrasikan hasil evaluasi model dan prediksi data uji ke dalam database MySQL `dw_handphonetiam` pada tabel baru tanpa mengubah struktur maupun isi tabel *star schema* yang sudah ada.

## B. Tools dan Teknologi
- **Python (`pymysql`)** di dalam [train_klasifikasi_keluhan.py](../../05_data_mining/train_klasifikasi_keluhan.py).
- **MySQL 8.0.30** (port `3307`, database `dw_handphonetiam`, engine `InnoDB`, charset `utf8mb4`).

## C. Input
- DataFrame hasil evaluasi 4 model (`eval_df`) dan prediksi `646` ulasan data uji (`test_df`).

## D. Dasar Pertimbangan dan Pengambilan Keputusan
1. **Isolasi Tabel Baru:** Sesuai aturan kerja, tabel `dim_*` dan `fact_ulasan` tidak dimodifikasi agar integritas ETL Pentaho tetap terjaga. Hasil Data Mining disimpan ke dua tabel terpisah: `dm_evaluasi_model` dan `dm_prediksi_keluhan`.
2. **Penyimpanan Data Uji Saja (`646` baris) pada `dm_prediksi_keluhan`:** Menghindari bias evaluasi dari data latih saat hasil prediksi ditampilkan atau dianalisis.

## E. Langkah-Langkah Pengerjaan
1. Skrip `train_klasifikasi_keluhan.py` mengeksekusi `DROP TABLE IF EXISTS` dan `CREATE TABLE` untuk:
   - **`dm_evaluasi_model`**: `id` (PK), `model_name`, `is_baseline`, `accuracy`, `precision_keluhan`, `recall_keluhan`, `f1_keluhan`, `tn`, `fp`, `fn`, `tp`, `is_best`.
   - **`dm_prediksi_keluhan`**: `ulasan_key` (PK), `produk_key`, `subkategori_key`, `flag_keluhan_aktual`, `prediksi_keluhan`, `skor_kepercayaan` (probabilitas kelas 1), `model_terbaik`.
2. Menyisipkan seluruh baris menggunakan `cur.executemany(...)` dan `conn.commit()`.
3. Membuat SQL view `vw_ringkasan_dm` di `views_dashboard.sql` agar tabel evaluasi siap dikonsumsi Power BI dan Tableau.

## F. Output dan Hasil
- `dm_evaluasi_model`: **`4` baris** (1 baseline + 3 model klasifikasi).
- `dm_prediksi_keluhan`: **`646` baris** (`104` keluhan aktual, `158` diprediksi keluhan oleh Logistic Regression: `TP=77` + `FP=81`).

## G. Validasi dan Pengujian
Verifikasi langsung pada MySQL port `3307`:
```powershell
mysql -u root -P 3307 -D dw_handphonetiam -e "SELECT * FROM dm_evaluasi_model; SELECT COUNT(*) AS total_prediksi, SUM(flag_keluhan_aktual) AS aktual_keluhan, SUM(prediksi_keluhan) AS pred_keluhan FROM dm_prediksi_keluhan;"
```
Menghasilkan `4` baris evaluasi dan `total_prediksi=646`, `aktual_keluhan=104`, `pred_keluhan=158`.

## H. Kendala dan Penanganan
Tidak ada kendala teknis pada proses penyimpanan ke MySQL.

## I. Kesimpulan Tahapan
Hasil pemodelan prediktif telah terintegrasi penuh ke dalam database Data Warehouse dan siap divisualisasikan pada dashboard Business Intelligence.

## J. Bukti Pengerjaan
- Bagian penyimpanan MySQL pada [train_klasifikasi_keluhan.py](../../05_data_mining/train_klasifikasi_keluhan.py).
- View `vw_ringkasan_dm` pada [views_dashboard.sql](../../06_dashboard/views_dashboard.sql).
