# 01 — Identifikasi Permasalahan dan Perencanaan Proyek

## A. Tujuan Tahapan
Tahap ini bertujuan merumuskan latar belakang bisnis, menentukan objek studi kasus, menetapkan perspektif Balanced Scorecard (BSC), mengidentifikasi pengguna dashboard, serta menetapkan ruang lingkup dan perangkat teknologi yang digunakan sesuai acuan Tugas Besar DWBI.

## B. Tools dan Teknologi
- **Microsoft Excel** ([DWBI_handphonetiam.xlsx](../../03_rancangan/DWBI_handphonetiam.xlsx)): mendokumentasikan ringkasan masalah, pengguna, keterbatasan dataset, serta rancangan awal.
- **PDF Reader**: menelaah [Instruksi Tugas Besar DWBI.pdf](../../01_instruksi/Instruksi%20Tugas%20Besar%20DWBI.pdf).

## C. Input
- Dokumen instruksi resmi kelas ([Instruksi Tugas Besar DWBI.pdf](../../01_instruksi/Instruksi%20Tugas%20Besar%20DWBI.pdf)), khususnya komponen penilaian (bobot 30%: BSC & KPI 5%, Star Schema & DDL 5%, ETL Pentaho 5%, Data Mining Prediktif 5%, Dashboard 10%).
- Dataset awal ulasan produk Tokopedia 2019 (`40.607` baris, `158` toko).

## D. Dasar Pertimbangan dan Pengambilan Keputusan
1. **Domain & Perspektif BSC:** Domain proyek adalah *Retail & E-commerce*. Sesuai instruksi, perspektif BSC yang relevan adalah *Keuangan* atau *Pelanggan*. Karena dataset tidak memuat harga jual, biaya operasional, maupun data transaksi keuangan, dipilih perspektif **Pelanggan (Customer)**.
2. **Pemilihan Toko `handphonetiam` (`shop_id = 113813`):** Berdasarkan sheet `Ringkasan` pada `DWBI_handphonetiam.xlsx`, toko ini dipilih karena memiliki proporsi ulasan bintang 1–3 paling tinggi di antara lima toko dengan jumlah ulasan terbanyak (`16,2%` atau `521` keluhan dari `3.226` ulasan).
3. **Target Pengguna:** Ditetapkan satu pengguna utama, yaitu **pemilik toko `handphonetiam`**, sebagai pengambil keputusan tertinggi (asumsi ini dicatat karena dataset tidak memuat struktur organisasi).
4. **Kebutuhan Informasi Bisnis:** Pemilik toko membutuhkan jawaban terukur atas lima pertanyaan: (a) apakah target kepuasan tercapai, (b) produk mana yang paling banyak dikeluhkan, (c) penyebab utama keluhan, (d) adakah keluhan tersembunyi pada ulasan bintang 4–5, dan (e) produk mana yang harus diprioritaskan untuk diperbaiki berdasarkan kombinasi keluhan dan volume penjualan.

## E. Langkah-Langkah Pengerjaan
1. Membaca ketentuan Tugas Besar pada `Instruksi Tugas Besar DWBI.pdf` (jumlah anggota 4 mahasiswa, format laporan PDF, wajib tautan dashboard online dan bukti penggunaan AI).
2. Mengidentifikasi keterbatasan dataset utama: tidak terdapat kolom tanggal, harga, maupun ID pembeli, sehingga analisis tren waktu, omzet, pembelian ulang, dan *churn* tidak dapat dihitung. Star schema tanpa dimensi waktu ditetapkan sebagai batasan rancangan.
3. Menyusun struktur direktori kerja terpisah (`01_instruksi` hingga `07_laporan`) dan membuat `README.md` sebagai pelacak progres bertahap.
4. Menetapkan stack teknologi: **MySQL 8.0** (RDBMS), **Pentaho Data Integration** (ETL wajib), **Python scikit-learn** (klasifikasi keluhan), serta **Power BI / Tableau** (dashboard).

## F. Output dan Hasil
- Rumusan masalah, target pengguna, ruang lingkup (`3.226` ulasan, `291` produk), dan batasan proyek terdokumentasi pada sheet `Ringkasan` di [DWBI_handphonetiam.xlsx](../../03_rancangan/DWBI_handphonetiam.xlsx).
- Struktur direktori proyek yang terorganisasi di root repository.

## G. Validasi dan Pengujian
Kesesuaian domain, perspektif BSC, dan cakupan teknologi telah diverifikasi ulang terhadap `Instruksi Tugas Besar DWBI.pdf` pada Tahap Audit Awal.

## H. Kendala dan Penanganan
- **Kendala:** Ketiadaan atribut waktu dan harga pada dataset mentah membatasi jenis KPI yang bisa diukur.
- **Penanganan:** Ruang lingkup difokuskan pada kepuasan pelanggan, tingkat keluhan, klasifikasi jenis keluhan berbasis teks, dan prioritas produk berbasis unit terjual.

## I. Kesimpulan Tahapan
Perencanaan proyek telah menetapkan arah analisis yang jelas dan realistis terhadap keterbatasan data. Hasil tahap ini menjadi dasar pencarian dan pemeriksaan dataset pada tahap berikutnya.

## J. Bukti Pengerjaan
- [Instruksi Tugas Besar DWBI.pdf](../../01_instruksi/Instruksi%20Tugas%20Besar%20DWBI.pdf)
- Sheet `Ringkasan` pada [DWBI_handphonetiam.xlsx](../../03_rancangan/DWBI_handphonetiam.xlsx)
- Folder bukti yang disiapkan: [01_perencanaan](../bukti_pengerjaan/01_perencanaan/README.md) *(Perlu Konfirmasi: pembagian tugas 4 anggota belum diisi)*.
