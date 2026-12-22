# 08 — Implementasi ETL Menggunakan Pentaho Data Integration

## A. Tujuan Tahapan
Tahap ini membangun pipeline Extract, Transform, Load (ETL) secara penuh menggunakan **Pentaho Data Integration (PDI)** untuk memindahkan dan mentransformasikan data dari CSV/TSV mentah ke database MySQL `dw_handphonetiam` secara idempoten (dapat dijalankan berulang tanpa duplikasi).

## B. Tools dan Teknologi
- **Pentaho Data Integration** (`D:\pentaho\data-integration\Spoon.bat`, build `10.2.0.0-222`).
- **JDBC Driver:** `mysql-connector-java-8.0.28.jar` pada folder `lib` Pentaho.
- **Koneksi Database:** `dw_handphonetiam_mysql` (`localhost`, port `3307`, database `dw_handphonetiam`, user `root`, opsi UTF-8: `characterEncoding=UTF-8`, `useUnicode=true`, `serverTimezone=Asia/Jakarta`).

## C. Input
- Dataset utama (`Dataset tokopedia-product-reviews-2019.csv`).
- Data pendukung (`alay.csv`, `positive.tsv`, `negative.tsv`, `subkategori_produk.csv`, `alay_override.csv`, `lexicon_override.csv`).
- Skrip validasi SQL (`validasi_dw.sql`).

## D. Dasar Pertimbangan dan Pengambilan Keputusan
1. **Job Idempoten (`DELETE` Fakta Dulu, Baru Dimensi):** Karena `fact_ulasan` memiliki *foreign key* ke keempat tabel dimensi, proses pengosongan tabel di `job_etl_dw.kjb` menghapus `fact_ulasan` terlebih dahulu sebelum menghapus `dim_produk`, `dim_subkategori`, `dim_toko`, dan `dim_rating`.
2. **Pemecahan Kata InSet di Pentaho:** Sesuai ketentuan teknis, perhitungan `skor_inset` pada `fact_ulasan.ktr` dilakukan dengan memecah teks bersih per kata (`SplitFieldToRows3`), melakukan *Stream Lookup* berprioritas (`lexicon_override.csv` -> `positive.tsv` -> `negative.tsv`, default `0`), lalu menjumlahkannya per `ulasan_key` (`GroupBy`). Ulasan tanpa kata cocok tetap masuk dengan skor `0`.
3. **Konsistensi Surrogate Key:** Setiap dimensi mengurutkan natural key (`shop_id`, `subkategori`, `product_id`) sebelum memberi `Sequence` (`1..N`), sehingga surrogate key deterministik di setiap eksekusi ulang.

## E. Langkah-Langkah Pengerjaan

### Alur Job Utama (`job_etl_dw.kjb`)
```mermaid
flowchart LR
    A[START] --> B[Kosongkan Tabel: DELETE fact_ulasan lalu dimensi]
    B --> C[dim_toko.ktr]
    C --> D[dim_subkategori.ktr]
    D --> E[dim_produk.ktr]
    E --> F[dim_rating.ktr]
    F --> G[fact_ulasan.ktr]
    G --> H[Validasi SQL: validasi_dw.sql]
    H --> I[Success]
```

### Penjabaran File Pentaho (`04_etl/pentaho/`)
1. **`dim_toko.ktr`** — Tujuan: mengisi `dim_toko`. Input: CSV utama. Proses: filter `shop_id = 113813` (`3.226` baris), `SortRows` + `Unique` (`1` baris), ekstraksi `nama_toko` dari `product_url` & `toko_key = 1` via `ScriptValueMod`. Output: `1` baris ke `dim_toko`.
2. **`dim_subkategori.ktr`** — Tujuan: mengisi `dim_subkategori`. Input: `subkategori_produk.csv` (`291` baris). Proses: `SortRows` + `Unique` (`10` subkategori), `Sequence` `subkategori_key` (`1..10`). Output: `10` baris ke `dim_subkategori`.
3. **`dim_produk.ktr`** — Tujuan: mengisi `dim_produk`. Input: CSV utama. Proses: filter `shop_id = 113813`, `SortRows` + `Unique` pada `product_id` (`291` produk), `ScriptValueMod` decode HTML `product_name` dan konversi `sold` (`rb` -> `*1000`, `broken`/kosong -> `NULL`), `Sequence` `produk_key` (`1..291`). Output: `291` baris ke `dim_produk`.
4. **`dim_rating.ktr`** — Tujuan: mengisi `dim_rating`. Input: `DataGrid` statis 5 baris (`rating_key` 1–5, `label_kepuasan`, `tingkat`). Output: `5` baris ke `dim_rating`.
5. **`fact_ulasan.ktr`** — Tujuan: mengisi `fact_ulasan`. Input: CSV utama + kamus alay/InSet/subkategori. Proses: filter `shop_id = 113813`, `Sequence` `ulasan_key` (`1..3226`), `ScriptValueMod` (`Transform Teks & Flags`) untuk decode HTML, normalisasi slang (`alay.csv` + `alay_override.csv`), flag rating, dan 6 flag keluhan; cabang kata melalui `SplitFieldToRows3` (`75.676` baris kata) -> 3 `StreamLookup` (`lexicon_override`, `positive`, `negative`) -> `Hitung Skor Kata` -> `SortRows` + `GroupBy` `ulasan_key` -> `Merge Skor InSet`; dilanjutkan `StreamLookup` subkategori dan `DBLookup` `dim_produk`, `dim_toko`, `dim_subkategori`. Output: `3.226` baris ke `fact_ulasan`.
6. **`job_etl_dw.kjb`** — Mengorkestrasi penghapusan aman, eksekusi 4 dimensi, `fact_ulasan.ktr`, dan `validasi_dw.sql`.

## F. Output dan Hasil
- 6 file artefak Pentaho di `04_etl/pentaho/` yang telah divalidasi XML-nya dan dijalankan di Spoon oleh pengguna.
- Tabel `dw_handphonetiam` terisi penuh (`1`, `10`, `291`, `5`, dan `3.226` baris).

## G. Validasi dan Pengujian
Job dijalankan melalui Spoon GUI dan preview data tiap `.ktr` diverifikasi menggunakan fitur *Preview -> Quick Launch* pada step sebelum `TableOutput`. Validasi akhir diverifikasi melalui `validasi_dw.sql` (Tahap 9).

## H. Kendala dan Penanganan
1. **Kendala Sandbox:** Asisten AI tidak dapat mengeksekusi `Pan.bat` langsung dari sandbox (`Access is denied` pada `D:\pentaho\`). **Penanganan:** Dinyatakan secara terbuka dan pengguna menjalankan job langsung di Spoon.
2. **Kendala Path `%20` di `fact_ulasan.ktr`:** `${Internal.Entry.Current.Directory}` berisi `Data%20Warehouse` sehingga `FileInputStream` gagal. **Penanganan:** Menambahkan `java.net.URLDecoder.decode(..., "UTF-8")`.
3. **Kendala Rhino `String.replace`:** `br.readLine()` mengembalikan `java.lang.String`. **Penanganan:** Membungkus dengan `String(line)`.
4. **Kendala `Duplicate entry '1000'` saat `.ktr` dijalankan terpisah:** Menjalankan `fact_ulasan.ktr` langsung tanpa `DELETE` memicu bentrok PK karena tabel sudah terisi. **Penanganan:** Selalu menjalankan ulang lewat `job_etl_dw.kjb` dan memakai *Preview -> Quick Launch* untuk inspeksi data.

## I. Kesimpulan Tahapan
Pipeline ETL Pentaho berfungsi penuh, deterministik, dan dapat diulang tanpa duplikasi.

## J. Bukti Pengerjaan
- [job_etl_dw.kjb](../../04_etl/pentaho/job_etl_dw.kjb) dan 5 file `.ktr` di `04_etl/pentaho/`.
- Folder bukti: [07_etl](../bukti_pengerjaan/07_etl/README.md).
