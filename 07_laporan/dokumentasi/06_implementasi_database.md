# 06 — Implementasi Database MySQL

## A. Tujuan Tahapan
Tahap ini mengimplementasikan skema *star schema* dari `ddl_dw.sql` ke dalam server basis data MySQL 8.0 agar siap menampung data hasil proses ETL Pentaho.

## B. Tools dan Teknologi
- **MySQL Server 8.0.30** (lingkungan Laragon, berjalan pada `localhost` port `3307`).
- **MySQL CLI (`mysql.exe`)**: mengeksekusi DDL dan memverifikasi tabel yang terbentuk.

## C. Input
- Skrip DDL final [ddl_dw.sql](../../03_rancangan/ddl_dw.sql) (`55` baris).

## D. Dasar Pertimbangan dan Pengambilan Keputusan
1. **Charset `utf8mb4`:** Ulasan Tokopedia mengandung emoji (misalnya `🙁`) dan karakter khusus hasil decode HTML, sehingga database dibuat dengan `CHARACTER SET utf8mb4`.
2. **Storage Engine `InnoDB`:** Diperlukan agar constraint `FOREIGN KEY` pada `fact_ulasan` (merujuk `dim_produk`, `dim_subkategori`, `dim_toko`, `dim_rating`) ditegakkan secara referensial di level RDBMS.
3. **Konfigurasi Port `3307`:** Pada mesin pengembangan lokal, port `3306` ditempati MariaDB 10.6.28, sedangkan MySQL 8.0.30 aktif pada port `3307`, sehingga seluruh koneksi ETL, Python, dan SQL diarahkan ke port `3307`.

## E. Langkah-Langkah Pengerjaan
1. Memastikan layanan MySQL 8.0.30 aktif pada port `3307` (`SELECT VERSION();` -> `8.0.30`).
2. Mengeksekusi `ddl_dw.sql` melalui terminal:
   ```powershell
   Get-Content 03_rancangan/ddl_dw.sql -Raw | mysql -u root -P 3307
   ```
3. Memeriksa daftar tabel yang terbentuk pada database `dw_handphonetiam`:
   ```powershell
   mysql -u root -P 3307 -D dw_handphonetiam -e "SHOW TABLES;"
   ```
4. Memastikan seluruh constraint (`PRIMARY KEY`, `UNIQUE`, `CHECK (rating BETWEEN 1 AND 5)`, `FOREIGN KEY` di level tabel, serta `INDEX idx_fact_produk` dan `idx_fact_rating`) terpasang tanpa error.

## F. Output dan Hasil
Terbentuk database `dw_handphonetiam` berisi 5 tabel utama:
- `dim_produk`
- `dim_rating`
- `dim_subkategori`
- `dim_toko`
- `fact_ulasan`

## G. Validasi dan Pengujian
Eksekusi `SHOW TABLES;` pada `dw_handphonetiam` (port `3307`) mengembalikan tepat kelima tabel tersebut dengan exit code `0`.

## H. Kendala dan Penanganan
- **Kendala:** Sempat terjadi kebingungan awal karena port default `3306` terhubung ke MariaDB `10.6.28`, bukan MySQL `8.0.30`. **Penanganan:** Seluruh konfigurasi koneksi Pentaho (`.ktr`/`.kjb`), skrip Data Mining, dan SQL validasi disesuaikan ke port `3307`.

## I. Kesimpulan Tahapan
Struktur fisik Data Warehouse di MySQL 8.0.30 telah siap menerima muatan data dimensi dan fakta dari pipeline ETL Pentaho.

## J. Bukti Pengerjaan
- [ddl_dw.sql](../../03_rancangan/ddl_dw.sql)
- Folder bukti: [05_database](../bukti_pengerjaan/05_database/README.md).
