# 02 — Pencarian dan Pengumpulan Dataset

## A. Tujuan Tahapan
Tahap ini mendokumentasikan sumber, peran, struktur kolom, serta hasil pemeriksaan kelengkapan dataset utama dan seluruh dataset pendukung yang digunakan dalam pembangunan Data Warehouse.

## B. Tools dan Teknologi
- **Python (`pandas`, `csv`)**: menghitung jumlah baris, nilai unik, nilai kosong (*missing value*), serta memeriksa konsistensi antarfile CSV/TSV.
- **Microsoft Excel**: merangkum kamus data pada sheet `Sumber_Data` di [DWBI_handphonetiam.xlsx](../../03_rancangan/DWBI_handphonetiam.xlsx).

## C. Input
- Dataset utama: [Dataset tokopedia-product-reviews-2019.csv](../../02_data/utama/Dataset%20tokopedia-product-reviews-2019.csv)
- Dataset pendukung:
  - [alay.csv](../../02_data/pendukung/alay.csv)
  - [positive.tsv](../../02_data/pendukung/positive.tsv)
  - [negative.tsv](../../02_data/pendukung/negative.tsv)
  - [subkategori_produk.csv](../../02_data/pendukung/subkategori_produk.csv)

## D. Dasar Pertimbangan dan Pengambilan Keputusan
- **Dataset utama** diambil dari portal data terbuka Hugging Face (`https://huggingface.co/datasets/farhamu/tokopedia-product-reviews-2019`) sesuai ketentuan tugas besar yang mensyaratkan data utama dari portal data terbuka.
- **Pemilihan kamus pendukung:** Teks ulasan e-commerce Indonesia banyak menggunakan singkatan tidak baku (`brg`, `yg`, `ga`, `sdh`), sehingga diperlukan kamus normalisasi `alay.csv` (`https://github.com/nasalsabila/kamus-alay`) dan kamus sentimen berbahasa Indonesia `InSet` (`https://github.com/fajri91/InSet`).
- **Pembuatan `subkategori_produk.csv`:** Seluruh produk milik toko `handphonetiam` pada dataset mentah hanya memiliki satu label `category = 'handphone'`, padahal isi produknya beragam (audio, kabel, holder, vape, perkakas, dll.). Oleh karena itu dibuat pemetaan 10 subkategori berbasis kata kunci untuk `291` produk.

## E. Langkah-Langkah Pengerjaan
1. Memeriksa struktur dataset utama secara menyeluruh:
   - Total baris: `40.607` ulasan, `8` kolom (`text`, `rating`, `category`, `product_name`, `product_id`, `sold`, `shop_id`, `product_url`).
   - Cakupan penuh: `158` toko, `3.664` produk, `5` kategori, `37.301` teks unik, serta `14` nilai kosong pada kolom `sold`.
2. Menyaring dataset untuk `shop_id = 113813` (`handphonetiam`):
   - Jumlah ulasan: `3.226` baris, `291` produk unik, `0` nilai kosong (*missing value*) pada seluruh 8 kolom.
3. Memeriksa seluruh dataset pendukung:
   - `alay.csv`: `15.006` baris pemetaan (`4.331` kata slang unik).
   - `positive.tsv`: `3.609` entri kata berbobot positif (`+1` s.d. `+5`).
   - `negative.tsv`: `6.609` entri kata berbobot negatif (`-5` s.d. `-1`).
   - Gabungan unik `positive.tsv` dan `negative.tsv`: `9.074` kata unik, dengan **`1.142` kata tumpang tindih** (muncul di kedua file).
   - `subkategori_produk.csv`: `291` baris (`product_id`, `nama_produk`, `subkategori`), cocok 100% (`0` selisih ID) dengan `291` produk toko `113813`.

## F. Output dan Hasil
| Jenis | File | Ukuran / Jumlah Entri | Peran |
|---|---|---|---|
| Data Utama | `Dataset tokopedia-product-reviews-2019.csv` | `40.607` baris (`3.226` baris toko `113813`) | Sumber `fact_ulasan`, `dim_produk`, `dim_toko` |
| Pendukung | `alay.csv` | `15.006` baris (`4.331` slang unik) | Normalisasi teks tidak baku |
| Pendukung | `positive.tsv` & `negative.tsv` | `3.609` + `6.609` (`9.074` unik, `1.142` konflik) | Pembobotan skor sentimen InSet |
| Pendukung | `subkategori_produk.csv` | `291` produk dalam `10` subkategori | Sumber `dim_subkategori` |

## G. Validasi dan Pengujian
- Seluruh hitungan baris, nilai unik, dan `0` nilai kosong pada `shop_id = 113813` telah diverifikasi ulang langsung dari file CSV mentah menggunakan Python.
- Tautan sumber dataset utama telah diisikan ke sel `D3` sheet `Sumber_Data` pada `DWBI_handphonetiam.xlsx`.

## H. Kendala dan Penanganan
- **Kendala 1:** Pada `DWBI_handphonetiam.xlsx` awalnya sel `Sumber_Data!D3` masih berisi placeholder `"File CSV (isi nama portal dan tautan unduhnya)"`. **Penanganan:** Diperbarui dengan tautan Hugging Face resmi.
- **Kendala 2:** Ditemukan `1.142` kata tumpang tindih pada `positive.tsv` dan `negative.tsv` serta beberapa salah-peta pada `alay.csv`. **Penanganan:** Dicatat untuk diselesaikan pada tahap preprocessing menggunakan file override.

## I. Kesimpulan Tahapan
Seluruh dataset utama dan pendukung tersedia lengkap, bersih dari nilai kosong pada lingkup toko `113813`, dan siap dianalisis lebih lanjut pada tahap Data Understanding dan EDA.

## J. Bukti Pengerjaan
- Sheet `Sumber_Data` pada [DWBI_handphonetiam.xlsx](../../03_rancangan/DWBI_handphonetiam.xlsx).
- Folder bukti: [02_dataset](../bukti_pengerjaan/02_dataset/README.md).
