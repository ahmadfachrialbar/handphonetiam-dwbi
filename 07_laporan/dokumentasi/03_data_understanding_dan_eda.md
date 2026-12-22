# 03 — Data Understanding dan Exploratory Data Analysis (EDA)

## A. Tujuan Tahapan
Tahap ini bertujuan memahami karakteristik statistik, sebaran rating, distribusi produk dan subkategori, pola keluhan, serta mengidentifikasi masalah kualitas data pada `3.226` ulasan toko `handphonetiam` sebelum merancang skema dan pipeline ETL.

## B. Tools dan Teknologi
- **Python (`pandas`, `re`, `html`, `openpyxl`)**: melakukan agregasi statistik dan menghasilkan sheet `EDA`, `Produk`, dan `Data_Ulasan` melalui [logika_transformasi_referensi.py](../../04_etl/logika_transformasi_referensi.py).
- **Microsoft Excel**: menampilkan tabel dan grafik batang distribusi rating serta jenis keluhan pada [DWBI_handphonetiam.xlsx](../../03_rancangan/DWBI_handphonetiam.xlsx).

## C. Input
- Subset data `shop_id = 113813` (`3.226` ulasan, `291` produk) dari dataset utama.
- Kamus pendukung (`alay.csv`, `positive.tsv`, `negative.tsv`, `subkategori_produk.csv`) beserta file override hasil perbaikan logika teks.

## D. Dasar Pertimbangan dan Pengambilan Keputusan
- **Analisis ketidakseimbangan kelas:** Pemeriksaan distribusi rating diperlukan sejak awal untuk menentukan metrik evaluasi model data mining (memakai Precision, Recall, F1, bukan akurasi saja).
- **Deteksi keluhan tersembunyi:** Pengecekan kata kunci keluhan dilakukan tidak hanya pada bintang 1–3, tetapi juga pada bintang 4–5 untuk menangkap keluhan pelanggan yang tetap memberi rating tinggi.
- **Konversi `sold` di level produk:** Nilai `sold` berulang di setiap baris ulasan milik produk yang sama, sehingga harus diagregasi di level `product_id` (maksimum/unik per produk) agar tidak terjadi penghitungan ganda.

## E. Langkah-Langkah Pengerjaan
1. Menghitung distribusi rating 1–5, persentase, rata-rata skor InSet, dan panjang karakter teks.
2. Mengelompokkan `291` produk ke dalam `10` subkategori dan menghitung jumlah ulasan, rata-rata rating, serta persentase keluhan (`rating <= 3`) per subkategori.
3. Mengidentifikasi 10 produk dengan jumlah keluhan terbanyak dan memeriksa produk dengan minimum 20 ulasan (`29` produk).
4. Mengidentifikasi enam masalah kualitas data: kolom `sold` berformat teks (`rb`, `broken`), `sold` berulang per ulasan, entitas HTML (`&#40;`), bahasa slang/emoji, teks berulang (`351` baris identik, dipertahankan karena ulasan singkat yang sah), serta ketidaksesuaian antara rating dan isi teks (*label noise*).

## F. Output dan Hasil

### 1. Distribusi Rating (3.226 Ulasan)
| Rating | Jumlah Ulasan | Persentase | Rata-rata Skor InSet (Setelah Perbaikan) | Rata-rata Panjang (Huruf) |
|---:|---:|---:|---:|---:|
| 1 | 158 | 4,9% | -11,92 | 101 |
| 2 | 97 | 3,0% | -8,11 | 80 |
| 3 | 266 | 8,2% | -2,21 | 65 |
| 4 | 744 | 23,1% | 2,90 | 53 |
| 5 | 1.961 | 60,8% | 4,94 | 49 |

Total ulasan keluhan (`rating <= 3`) adalah **`521` ulasan (`16,15%`)**, sedangkan ulasan puas (`rating >= 4`) adalah **`2.705` ulasan (`83,85%`)**.

### 2. Distribusi per Subkategori
| Subkategori | Ulasan | Rata-rata Rating | Keluhan (1–3) | % Keluhan |
|---|---:|---:|---:|---:|
| Audio | 1.290 | 4,19 | 265 | 20,5% |
| Holder & Tripod HP | 424 | 4,41 | 56 | 13,2% |
| Rumah Tangga & Lainnya | 415 | 4,46 | 42 | 10,1% |
| Kabel & Charger | 302 | 4,57 | 26 | 8,6% |
| Komputer, Kamera & Gaming | 258 | 4,19 | 52 | 20,2% |
| Kecantikan & Kesehatan | 202 | 4,26 | 37 | 18,3% |
| Perkakas & Otomotif | 197 | 4,41 | 25 | 12,7% |
| Lampu & Senter | 82 | 4,35 | 13 | 15,9% |
| Vape | 45 | 4,53 | 5 | 11,1% |
| Powerbank | 11 | 4,82 | 0 | 0,0% |

### 3. Produk dengan Keluhan Terbanyak
Produk penyumbang keluhan tertinggi adalah **Headset Bluetooth Mini S530** (`759` ulasan, rating `4,10`, `176` keluhan / `23,2%`, `4.400` unit terjual), disusul **Tempelan / Perekat Gurita Hp** (`221` ulasan, rating `4,45`, `26` keluhan, `8.900` unit terjual), dan **LCD Writing Tablet Board 8.5 inch** (`80` ulasan, rating `4,16`, `19` keluhan).

## G. Validasi dan Pengujian
Seluruh angka pada tabel EDA telah dihitung ulang langsung dari CSV mentah dan dicocokkan dengan hasil formula Excel pada sheet `EDA` dan `Produk` di `DWBI_handphonetiam.xlsx`.

## H. Kendala dan Penanganan
- **Kendala:** Sebelum perbaikan InSet dan negasi, rata-rata skor InSet rating 4 (`1,14`) dan rating 5 (`2,64`) terlalu rendah karena kata `bagus` bernilai `-1`. **Penanganan:** Diperbaiki pada Tahap 0 sehingga skor rata-rata menjadi `2,90` (rating 4) dan `4,94` (rating 5).

## I. Kesimpulan Tahapan
EDA membuktikan bahwa ketidakpuasan pelanggan terpusat pada subkategori *Audio* dan *Komputer, Kamera & Gaming*, terdapat ketidakseimbangan kelas (`521` vs `2.705`), dan nilai `sold` wajib disimpan pada tabel dimensi produk. Temuan ini langsung menentukan rancangan KPI dan star schema.

## J. Bukti Pengerjaan
- Sheet `EDA`, `Produk`, dan `Data_Ulasan` pada [DWBI_handphonetiam.xlsx](../../03_rancangan/DWBI_handphonetiam.xlsx).
- Folder bukti: [03_eda](../bukti_pengerjaan/03_eda/README.md).
