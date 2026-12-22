# Panduan Dashboard Tableau (`dashboard_handphonetiam.twbx`)

## 1. Cara Membuka di Tableau
1. Buka **Tableau Desktop** atau **Tableau Public** (gratis).
2. Pilih **File -> Open** -> buka `06_dashboard/tableau/dashboard_handphonetiam.twbx`.
   *(Gunakan `.twbx` karena sudah membungkus 5 file CSV hasil query MySQL `views_dashboard.sql` di dalam `data/`, sehingga langsung tampil tanpa setup MySQL driver).*
3. Buka tab **Dashboard_handphonetiam** (ukuran tetap `1600 x 900`, 1 halaman penuh tanpa gulir).

## 2. Cek Filter & Isi Dashboard
- **5 Kartu KPI** (`KPI_1` s.d. `KPI_5`): memakai sumber data terpisah `vw_kpi_ringkasan`, tidak berubah saat filter subkategori dipilih.
- **Tengah Kiri & Kanan:** `Sebaran_Subkategori` (batang bertumpuk: Biru = Puas, Ungu = Keluhan ringan, Merah = Keluhan parah) & `Komposisi_Kepuasan` (donut + total `3.226` di tengah).
- **Baris 3:** `Jenis_Keluhan` (bintang 1–3 dan tersembunyi bintang 4–5) & `Ringkasan_DM`.
- **Bawah:** `Prioritas_Produk` + filter `subkategori`, serta 3 rekomendasi singkat di paling bawah.

## 3. Cara Publish & Bagikan Tautan Online (Tableau Public)
1. Pastikan sudah login ke akun Tableau Public.
2. Klik **Server -> Tableau Public -> Save to Tableau Public As...**.
3. Beri nama (misal `Dashboard_handphonetiam_DWBI`) -> **Save**.
4. Setelah terbuka di browser, klik ikon **Share** -> salin **Link** untuk dicantumkan di laporan akhir (`07_laporan/`).
