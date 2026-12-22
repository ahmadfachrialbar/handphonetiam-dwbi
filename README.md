# Tugas Besar Data Warehouse & Business Intelligence (DWBI)

## 1. Judul Proyek
**Implementasi Data Warehouse, Analisis Keluhan Pelanggan Berbasis Teks, dan Dashboard Business Intelligence pada Toko `handphonetiam` (`shop_id = 113813`)**

## 2. Deskripsi Proyek
Proyek ini membangun sistem *end-to-end* Data Warehouse dan Business Intelligence (DWBI) untuk mengevaluasi kepuasan pelanggan dan mengidentifikasi prioritas perbaikan produk pada toko **handphonetiam** (`shop_id = 113813`) di Tokopedia. Seluruh alur mencakup perumusan KPI berbasis Balanced Scorecard, pembersihan data dan normalisasi teks ulasan berbahasa Indonesia, pipeline ETL menggunakan **Pentaho Data Integration**, pemodelan *star schema* di **MySQL 8.0**, klasifikasi prediktif keluhan pelanggan menggunakan **Python (`scikit-learn`)**, serta penyajian dashboard analitik di **Power BI** dan **Tableau**.

## 3. Latar Belakang
Ulasan pelanggan pada e-commerce menyimpan informasi penting mengenai kualitas produk, ketepatan pengiriman, dan layanan penjual. Namun, data ulasan mentah masih tersebar dalam teks tidak terstruktur dengan bahasa slang, entitas HTML, serta format kolom penjualan yang belum seragam (`rb`, `broken`), sehingga pemilik toko belum memiliki ukuran kepuasan yang terstandar.

## 4. Permasalahan yang Diselesaikan
Pemilik toko `handphonetiam` belum memiliki gambaran terukur mengenai:
1. Pencapaian target kepuasan pelanggan dan tingkat keluhan saat ini.
2. Produk dan subkategori yang paling banyak memicu keluhan.
3. Jenis keluhan spesifik (rusak, salah kirim, kualitas rendah, pengiriman lambat, layanan, kemasan) termasuk *keluhan tersembunyi* pada ulasan bintang 4–5.
4. Prioritas pembenahan produk berdasarkan kombinasi jumlah keluhan dan volume unit terjual.

## 5. Tujuan Proyek
1. Menurunkan perspektif Balanced Scorecard menjadi lima *Key Performance Indicator* (KPI) yang terukur.
2. Merancang dan mengimplementasikan *star schema* di MySQL 8.0 serta pipeline ETL yang idempoten di Pentaho.
3. Membangun model klasifikasi teks untuk memprediksi ulasan keluhan (`rating <= 3`) tanpa kebocoran label.
4. Menyajikan dashboard satu halaman (`1600 x 900`) yang menjawab seluruh KPI beserta rekomendasi berbasis data.

## 6. Perspektif Balanced Scorecard
Proyek memilih perspektif **Pelanggan (Customer)** karena dataset hanya menyediakan atribut ulasan, rating, dan unit terjual produk (tidak tersedia data harga, biaya, maupun omzet untuk perspektif Keuangan).

## 7. Target Pengguna dan Kebutuhan Bisnis
- **Target Pengguna:** Pemilik toko `handphonetiam` sebagai pengambil keputusan utama *(asumsi karena dataset tidak memuat struktur organisasi)*.
- **Kebutuhan Bisnis:** Memantau status pencapaian 5 KPI, mengidentifikasi produk bermasalah bervolume penjualan tinggi, memetakan penyebab keluhan, serta mendeteksi keluhan secara dini dari teks ulasan.

## 8. Ruang Lingkup dan Batasan
- **Cakupan Data:** `3.226` ulasan dan `291` produk milik toko `handphonetiam` (`shop_id = 113813`).
- **Batasan Dataset:** Tidak terdapat kolom tanggal ulasan, harga, dan ID pembeli, sehingga tren waktu, omzet, pembelian ulang, dan *churn* tidak dapat dihitung. Star schema dibangun **tanpa dimensi waktu** dengan grain **1 baris `fact_ulasan` = 1 ulasan**.

## 9. Informasi Dataset
- **Dataset Utama:** [Dataset tokopedia-product-reviews-2019.csv](02_data/utama/Dataset%20tokopedia-product-reviews-2019.csv) — Sumber: Hugging Face (`https://huggingface.co/datasets/farhamu/tokopedia-product-reviews-2019`). Total penuh: `40.607` baris, `8` kolom, `158` toko, `3.664` produk, `5` kategori. Subset toko `113813`: `3.226` baris, `291` produk, `0` nilai kosong.
- **Dataset Pendukung (`02_data/pendukung/`):**
  - `alay.csv` (`15.006` baris, `4.331` slang unik) — normalisasi kata tidak baku.
  - `positive.tsv` (`3.609` kata) & `negative.tsv` (`6.609` kata) — kamus sentimen InSet (`9.074` kata unik, `1.142` kata konflik ditangani melalui `04_etl/lexicon_override.csv`).
  - `subkategori_produk.csv` (`291` produk dalam `10` subkategori) — pengelompokan produk yang di dataset mentah seluruhnya berlabel `handphone`.

## 10. Business Objective dan KPI
**Objective:** *Meningkatkan kepuasan pelanggan dan menurunkan keluhan pada toko handphonetiam.*

| Kode | KPI | Nilai Aktual | Target Usulan | Status |
|---|---|---:|---:|---|
| **KPI-1** | Rata-rata rating | **4,32** | `>= 4,50` | Tidak Tercapai |
| **KPI-2** | Persentase ulasan puas (bintang 4–5) | **83,8%** | `>= 90,0%` | Tidak Tercapai |
| **KPI-3** | Persentase ulasan parah (bintang 1–2) | **7,9%** | `<= 5,0%` | Tidak Tercapai |
| **KPI-4** | Persentase produk (min. 20 ulasan) dengan rating `>= 4,5` | **31,0%** (`9/29`) | `>= 70,0%` | Tidak Tercapai |
| **KPI-5** | Persentase unit terjual dari produk dengan rating `>= 4,5` | **29,4%** (`11.636/39.521`) | `>= 60,0%` | Tidak Tercapai |

## 11. Arsitektur Proyek
Sumber data CSV/TSV diproses melalui pipeline **Pentaho Data Integration** (`job_etl_dw.kjb`) ke dalam database **MySQL 8.0** (`dw_handphonetiam`), kemudian dikonsumsi oleh modul **Data Mining Python** (`train_klasifikasi_keluhan.py`) yang menulis kembali tabel hasil ke MySQL, dan akhirnya disajikan melalui 5 **SQL Views** (`views_dashboard.sql`) ke **Power BI** dan **Tableau**.

## 12. Star Schema
```mermaid
erDiagram
    dim_toko ||--o{ fact_ulasan : "toko_key"
    dim_produk ||--o{ fact_ulasan : "produk_key"
    dim_subkategori ||--o{ fact_ulasan : "subkategori_key"
    dim_rating ||--o{ fact_ulasan : "rating_key"
```
Implementasi lengkap terdapat pada [ddl_dw.sql](03_rancangan/ddl_dw.sql) (`InnoDB`, `utf8mb4`, `FOREIGN KEY` di level tabel).

## 13. Teknologi dan Tools
- **RDBMS:** MySQL 8.0.30 (port `3307`, `utf8mb4`).
- **ETL:** Pentaho Data Integration (`Spoon.bat` 10.2) + `mysql-connector-java-8.0.28.jar`.
- **Preprocessing & Data Mining:** Python 3.12 (`pandas`, `numpy`, `scikit-learn`, `pymysql`, `openpyxl`).
- **BI & Visualisasi:** Tableau Desktop / Public (`dashboard_handphonetiam.twbx`) dan Power BI Desktop.

## 14. Alur Pengerjaan End-to-End
```mermaid
flowchart LR
    A[Dataset Utama & Pendukung] --> B[Data Understanding & EDA]
    B --> C[Business Requirements & 5 KPI]
    C --> D[Star Schema & DDL MySQL]
    D --> E[Implementasi Database MySQL 8.0]
    E --> F[Preprocessing & Override Kamus]
    F --> G[ETL Pentaho .ktr & .kjb]
    G --> H[Validasi DW: validasi_dw.sql]
    H --> I[Data Mining TF-IDF & Klasifikasi]
    I --> J[SQL Views Dashboard]
    J --> K[Dashboard Power BI & Tableau]
    K --> L[Pengujian & Laporan Akhir]
```

## 15. Ringkasan Hasil Setiap Tahapan
1. **Perancangan & Audit:** `DWBI_handphonetiam.xlsx` diselaraskan dengan `ddl_dw.sql` (MySQL 8.0) dan dilengkapi tautan dataset Hugging Face.
2. **Preprocessing:** Dibuat `lexicon_override.csv` (`1.142` kata konflik: `19` bermakna, `1.123` netral `0`) dan `alay_override.csv` (`27` pemetaan). Rata-rata skor InSet rating 1–5 menjadi `-11,92`, `-8,11`, `-2,21`, `2,90`, `4,94`.
3. **ETL & Validasi:** `job_etl_dw.kjb` mengisi seluruh tabel secara idempoten (`DELETE` fakta lalu dimensi) dan lolos seluruh cek `validasi_dw.sql`.
4. **Data Mining & Dashboard:** Model `Logistic Regression (balanced)` mencapai `F1 = 0,5878` dan `Recall = 0,7404`; 5 SQL views dan workbook Tableau `.twbx` (`1600 x 900`) siap digunakan.

## 16. Hasil Data Warehouse
- `dim_toko`: `1` baris | `dim_subkategori`: `10` baris | `dim_produk`: `291` baris | `dim_rating`: `5` baris | `fact_ulasan`: `3.226` baris.
- `FK NULL = 0` dan `Duplikat = 0` pada seluruh tabel; seluruh 5 KPI cocok dengan acuan.

## 17. Hasil Data Mining
Klasifikasi `flag_keluhan` (`rating <= 3`) hanya dari `teks_ulasan` (TF-IDF 1–2 gram, *stratified* 80/20, `class_weight='balanced'`):
- `Baseline (Most Frequent)`: Acc `0,8390`, Precision `0,0000`, Recall `0,0000`, F1 `0,0000` (`TN=542, FP=0, FN=104, TP=0`)
- **`Logistic Regression (balanced)` (Terbaik):** Acc `0,8328`, Precision `0,4873`, Recall `0,7404`, **F1 `0,5878`** (`TN=461, FP=81, FN=27, TP=77`)
- `LinearSVC (balanced)`: Acc `0,8498`, Precision `0,5271`, Recall `0,6538`, F1 `0,5837` (`TN=481, FP=61, FN=36, TP=68`)
- `Random Forest (balanced)`: Acc `0,8437`, Precision `0,5118`, Recall `0,6250`, F1 `0,5628` (`TN=480, FP=62, FN=39, TP=65`)

Hasil tersimpan pada tabel baru MySQL `dm_evaluasi_model` (`4` baris) dan `dm_prediksi_keluhan` (`646` baris).

## 18. Dashboard Business Intelligence
- **SQL Views:** [views_dashboard.sql](06_dashboard/views_dashboard.sql) (`vw_kpi_ringkasan`, `vw_ulasan_subkategori`, `vw_jenis_keluhan`, `vw_prioritas_produk`, `vw_ringkasan_dm`).
- **Tableau (`06_dashboard/tableau/`):** [dashboard_handphonetiam.twbx](06_dashboard/tableau/dashboard_handphonetiam.twbx) dan [panduan_tableau.md](06_dashboard/tableau/panduan_tableau.md).
- **Power BI (`06_dashboard/powerBI/`):** [panduan_power_bi.md](06_dashboard/powerBI/panduan_power_bi.md).

## 19. Struktur Repository
```text
TugasBesar-Kelas07Reg02-Kelompok1_fix/
├── 01_instruksi/          # Instruksi Tugas Besar DWBI.pdf
├── 02_data/
│   ├── utama/             # Dataset tokopedia-product-reviews-2019.csv
│   └── pendukung/         # alay.csv, positive.tsv, negative.tsv, subkategori_produk.csv
├── 03_rancangan/          # ddl_dw.sql, DWBI_handphonetiam.xlsx
├── 04_etl/                # alay_override.csv, lexicon_override.csv, logika_transformasi_referensi.py, validasi_dw.sql, pentaho/
├── 05_data_mining/        # train_klasifikasi_keluhan.py, hasil_evaluasi_model.csv, prediksi_keluhan_test.csv
├── 06_dashboard/          # referensi_dashboard.jpg, views_dashboard.sql, powerBI/, tableau/
├── 07_laporan/            # README.md, catatan_proyek.md, dokumentasi/ (00-15), bukti_pengerjaan/ (01-11)
└── README.md              # Halaman utama dokumentasi proyek
```

## 20. Cara Menjalankan atau Mereproduksi Proyek
1. **Prasyarat:** MySQL 8.0 (port `3307`), Pentaho Data Integration + `mysql-connector-java-8.0.28.jar`, Python 3.12 (`pandas`, `numpy`, `scikit-learn`, `pymysql`, `openpyxl`), Tableau Desktop/Public.
2. **Buat Skema Database:** `Get-Content 03_rancangan/ddl_dw.sql -Raw | mysql -u root -P 3307`
3. **Jalankan ETL Pentaho:** Buka `04_etl/pentaho/job_etl_dw.kjb` di `Spoon.bat` lalu klik `Run`.
4. **Validasi DW:** `Get-Content 04_etl/validasi_dw.sql -Raw | mysql -u root -P 3307 -D dw_handphonetiam`
5. **Jalankan Data Mining:** `python 05_data_mining/train_klasifikasi_keluhan.py`
6. **Buat Views & Buka Dashboard:** `Get-Content 06_dashboard/views_dashboard.sql -Raw | mysql -u root -P 3307 -D dw_handphonetiam`, lalu buka `06_dashboard/tableau/dashboard_handphonetiam.twbx`.

## 21. Status Pengerjaan
- **Selesai:** Struktur folder, audit rancangan & DDL, preprocessing & override kamus, database MySQL, ETL Pentaho, validasi DW, pemodelan & integrasi Data Mining, SQL views dashboard.
- **Menunggu Validasi:** Uji buka ulang & tampilan visual `06_dashboard/tableau/dashboard_handphonetiam.twbx`.
- **Belum Selesai / Perlu Konfirmasi:** File `.pbix` Power BI, tautan publikasi dashboard online, pengumpulan screenshot ke `07_laporan/bukti_pengerjaan/`, pembagian tugas 4 anggota, lampiran bukti AI (HTML/link), dan laporan PDF akhir. Detail lihat [catatan_proyek.md](07_laporan/catatan_proyek.md).

## 22. Navigasi Dokumentasi Detail
Seluruh dokumentasi kronologis Tahap 00–15 tersedia pada indeks [07_laporan/README.md](07_laporan/README.md).

## 23. Referensi
1. Dataset Utama Tokopedia Product Reviews 2019 — Hugging Face: `https://huggingface.co/datasets/farhamu/tokopedia-product-reviews-2019`
2. Kamus Sentimen InSet — GitHub (`fajri91/InSet`): `https://github.com/fajri91/InSet`
3. Kamus Alay Bahasa Indonesia — GitHub (`nasalsabila/kamus-alay`): `https://github.com/nasalsabila/kamus-alay`
4. Dokumen Instruksi Resmi Mata Kuliah — [Instruksi Tugas Besar DWBI.pdf](01_instruksi/Instruksi%20Tugas%20Besar%20DWBI.pdf)
