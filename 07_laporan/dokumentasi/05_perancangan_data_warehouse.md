# 05 — Perancangan Data Warehouse dan Star Schema

## A. Tujuan Tahapan
Tahap ini merancang model dimensional berbentuk *star schema* yang mampu menjawab kelima KPI, analisis subkategori, analisis jenis keluhan, serta mendukung kebutuhan data mining tanpa redundansi agregasi.

## B. Tools dan Teknologi
- **Microsoft Excel**: sheet `Star_Schema` dan `DDL` pada [DWBI_handphonetiam.xlsx](../../03_rancangan/DWBI_handphonetiam.xlsx).
- **SQL DDL (MySQL 8.0)**: [ddl_dw.sql](../../03_rancangan/ddl_dw.sql).

## C. Input
- Daftar kebutuhan KPI (Tahap 4) dan temuan struktur data mentah (Tahap 2 & 3).

## D. Dasar Pertimbangan dan Pengambilan Keputusan
1. **Pemilihan Star Schema:** Dipilih skema bintang (1 tabel fakta dikelilingi 4 tabel dimensi yang terdenormalisasi) agar query analitik pada dashboard dan validasi hanya membutuhkan *join* sederhana tanpa hierarki *snowflake* yang kompleks.
2. **Grain `fact_ulasan`:** Ditetapkan sebagai **1 baris = 1 ulasan pelanggan** (`3.226` baris), tanpa dimensi waktu karena dataset tidak memiliki atribut tanggal.
3. **Pemisahan `dim_subkategori`:** Meskipun `subkategori` merupakan atribut produk, ia dipisahkan menjadi dimensi tersendiri dan direferensikan oleh `fact_ulasan` (`subkategori_key`) agar agregasi ulasan per subkategori di BI dapat dilakukan langsung dari tabel fakta maupun dimensi.
4. **Penggunaan Surrogate Key:** Setiap dimensi memakai kunci pengganti integer (`toko_key`, `produk_key`, `subkategori_key`, `rating_key`) untuk memisahkan skema analitik dari natural key sumber (`shop_id`, `product_id`).
5. **Penyimpanan `teks_ulasan` sebagai Degenerate Dimension:** Disimpan di `fact_ulasan` agar modul Data Mining dapat menarik fitur teks dan target `flag_keluhan` langsung dari Data Warehouse.

## E. Langkah-Langkah Pengerjaan

### Diagram Star Schema
```mermaid
erDiagram
    dim_toko ||--o{ fact_ulasan : "toko_key (1:N)"
    dim_produk ||--o{ fact_ulasan : "produk_key (1:N)"
    dim_subkategori ||--o{ fact_ulasan : "subkategori_key (1:N)"
    dim_rating ||--o{ fact_ulasan : "rating_key (1:N)"

    dim_toko {
        INT toko_key PK
        BIGINT shop_id UK
        VARCHAR nama_toko
    }
    dim_produk {
        INT produk_key PK
        BIGINT product_id UK
        VARCHAR nama_produk
        VARCHAR url
        INT unit_terjual
    }
    dim_subkategori {
        INT subkategori_key PK
        VARCHAR nama_subkategori UK
    }
    dim_rating {
        SMALLINT rating_key PK
        SMALLINT rating
        VARCHAR label_kepuasan
        VARCHAR tingkat
    }
    fact_ulasan {
        INT ulasan_key PK
        INT produk_key FK
        INT subkategori_key FK
        INT toko_key FK
        SMALLINT rating_key FK
        TEXT teks_ulasan
        SMALLINT jumlah_ulasan
        SMALLINT nilai_rating
        SMALLINT flag_puas
        SMALLINT flag_parah
        SMALLINT flag_keluhan
        DECIMAL skor_inset
        SMALLINT f_rusak
        SMALLINT f_tidak_sesuai
        SMALLINT f_kualitas
        SMALLINT f_lambat
        SMALLINT f_layanan
        SMALLINT f_kemasan
    }
```

### Penjabaran Tabel
1. **`dim_toko`**: Menyimpan identitas toko (`toko_key` PK, `shop_id` UNIQUE, `nama_toko` diekstrak dari `product_url`).
2. **`dim_produk`**: Menyimpan katalog produk (`produk_key` PK, `product_id` UNIQUE, `nama_produk` hasil decode HTML, `url`, dan `unit_terjual` hasil konversi kolom `sold`).
3. **`dim_subkategori`**: Menyimpan `10` kategori produk (`subkategori_key` PK, `nama_subkategori` UNIQUE) dari `subkategori_produk.csv`.
4. **`dim_rating`**: Menyimpan skala rating `1..5` dengan `CHECK (rating BETWEEN 1 AND 5)`, `label_kepuasan` (`Puas` untuk 4–5, `Keluhan` untuk 1–3), dan `tingkat` (`Puas`, `Keluhan ringan` untuk 3, `Keluhan parah` untuk 1–2).
5. **`fact_ulasan`**: Menyimpan 4 FK ke dimensi, `teks_ulasan`, measure `jumlah_ulasan` (1), `nilai_rating` (1–5), `flag_puas`, `flag_parah`, `flag_keluhan`, `skor_inset` (`DECIMAL(8,2)`), serta 6 flag biner jenis keluhan (`f_rusak`, `f_tidak_sesuai`, `f_kualitas`, `f_lambat`, `f_layanan`, `f_kemasan`), ditambah indeks `idx_fact_produk` dan `idx_fact_rating`.

## F. Output dan Hasil
- Rancangan lengkap pada sheet `Star_Schema` di [DWBI_handphonetiam.xlsx](../../03_rancangan/DWBI_handphonetiam.xlsx).
- Skrip DDL MySQL 8.0 siap eksekusi pada [ddl_dw.sql](../../03_rancangan/ddl_dw.sql).

## G. Validasi dan Pengujian
Saat audit awal ditemukan ketidaksesuaian sintaks: sheet `DDL` di Excel sebelumnya masih memakai sintaks PostgreSQL (`INTEGER`, `NUMERIC(8,2)`, inline `REFERENCES`), sedangkan `ddl_dw.sql` sudah memakai MySQL 8.0 (`INT`, `DECIMAL(8,2)`, `FOREIGN KEY` di level tabel, `ENGINE=InnoDB`). Sheet `DDL` di Excel telah disamakan 100% dengan `ddl_dw.sql` (`55` baris).

## H. Kendala dan Penanganan
- **Kendala:** Perbedaan dialek SQL antara dokumen Excel awal (PostgreSQL) dan target RDBMS (MySQL 8.0). **Penanganan:** Menjadikan `ddl_dw.sql` sebagai sumber kebenaran tunggal dan memperbarui `logika_transformasi_referensi.py` serta sheet `DDL` Excel agar membaca langsung dari `ddl_dw.sql`.

## I. Kesimpulan Tahapan
Star schema telah final, bebas redundansi agregasi `unit_terjual`, dan selaras antara rancangan konseptual Excel dengan implementasi DDL MySQL.

## J. Bukti Pengerjaan
- [ddl_dw.sql](../../03_rancangan/ddl_dw.sql)
- Sheet `Star_Schema` dan `DDL` pada [DWBI_handphonetiam.xlsx](../../03_rancangan/DWBI_handphonetiam.xlsx).
- Folder bukti: [04_perancangan](../bukti_pengerjaan/04_perancangan/README.md).
