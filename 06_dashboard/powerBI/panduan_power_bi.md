# Panduan Pembuatan Dashboard Power BI (1 Halaman, 1600 x 900)

Acuan gaya visual: `06_dashboard/referensi_dashboard.jpg`  
Sumber data: MySQL `localhost:3307`, database `dw_handphonetiam` (5 SQL Views dari `06_dashboard/views_dashboard.sql`).

---

## 1. Hubungkan Power BI Desktop ke MySQL
1. Buka **Power BI Desktop**.
2. Klik **Get Data -> More... -> Database -> MySQL database -> Connect**.
3. Isi:
   - **Server:** `localhost:3307`
   - **Database:** `dw_handphonetiam`
   - Klik **OK** -> pilih tab **Database**, isi **User name:** `root`, **Password:** *(kosongkan)* -> **Connect**.
   *(Jika muncul pesan konektor MySQL belum terpasang, unduh MySQL Connector/NET dari situs resmi MySQL lalu restart Power BI Desktop).*
4. Pada jendela **Navigator**, centang **5 view berikut** lalu klik **Load**:
   - `vw_kpi_ringkasan`
   - `vw_ulasan_subkategori`
   - `vw_jenis_keluhan`
   - `vw_prioritas_produk`
   - `vw_ringkasan_dm`
5. Buka tab **Model view** (ikon relasi di kiri): pastikan **tidak ada** relasi antara `vw_kpi_ringkasan` dan `vw_ulasan_subkategori`/`vw_prioritas_produk`, agar **Slicer Subkategori tidak mengubah 5 Kartu KPI**.

---

## 2. Atur Ukuran Halaman & Warna (Ikuti Gambar Referensi)
1. Klik area kosong kanvas -> panel **Format your report page**:
   - **Canvas settings -> Type:** `Custom`, **Height:** `900`, **Width:** `1600`.
   - **Canvas background -> Color:** `#F1F5F9` (abu muda), **Transparency:** `0%`.
2. *(Hiasan bar kiri seperti gambar referensi)*: **Insert -> Shapes -> Rectangle** di sisi kiri (`Width: 56`, `Height: 900`, warna putih `#FFFFFF`), tambahkan ikon/teks dekoratif kecil jika diinginkan.
3. Setiap panel grafik/tabel memakai: **Background:** `#FFFFFF`, **Visual border:** On (warna `#E2E8F0`, **Rounded corners:** `8 px`).
4. Palet aksen:
   - **Puas:** Biru `#3B82F6`
   - **Keluhan ringan:** Ungu `#7C3AED`
   - **Keluhan parah / Tidak Tercapai:** Merah `#EF4444`

---

## 3. Susunan Visual (Klik per Klik, Tanpa Gulir)

### Baris 1 (Atas): 5 Kartu KPI (`vw_kpi_ringkasan`)
Buat **5 visual Card (atau New Card)** berjajar horizontal di atas (`y: 20..145`):
1. **KPI-1 Rata-rata Rating:** Nilai `kpi1_rata_rating` (`4,32`) | Sublabel: `Target ≥ 4,50 • Tidak Tercapai`
2. **KPI-2 Ulasan Puas (4–5):** Nilai `kpi2_persen_puas` (`83,8%`) | Sublabel: `Target ≥ 90,0% • Tidak Tercapai`
3. **KPI-3 Ulasan Parah (1–2):** Nilai `kpi3_persen_parah` (`7,9%`) | Sublabel: `Target ≤ 5,0% • Tidak Tercapai`
4. **KPI-4 Produk (≥20 ulasan) Rating ≥4,5:** Nilai `kpi4_persen_produk_45` (`31,0%`) | Sublabel: `Target ≥ 70,0% • Tidak Tercapai`
5. **KPI-5 Unit Terjual Produk Rating ≥4,5:** Nilai `kpi5_persen_unit_45` (`29,4%`) | Sublabel: `Target ≥ 60,0% • Tidak Tercapai`
- Pastikan pada **Format -> Edit interactions**, saat Slicer Subkategori dipilih, ikon **None** (lingkaran dicoret) aktif pada ke-5 Kartu KPI.

### Baris 2 (Tengah): Komposisi Ulasan (`vw_ulasan_subkategori`)
1. **Tengah Kiri (lebar ~940 px):** **Stacked column chart** (atau *Stacked bar chart*):
   - **X-axis:** `subkategori`
   - **Y-axis:** `Sum of jumlah_ulasan`
   - **Legend:** `tingkat_kepuasan` (`Puas` = `#3B82F6`, `Keluhan ringan` = `#7C3AED`, `Keluhan parah` = `#EF4444`)
   - Judul: `SEBARAN ULASAN PER SUBKATEGORI`
2. **Tengah Kanan (lebar ~540 px):** **Donut chart**:
   - **Legend:** `tingkat_kepuasan` (warna sama: Biru, Ungu, Merah)
   - **Values:** `Sum of jumlah_ulasan`
   - Letakkan **Card** kecil transparan tepat di tengah lubang donut menampilkan `total_ulasan` (`3.226`) dari `vw_kpi_ringkasan`.
   - Judul: `KOMPOSISI TINGKAT KEPUASAN`

### Baris 3: Jenis Keluhan & Ringkasan Data Mining
1. **Baris 3 Kiri (~740 px):** **Stacked bar chart** dari `vw_jenis_keluhan`:
   - **Y-axis:** `jenis_keluhan`
   - **X-axis:** `keluhan_bintang_1_3` (`#EF4444`) dan `tersembunyi_bintang_4_5` (`#7C3AED`)
   - Judul: `JENIS KELUHAN (TERMASUK TERSEMBUNYI BINTANG 4-5)`
2. **Baris 3 Kanan (~740 px):** **Table** dari `vw_ringkasan_dm`:
   - Kolom: `model_name`, `precision_pct`, `recall_pct`, `f1_pct`, `tp`, `fn`, `fp`, `status_model`
   - Judul: `RINGKASAN DATA MINING (PREDIKSI KELUHAN)`

### Baris 4 (Bawah): Prioritas Produk + Slicer Subkategori
1. **Slicer** di kanan atas panel tabel: Field `subkategori` (dari `vw_prioritas_produk`, style **Dropdown** atau **Tile**).
2. **Table** dari `vw_prioritas_produk`:
   - Kolom: `produk`, `subkategori`, `ulasan`, `rating`, `keluhan`, `unit_terjual`
   - Klik panah pada `unit_terjual` dan `rating` di panel *Columns* -> pastikan **Don't summarize** (atau `Average` untuk `rating`), **jangan** menjumlahkan dari fakta.
   - Urutkan (*Sort descending*) berdasarkan `keluhan`.

### Baris 5 (Paling Bawah): 3 Rekomendasi Singkat (Text Box)
Tambahkan **Insert -> Text box** putih di bagian paling bawah (`y: 805..885`) berisi 3 poin:
1. **Prioritas QC Produk Audio (Headset S530):** `Headset Bluetooth Mini S530` menyumbang `176` dari `521` keluhan (`33,8%`, rating `4,10`, `4.400` unit terjual) dengan keluhan utama `Rusak / tidak berfungsi` (`115` bintang 1–3, `45` tersembunyi).
2. **Perbaiki Akurasi Kirim & Kemasan:** Tekan `Tidak sesuai / salah kirim` (`59` + `26` tersembunyi) dan `Kemasan buruk` (`23` + `16`) lewat cek varian/warna sebelum kirim dan tambah *bubble wrap*.
3. **Deteksi Dini Keluhan Pengiriman:** `Pengiriman lambat` memiliki `81` keluhan tersembunyi di bintang 4–5; pakai model `Logistic Regression` (`Recall 74,0%`, `F1 58,8%`) untuk memantau teks keluhan sebelum rating produk laris (misal `Tempelan Gurita Hp`, `8.900` unit, rating `4,45`) turun.

---

## 4. Publikasi & Cara Membagikan Tautan Online
1. Simpan file sebagai `06_dashboard/dashboard_handphonetiam.pbix`.
2. Di Power BI Desktop, klik **Home -> Publish -> Save -> pilih My workspace**.
3. Buka https://app.powerbi.com -> masuk ke **My workspace** -> buka laporan `dashboard_handphonetiam`.
4. Untuk mendapatkan tautan online:
   - **Opsi A (Umum/Publik, bila diizinkan admin tenant):** `File -> Embed report -> Publish to web (public) -> Create embed code -> Publish` -> salin URL publik.
   - **Opsi B (Akun kampus/organisasi):** klik **Share** di kanan atas -> ubah akses ke *People in your organization* -> **Copy link**.
5. Cantumkan tautan tersebut di laporan akhir (`07_laporan/`) dan pastikan bisa dibuka tanpa login (atau sesuai akses dosen).
