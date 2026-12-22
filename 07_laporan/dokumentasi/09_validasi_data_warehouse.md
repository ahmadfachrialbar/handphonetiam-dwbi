# 09 — Validasi Data Warehouse

## A. Tujuan Tahapan
Tahap ini memverifikasi integritas data hasil ETL Pentaho pada database MySQL `dw_handphonetiam`, meliputi kelengkapan jumlah baris, integritas *foreign key*, ketiadaan duplikasi key, serta kesesuaian nilai lima KPI terhadap angka acuan rancangan.

## B. Tools dan Teknologi
- **MySQL 8.0.30 CLI** (port `3307`, database `dw_handphonetiam`).
- **Skrip Validasi:** [validasi_dw.sql](../../04_etl/validasi_dw.sql).

## C. Input
- Tabel yang telah diisi oleh `job_etl_dw.kjb`: `dim_toko`, `dim_subkategori`, `dim_produk`, `dim_rating`, dan `fact_ulasan`.

## D. Dasar Pertimbangan dan Pengambilan Keputusan
Validasi tidak cukup hanya memeriksa jumlah baris; harus dipastikan tidak ada *orphan key* (`FK IS NULL`), tidak ada duplikasi pada kunci utama maupun natural key, dan agregasi KPI di MySQL menghasilkan angka yang identik dengan perhitungan mentah pada `DWBI_handphonetiam.xlsx`.

## E. Langkah-Langkah Pengerjaan
Menjalankan skrip validasi pada PowerShell:
```powershell
Get-Content 04_etl\validasi_dw.sql -Raw | mysql -u root -P 3307 -D dw_handphonetiam
```
Skrip menjalankan empat kelompok query: (1) `COUNT(*)` tiap tabel, (2) jumlah FK bernilai `NULL` pada `fact_ulasan`, (3) selisih `COUNT(*) - COUNT(DISTINCT ...)` untuk mengecek duplikasi, dan (4) perhitungan lima KPI.

## F. Output dan Hasil

### 1. Jumlah Record per Tabel
| Tabel | Jumlah Record Diharapkan | Jumlah Record Aktual | Status |
|---|---:|---:|---|
| `dim_toko` | 1 | **1** | Valid |
| `dim_subkategori` | 10 | **10** | Valid |
| `dim_produk` | 291 | **291** | Valid |
| `dim_rating` | 5 | **5** | Valid |
| `fact_ulasan` | 3.226 | **3.226** | Valid |

### 2. Pemeriksaan Foreign Key & Duplikasi
- **Foreign Key NULL pada `fact_ulasan`:** `fk_produk_null = 0`, `fk_subkategori_null = 0`, `fk_toko_null = 0`, `fk_rating_null = 0`.
- **Duplikasi Key:** `dup_ulasan = 0`, `dup_produk = 0`, `dup_subkategori = 0`, `dup_toko = 0`.

### 3. Verifikasi Nilai 5 KPI Aktual
| Kode | Definisi KPI (Sesuai `DWBI_handphonetiam.xlsx` & SQL) | Nilai Acuan | Hasil Aktual MySQL |
|---|---|---:|---:|
| `KPI-1` | Rata-rata rating (`AVG(nilai_rating)`) | `4,32` | **4,32** |
| `KPI-2` | Persentase ulasan puas bintang 4–5 (`SUM(flag_puas)/SUM(jumlah_ulasan)`) | `83,8%` | **83,8%** |
| `KPI-3` | Persentase ulasan parah bintang 1–2 (`SUM(flag_parah)/SUM(jumlah_ulasan)`) | `7,9%` | **7,9%** |
| `KPI-4` | Persentase produk (`>= 20` ulasan) dengan rating `>= 4,5` | `31,0%` | **31,0%** |
| `KPI-5` | Persentase unit terjual dari produk dengan rating `>= 4,5` | `29,4%` | **29,4%** |

*(Catatan penting: nilai `31,0%` adalah `KPI-4` dan `29,4%` adalah `KPI-5` sesuai implementasi pada `validasi_dw.sql`, `DWBI_handphonetiam.xlsx`, dan `views_dashboard.sql`, bukan persentase keluhan produk maupun layanan).*

## G. Validasi dan Pengujian
Seluruh query pada `validasi_dw.sql` dieksekusi langsung dan menghasilkan angka yang 100% cocok dengan acuan.

## H. Kendala dan Penanganan
Tidak ada kendala pada tahap validasi setelah pipeline ETL berjalan melalui `job_etl_dw.kjb`.

## I. Kesimpulan Tahapan
Data Warehouse `dw_handphonetiam` terbukti valid, utuh secara referensial, bebas duplikasi, dan siap menjadi sumber data untuk tahap Data Mining dan Dashboard BI.

## J. Bukti Pengerjaan
- [validasi_dw.sql](../../04_etl/validasi_dw.sql)
- Folder bukti: [08_validasi](../bukti_pengerjaan/08_validasi/README.md).
