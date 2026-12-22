# 14 — Pengujian Keseluruhan Proyek

## A. Tujuan Tahapan
Tahap ini merangkum seluruh skenario pengujian dari awal hingga akhir untuk memastikan konsistensi data, kebenaran logika transformasi, integritas Data Warehouse, validitas model data mining, dan kesiapan dashboard.

## B. Tools dan Teknologi
- Python 3.12 (`pandas`, `scikit-learn`, `xml.etree.ElementTree`)
- MySQL 8.0.30 CLI (port `3307`)
- Pentaho Data Integration (`Spoon.bat` 10.2)
- Tableau Desktop / Power BI Desktop

## C. Input
Seluruh artefak implementasi pada folder `02_data/`, `03_rancangan/`, `04_etl/`, `05_data_mining/`, dan `06_dashboard/`.

## D. Dasar Pertimbangan dan Pengambilan Keputusan
Pengujian dilakukan secara berlapis (*end-to-end*): setiap keluaran tahap sebelumnya diverifikasi sebelum menjadi masukan tahap berikutnya, dan hanya hasil pengujian yang memiliki bukti eksekusi nyata yang dicatat sebagai **Lulus**.

## E. Langkah-Langkah Pengerjaan
Menjalankan verifikasi dataset mentah, uji 100 ulasan acak, eksekusi DDL MySQL, eksekusi ETL Pentaho di Spoon, eksekusi `validasi_dw.sql`, eksekusi `train_klasifikasi_keluhan.py`, eksekusi `views_dashboard.sql`, dan validasi XML `.twb`/`.twbx`.

## F. Output dan Hasil (Tabel Pengujian Aktual)

| No | Komponen | Skenario Pengujian | Hasil yang Diharapkan | Hasil Aktual | Status |
|---|---|---|---|---|---|
| 1 | Dataset Utama (`shop_id=113813`) | Filter toko dan cek null dari CSV mentah | `3.226` ulasan, `291` produk, `0` null | `3.226` ulasan, `291` produk, `0` null | **Lulus** |
| 2 | Konsistensi Subkategori | Bandingkan `subkategori_produk.csv` vs Excel `Produk` | `0` selisih dari `291` produk | `0` selisih | **Lulus** |
| 3 | Kesesuaian DDL | Bandingkan `ddl_dw.sql` vs Excel sheet `DDL` | Sintaks MySQL 8.0 identik (`55` baris) | `55` baris identik setelah perbaikan | **Lulus** |
| 4 | Preprocessing & Negasi | Uji `lexicon_override`, `alay_override`, dan 4 frasa negasi + 100 ulasan acak | Negasi tidak memicu flag keluhan; `0` false positive jelas | `0` false positive pada `9` ulasan ter-flag di sampel 100 | **Lulus** |
| 5 | Implementasi DDL MySQL | Eksekusi `ddl_dw.sql` pada MySQL port `3307` | 5 tabel star schema terbentuk | `dim_produk`, `dim_rating`, `dim_subkategori`, `dim_toko`, `fact_ulasan` terbentuk | **Lulus** |
| 6 | ETL Pentaho (`job_etl_dw.kjb`) | Jalankan job lengkap di Spoon dan preview `.ktr` | Semua step sukses tanpa duplikasi | Dilaporkan berjalan baik oleh pengguna setelah perbaikan `fact_ulasan.ktr` | **Lulus** |
| 7 | Validasi DW (`validasi_dw.sql`) | Cek jumlah baris, FK NULL, duplikat, dan 5 KPI | `1`, `10`, `291`, `5`, `3.226`; FK NULL `0`; dup `0`; 5 KPI cocok | Persis cocok: `4,32`, `83,8%`, `7,9%`, `31,0%`, `29,4%` | **Lulus** |
| 8 | Model Data Mining | Latih & uji 4 model (tanpa fitur rating) | `F1` > baseline dan bebas kebocoran label | Logistic Regression `F1=0,5878`, `Recall=0,7404`, `TP=77` | **Lulus** |
| 9 | Integrasi Tabel DM | Cek `dm_evaluasi_model` & `dm_prediksi_keluhan` di MySQL | `4` baris evaluasi, `646` baris prediksi uji | `4` baris dan `646` baris (`104` aktual, `158` prediksi) | **Lulus** |
| 10 | SQL Views Dashboard | Eksekusi `views_dashboard.sql` dan cek hasil | 5 view berjalan dan angka konsisten | 5 view berjalan di port `3307` dengan hasil akurat | **Lulus** |
| 11 | Dashboard Tableau (`.twbx`) | Buka `dashboard_handphonetiam.twbx` di Tableau | Terbuka tanpa error, 1 halaman `1600x900` | Error XSD awal sudah diperbaiki; menunggu konfirmasi buka ulang | **Menunggu Validasi** |
| 12 | Dashboard Power BI & Publikasi Online | Buat `.pbix` dan publikasikan tautan online | Tautan online dapat diakses | Terkendala konektor MySQL di Power BI; tautan online belum ada | **Belum Selesai** |

## G. Validasi dan Pengujian
Tabel di atas merangkum seluruh bukti pengujian yang telah dijalankan sepanjang proyek.

## H. Kendala dan Penanganan
Seluruh kendala teknis pada tahap preprocessing, Pentaho, dan skema XSD Tableau telah ditangani dan didokumentasikan pada masing-masing bab.

## I. Kesimpulan Tahapan
Dari 12 komponen pengujian, **10 komponen berstatus Lulus**, 1 komponen (**Tableau `.twbx`**) berstatus **Menunggu Validasi** pasca-perbaikan XML, dan 1 komponen (**Publikasi Online / Power BI**) berstatus **Belum Selesai**.

## J. Bukti Pengerjaan
- Folder bukti: [11_pengujian](../bukti_pengerjaan/11_pengujian/README.md).
