# Catatan Proyek, Status Komponen, dan Daftar Konfirmasi

Dokumen ini mencatat status aktual seluruh komponen proyek berdasarkan audit langsung repository serta daftar hal yang masih perlu dikonfirmasi atau dilengkapi oleh tim.

## 1. Status Aktual Komponen Proyek

| Komponen | Status | Keterangan Bukti |
|---|---|---|
| Penataan Struktur Folder & `README.md` | **Selesai** | Seluruh folder `01_instruksi`–`07_laporan` terstruktur rapi |
| Audit Awal & Kesesuaian DDL/Excel | **Selesai** | `DWBI_handphonetiam.xlsx` (`Sumber_Data!D3` & `DDL`) selaras dengan `ddl_dw.sql` |
| Perbaikan Logika Transformasi (Tahap 0) | **Selesai** | `lexicon_override.csv`, `alay_override.csv`, `logika_transformasi_referensi.py`, EDA diperbarui |
| Database MySQL 8.0.30 (`dw_handphonetiam`) | **Selesai** | 5 tabel star schema terpasang pada port `3307`, charset `utf8mb4` |
| ETL Pentaho (`job_etl_dw.kjb` & 5 `.ktr`) | **Selesai** | Dijalankan di Spoon, preview tiap `.ktr` berhasil |
| Validasi Data Warehouse (`validasi_dw.sql`) | **Selesai** | `1`, `10`, `291`, `5`, `3.226` baris; FK NULL `0`; dup `0`; 5 KPI cocok |
| Data Mining Prediktif & Integrasi MySQL | **Selesai** | 4 model dibandingkan; `dm_evaluasi_model` (`4`) & `dm_prediksi_keluhan` (`646`) |
| SQL Views Dashboard (`views_dashboard.sql`) | **Selesai** | 5 SQL views aktif dan teruji di MySQL port `3307` |
| Dashboard Tableau (`.twbx`) | **Menunggu Validasi** | Skema XML sudah diperbaiki; menunggu hasil buka ulang di Tableau |
| Dashboard Power BI (`.pbix`) | **Belum Selesai** | Panduan tersedia; pembuatan `.pbix` terkendala konektor MySQL |
| Publikasi Tautan Dashboard Online | **Belum Selesai** | Tautan Tableau Public / Power BI Service belum tersedia |
| Screenshot Bukti Pengerjaan | **Belum Selesai** | Folder `07_laporan/bukti_pengerjaan/` sudah disiapkan |
| Pembagian Tugas 4 Anggota | **Perlu Konfirmasi** | Belum ada daftar nama, NIM, dan pembagian peran anggota |
| Bukti Penggunaan AI (Ekspor HTML / Link) | **Perlu Konfirmasi** | Catatan per tahap sudah ada di chat; file ekspor HTML/link belum dilampirkan |
| Laporan Akhir PDF | **Belum Selesai** | Belum disusun menjadi file PDF pengumpulan LMS |

## 2. Daftar Pertanyaan / Informasi yang Perlu Dikonfirmasi

1. Apakah [dashboard_handphonetiam.twbx](../06_dashboard/tableau/dashboard_handphonetiam.twbx) sudah dapat dibuka tanpa error di Tableau setelah perbaikan skema XML?
2. Dashboard mana yang akan dipublikasikan secara online untuk laporan (Tableau Public atau Power BI Service), dan apa tautannya?
3. Siapa saja 4 anggota kelompok (Nama, NIM) dan bagaimana pembagian tugas masing-masing?
4. Bagaimana rencana pengeksporan bukti percakapan AI (HTML/link) untuk dilampirkan pada Bab 9 laporan?
5. Kapan pengumpulan akhir dan jadwal demo (pekan ke-15/16) untuk kelas `07Reg02`?
