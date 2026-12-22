# 13 — Implementasi Dashboard Power BI dan Tableau

## A. Tujuan Tahapan
Tahap ini mendokumentasikan implementasi dashboard Business Intelligence dalam dua opsi direktori terpisah di bawah `06_dashboard/`, yaitu `powerBI/` dan `tableau/`, sesuai kebutuhan dan kendala teknis yang ditemui saat implementasi.

## B. Tools dan Teknologi
- **Power BI Desktop** (panduan di `06_dashboard/powerBI/`).
- **Tableau Desktop / Tableau Public** (`06_dashboard/tableau/dashboard_handphonetiam.twbx`, `.twb`, dan 5 file CSV di `data/`).

## C. Input
- 5 SQL Views dari [views_dashboard.sql](../../06_dashboard/views_dashboard.sql).
- Referensi tampilan [referensi_dashboard.jpg](../../06_dashboard/referensi_dashboard.jpg).

## D. Dasar Pertimbangan dan Pengambilan Keputusan
- **Mengapa terdapat dua versi (`powerBI/` dan `tableau/`):** Awalnya dashboard direncanakan menggunakan Power BI Desktop yang terhubung langsung ke MySQL `localhost:3307`. Namun pada mesin pengguna muncul error komponen konektor MySQL (*"Konektor memerlukan satu atau beberapa komponen tambahan untuk diinstal"*). Sebagai solusi cepat yang tetap memenuhi ketentuan instruksi tugas besar (*Power BI, Tableau, Data Studio, Metabase*), dibuat pula versi Tableau `.twbx` lengkap yang membungkus ekspor CSV dari 5 SQL view tanpa mengubah artefak Power BI.

## E. Langkah-Langkah Pengerjaan

### Bagian A — Power BI (`06_dashboard/powerBI/`)
1. Menyusun panduan klik-per-klik pada [panduan_power_bi.md](../../06_dashboard/powerBI/panduan_power_bi.md) yang mencakup:
   - Koneksi ke MySQL `localhost:3307`, database `dw_handphonetiam`, memuat 5 SQL views.
   - Pengaturan kanvas `1600 x 900` px, latar `#F1F5F9`, panel `#FFFFFF`, strip dekoratif kiri, dan *Edit Interactions -> None* dari slicer subkategori ke 5 kartu KPI.
   - Pembuatan 5 Kartu KPI, *Stacked column chart* subkategori, *Donut chart* dengan total `3.226` di tengah, *Stacked bar chart* jenis keluhan, tabel evaluasi data mining, tabel prioritas produk (`unit_terjual` = *Don't summarize*), slicer subkategori, dan kotak teks 3 rekomendasi.
   - Langkah publikasi ke Power BI Service untuk memperoleh tautan online.

### Bagian B — Tableau (`06_dashboard/tableau/`)
1. Mengekspor 5 SQL views dari MySQL port `3307` ke CSV pada `06_dashboard/tableau/data/` (`vw_kpi_ringkasan.csv`, `vw_ulasan_subkategori.csv`, `vw_jenis_keluhan.csv`, `vw_prioritas_produk.csv`, `vw_ringkasan_dm.csv`).
2. Membangun workbook XML [dashboard_handphonetiam.twb](../../06_dashboard/tableau/dashboard_handphonetiam.twb) dan mengemasnya bersama data CSV menjadi [dashboard_handphonetiam.twbx](../../06_dashboard/tableau/dashboard_handphonetiam.twbx).
3. Mengatur ukuran tetap dashboard `1600 x 900`, 11 worksheet (`KPI_1`..`KPI_5`, `Total_Ulasan_Center`, `Sebaran_Subkategori`, `Komposisi_Kepuasan`, `Jenis_Keluhan`, `Ringkasan_DM`, `Prioritas_Produk`), filter dropdown `subkategori` khusus untuk `Prioritas_Produk`, strip dekoratif kiri, dan kotak 3 rekomendasi di bagian bawah.
4. Menyusun panduan buka dan publikasi ke Tableau Public pada [panduan_tableau.md](../../06_dashboard/tableau/panduan_tableau.md).

### Perbedaan Pendekatan Power BI vs Tableau
| Aspek | Power BI (`06_dashboard/powerBI/`) | Tableau (`06_dashboard/tableau/`) |
|---|---|---|
| Sumber Data | Koneksi langsung MySQL `localhost:3307` (5 SQL Views) | Paket `.twbx` berisi 5 CSV hasil ekspor dari 5 SQL Views |
| Artefak Tersedia | Panduan implementasi (`panduan_power_bi.md`) | Workbook siap buka (`.twb`, `.twbx`), `data/*.csv`, `panduan_tableau.md` |
| Status | **Belum Selesai** (terkendala konektor MySQL di Power BI Desktop; belum ada file `.pbix`) | **Menunggu Validasi** (`.twbx` sudah diperbaiki skema XML-nya; menunggu konfirmasi buka & publish) |

## F. Output dan Hasil
- `06_dashboard/powerBI/panduan_power_bi.md`
- `06_dashboard/tableau/dashboard_handphonetiam.twbx`, `dashboard_handphonetiam.twb`, `data/vw_*.csv`, `panduan_tableau.md`.

## G. Validasi dan Pengujian
- Skema XML `dashboard_handphonetiam.twb` telah divalidasi dengan `xml.etree.ElementTree` dan dikemas ulang ke `.twbx`.
- **Perlu Konfirmasi:** Pengujian tampilan visual `.twbx` setelah perbaikan skema XML serta publikasi tautan dashboard online (Tableau Public / Power BI Service) belum selesai dilakukan oleh pengguna.

## H. Kendala dan Penanganan
1. **Kendala Power BI Connector/NET:** Muncul error komponen tambahan meski konektor sudah diinstal (umumnya akibat versi 9.x alih-alih 8.0.x atau belum *restart*). **Penanganan:** Diberikan langkah perbaikan serta opsi Tableau `.twbx`.
2. **Kendala Skema XSD Tableau (`Error Code: D2E8DA72`):** Saat pertama kali dibuka di Tableau, muncul error atribut `dim-percentage`/`measure-percentage` pada `<layout>`, tag `<style />` yang wajib ada sebelum `<panes>`, dan urutan `<formatted-text>` sebelum `<zone-style>`. **Penanganan:** Ketiga masalah skema XML telah diperbaiki dan `.twbx` telah dibuat ulang.

## I. Kesimpulan Tahapan
Artefak dashboard telah tersedia dan siap diuji langsung di Tableau Desktop / Tableau Public untuk kemudian dipublikasikan dan diambil tautan onlinenya.

## J. Bukti Pengerjaan
- [panduan_power_bi.md](../../06_dashboard/powerBI/panduan_power_bi.md)
- [dashboard_handphonetiam.twbx](../../06_dashboard/tableau/dashboard_handphonetiam.twbx) dan [panduan_tableau.md](../../06_dashboard/tableau/panduan_tableau.md)
- Folder bukti: [10_dashboard](../bukti_pengerjaan/10_dashboard/README.md).
