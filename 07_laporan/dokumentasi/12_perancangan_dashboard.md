# 12 — Perancangan Dashboard Business Intelligence

## A. Tujuan Tahapan
Tahap ini merancang struktur visual, tata letak satu halaman (`1600 x 900`), isolasi filter KPI, dan lapisan abstraksi SQL Views untuk menjawab seluruh pertanyaan bisnis pemilik toko `handphonetiam`.

## B. Tools dan Teknologi
- **MySQL 8.0.30**: pembuatan 5 SQL Views pada [views_dashboard.sql](../../06_dashboard/views_dashboard.sql).
- **Acuan Desain Visual:** [referensi_dashboard.jpg](../../06_dashboard/referensi_dashboard.jpg).

## C. Input
- Lima KPI dari Tahap 4, tabel star schema (`dim_produk`, `dim_subkategori`, `dim_rating`, `fact_ulasan`), serta tabel `dm_evaluasi_model`.

## D. Dasar Pertimbangan dan Pengambilan Keputusan
1. **Satu Halaman Penuh (`1600 x 900`) Tanpa Gulir:** Dirancang agar pemilik toko dapat membaca status KPI, sebaran subkategori, jenis keluhan, ringkasan data mining, prioritas produk, dan 3 rekomendasi sekaligus dalam satu layar.
2. **Isolasi Sumber Data Kartu KPI (`vw_kpi_ringkasan`):** Filter `subkategori` pada tabel prioritas produk tidak boleh mengubah angka 5 kartu KPI utama. Oleh karena itu dibuat view terpisah tanpa relasi ke filter subkategori.
3. **Agregasi `unit_terjual` di Level Produk (`vw_prioritas_produk`):** Menghindari kesalahan umum penjumlahan `unit_terjual` dari tabel fakta yang memiliki banyak ulasan per produk.
4. **Palet Warna Mengikuti Referensi:** Latar abu muda (`#F1F5F9`), panel putih (`#FFFFFF`), aksen biru (`#3B82F6` untuk *Puas*), ungu (`#7C3AED` untuk *Keluhan ringan* / tersembunyi), dan merah (`#EF4444` untuk *Keluhan parah* / status *Tidak Tercapai*), serta strip dekoratif di sisi kiri.

## E. Langkah-Langkah Pengerjaan
Membuat dan mengeksekusi lima SQL view pada [views_dashboard.sql](../../06_dashboard/views_dashboard.sql):
1. **`vw_kpi_ringkasan`**: Mengembalikan 1 baris berisi 5 nilai KPI, target, status (`Tercapai` / `Tidak Tercapai`), dan `total_ulasan` (`3.226`).
2. **`vw_ulasan_subkategori`**: Mengembalikan `28` baris (`subkategori`, `tingkat_kepuasan`, `jumlah_ulasan`) untuk *stacked bar chart* dan *donut chart*.
3. **`vw_jenis_keluhan`**: Mengembalikan `6` baris perbandingan `keluhan_bintang_1_3` vs `tersembunyi_bintang_4_5` untuk tiap jenis keluhan.
4. **`vw_prioritas_produk`**: Mengembalikan `291` baris (`product_id`, `produk`, `subkategori`, `ulasan`, `rating`, `keluhan`, `unit_terjual`) dengan `GROUP BY` di level produk.
5. **`vw_ringkasan_dm`**: Mengembalikan `4` baris metrik evaluasi model data mining (`accuracy_pct`, `precision_pct`, `recall_pct`, `f1_pct`, `tn`, `fp`, `fn`, `tp`, `status_model`).

## F. Output dan Hasil
- Kelima view berhasil dibuat di database `dw_handphonetiam` dan diuji melalui MySQL CLI.
- Data aktual `vw_jenis_keluhan` (bintang 1–3 / tersembunyi bintang 4–5):
  - `Rusak / tidak berfungsi`: `115` / `45`
  - `Tidak sesuai / salah kirim`: `59` / `26`
  - `Kualitas rendah`: `49` / `18`
  - `Pengiriman lambat`: `41` / `81`
  - `Kemasan buruk`: `23` / `16`
  - `Layanan penjual`: `7` / `1`

## G. Validasi dan Pengujian
Seluruh query pada `views_dashboard.sql` dijalankan di MySQL port `3307` dan menghasilkan angka konsisten (`KPI-1 = 4,32`, `KPI-2 = 83,8%`, `KPI-3 = 7,9%`, `KPI-4 = 31,0%`, `KPI-5 = 29,4%`, `total_ulasan = 3.226`).

## H. Kendala dan Penanganan
Tidak ada kendala pada pembuatan SQL views.

## I. Kesimpulan Tahapan
Lapisan SQL views telah siap dan menjadi sumber data tunggal baik untuk pendekatan Power BI maupun Tableau.

## J. Bukti Pengerjaan
- [views_dashboard.sql](../../06_dashboard/views_dashboard.sql)
- [referensi_dashboard.jpg](../../06_dashboard/referensi_dashboard.jpg)
- Folder bukti: [10_dashboard](../bukti_pengerjaan/10_dashboard/README.md).
