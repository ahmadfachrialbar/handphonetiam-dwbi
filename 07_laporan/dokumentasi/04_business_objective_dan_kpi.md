# 04 — Penentuan Business Objective, KPI, dan Kebutuhan Analitik

## A. Tujuan Tahapan
Tahap ini mendefinisikan *business objective* dari perspektif Pelanggan (Customer) Balanced Scorecard dan menurunkannya menjadi lima *Key Performance Indicator* (KPI) yang terukur beserta rumus dan targetnya.

## B. Tools dan Teknologi
- **Microsoft Excel**: sheet `Objective_BSC_KPI` pada [DWBI_handphonetiam.xlsx](../../03_rancangan/DWBI_handphonetiam.xlsx).
- **SQL (MySQL 8.0)**: verifikasi rumus KPI pada [validasi_dw.sql](../../04_etl/validasi_dw.sql) dan [views_dashboard.sql](../../06_dashboard/views_dashboard.sql).

## C. Input
- Acuan minimal 5 KPI pada [Instruksi Tugas Besar DWBI.pdf](../../01_instruksi/Instruksi%20Tugas%20Besar%20DWBI.pdf).
- Hasil EDA toko `handphonetiam` (`3.226` ulasan, `291` produk, `39.521` total unit terjual).

## D. Dasar Pertimbangan dan Pengambilan Keputusan
- **Business Objective:** *"Meningkatkan kepuasan pelanggan dan menurunkan keluhan pada toko handphonetiam"*.
- **Penetapan 5 KPI:** Lima KPI dirancang agar mencakup tiga sudut pandang pelengkap: (1) rata-rata skor keseluruhan (`KPI-1`), (2) proporsi ulasan puas dan keluhan parah di level ulasan (`KPI-2`, `KPI-3`), serta (3) kualitas di level produk populer dan kontribusinya terhadap penjualan (`KPI-4`, `KPI-5`).
- **Threshold 20 ulasan pada KPI-4:** Produk dengan ulasan sangat sedikit (misalnya 1–2 ulasan) dapat menghasilkan rata-rata rating ekstrem `5,0` atau `1,0` yang bias, sehingga `KPI-4` membatasi evaluasi pada `29` produk yang memiliki minimal `20` ulasan.

## E. Langkah-Langkah Pengerjaan
1. Menetapkan definisi, rumus matematis, sumber atribut, dan target usulan untuk masing-masing KPI.
2. Menguji nilai acuan awal dari data mentah menggunakan Python dan formula Excel (`AVERAGE`, `COUNTIF`, `COUNTIFS`, `SUMIF`).
3. Menurunkan rumus SQL pada `validasi_dw.sql` dan `vw_kpi_ringkasan` agar konsisten dengan definisi di Excel.

## F. Output dan Hasil
| Kode | Nama KPI | Rumus Perhitungan | Sumber Atribut | Nilai Aktual | Target Usulan | Status |
|---|---|---|---|---:|---:|---|
| **KPI-1** | Rata-rata rating | `AVG(nilai_rating)` | `fact_ulasan.nilai_rating` | **4,32** (`4,3184`) | `>= 4,50` | Tidak Tercapai |
| **KPI-2** | Persentase ulasan puas (bintang 4–5) | `100 * SUM(flag_puas) / SUM(jumlah_ulasan)` | `fact_ulasan` | **83,8%** (`83,85%`) | `>= 90,0%` | Tidak Tercapai |
| **KPI-3** | Persentase ulasan parah (bintang 1–2) | `100 * SUM(flag_parah) / SUM(jumlah_ulasan)` | `fact_ulasan` | **7,9%** (`7,90%`) | `<= 5,0%` | Tidak Tercapai |
| **KPI-4** | Persentase produk (min. 20 ulasan) dengan rating `>= 4,5` | `100 * COUNT(produk >=20 ulasan & avg_rating >= 4,5) / COUNT(produk >=20 ulasan)` | `fact_ulasan` (`GROUP BY produk_key`) | **31,0%** (`9/29`) | `>= 70,0%` | Tidak Tercapai |
| **KPI-5** | Persentase unit terjual dari produk dengan rating `>= 4,5` | `100 * SUM(unit_terjual jika avg_rating >= 4,5) / SUM(unit_terjual)` | `dim_produk.unit_terjual` + `fact_ulasan` | **29,4%** (`11.636/39.521`) | `>= 60,0%` | Tidak Tercapai |

## G. Validasi dan Pengujian
Kelima nilai KPI yang dihitung dari data mentah (`4,32`, `83,8%`, `7,9%`, `31,0%`, `29,4%`) cocok 100% dengan hasil query MySQL pada `validasi_dw.sql` dan `vw_kpi_ringkasan`.

## H. Kendala dan Penanganan
- **Kendala:** Jika `KPI-5` dihitung dengan menjumlahkan `unit_terjual` dari tabel fakta, nilai akan membengkak berkali lipat karena setiap produk memiliki banyak ulasan. **Penanganan:** `unit_terjual` disimpan di `dim_produk` dan diagregasi pada level `produk_key`.

## I. Kesimpulan Tahapan
Kelima KPI saat ini berstatus **Tidak Tercapai**, sehingga memberikan alasan bisnis yang kuat bagi pemilik toko untuk memanfaatkan Data Warehouse, model deteksi keluhan, dan dashboard prioritas perbaikan.

## J. Bukti Pengerjaan
- Sheet `Objective_BSC_KPI` pada [DWBI_handphonetiam.xlsx](../../03_rancangan/DWBI_handphonetiam.xlsx).
- Query KPI pada [validasi_dw.sql](../../04_etl/validasi_dw.sql) dan [views_dashboard.sql](../../06_dashboard/views_dashboard.sql).
