# 10 — Pengembangan Model Data Mining

## A. Tujuan Tahapan
Tahap ini membangun dan membandingkan model klasifikasi prediktif untuk mendeteksi ulasan keluhan (`flag_keluhan = 1`, yaitu `rating <= 3`) hanya dari teks ulasan, guna mendukung deteksi dini keluhan pelanggan dan pemantauan KPI.

## B. Tools dan Teknologi
- **Python 3.12**: `scikit-learn` (`TfidfVectorizer`, `DummyClassifier`, `LogisticRegression`, `LinearSVC`, `RandomForestClassifier`, metrik evaluasi), `pandas`, `numpy`, `pymysql`.
- **Skrip:** [train_klasifikasi_keluhan.py](../../05_data_mining/train_klasifikasi_keluhan.py).

## C. Input
- Data `3.226` ulasan dari tabel MySQL `dw_handphonetiam.fact_ulasan` (kolom `ulasan_key`, `produk_key`, `subkategori_key`, `teks_ulasan`, `flag_keluhan`).
- Kamus normalisasi `alay.csv` dan `alay_override.csv`.

## D. Dasar Pertimbangan dan Pengambilan Keputusan
1. **Pencegahan Kebocoran Label (*Data Leakage*):** Kolom `rating`, `nilai_rating`, `flag_puas`, dan `flag_parah` **dilarang keras** masuk sebagai fitur prediktor karena `flag_keluhan` diturunkan langsung dari `rating <= 3`. Model hanya menerima fitur teks `teks_ulasan`.
2. **Penanganan Data Tidak Seimbang:** Kelas keluhan hanya berjumlah `521` dari `3.226` ulasan (`16,15%`). Oleh karena itu dilakukan *stratified split* 80/20 (`2.580` latih dengan `417` keluhan; `646` uji dengan `104` keluhan) serta penerapan `class_weight='balanced'`.
3. **Pemilihan Metrik:** Akurasi saja menyesatkan pada data tidak seimbang (baseline selalu menebak mayoritas mencapai akurasi `83,90%` namun gagal mendeteksi satu pun keluhan). Evaluasi utama menggunakan **Precision, Recall, F1-score pada kelas keluhan (1)**, dan **Confusion Matrix**.
4. **Representasi Teks:** Menggunakan `TfidfVectorizer(ngram_range=(1, 2), min_df=2, max_features=5000)` yang di-*fit* hanya pada `X_train` agar tidak terjadi kebocoran distribusi data uji.

## E. Langkah-Langkah Pengerjaan
1. Mengambil data dari `fact_ulasan` dan menormalisasi `teks_ulasan` memakai `alay.csv` + `alay_override.csv`.
2. Memecah data secara *stratified* (`test_size=0.20`, `random_state=42`).
3. Melatih dan menguji 1 *baseline* dan 3 model klasifikasi:
   - `Baseline (Most Frequent)` (`DummyClassifier`)
   - `Logistic Regression (balanced)`
   - `LinearSVC (balanced)`
   - `Random Forest (balanced)` (`n_estimators=200`)
4. Memilih model terbaik berdasarkan nilai `F1` tertinggi pada kelas keluhan.

## F. Output dan Hasil

### Hasil Evaluasi Data Uji (`646` Ulasan; `104` Keluhan Aktual)
| Model | Accuracy | Precision (Keluhan) | Recall (Keluhan) | F1 (Keluhan) | Confusion Matrix (TN / FP / FN / TP) |
|---|---:|---:|---:|---:|---|
| Baseline (Most Frequent) | 0,8390 | 0,0000 | 0,0000 | 0,0000 | 542 / 0 / 104 / 0 |
| **Logistic Regression (balanced)** | **0,8328** | **0,4873** | **0,7404** | **0,5878** | **461 / 81 / 27 / 77** |
| LinearSVC (balanced) | 0,8498 | 0,5271 | 0,6538 | 0,5837 | 481 / 61 / 36 / 68 |
| Random Forest (balanced) | 0,8437 | 0,5118 | 0,6250 | 0,5628 | 480 / 62 / 39 / 65 |

- **Model Terbaik:** **Logistic Regression (balanced)** dengan `F1 = 0,5878` dan `Recall = 0,7404` (`77` dari `104` keluhan berhasil ditangkap).
- **Kaitan dengan KPI:** Sebagian dari `FP = 81` merupakan ulasan bintang 4–5 yang secara teks mengandung keluhan (*keluhan tersembunyi*). Deteksi dini ini membantu pemilik toko menindaklanjuti produk bermasalah sebelum rating produk turun di bawah `4,50` (mendukung `KPI-1`, `KPI-2`, `KPI-3`, `KPI-4`, dan `KPI-5`).

## G. Validasi dan Pengujian
Seluruh eksperimen dijalankan ulang melalui `python 05_data_mining/train_klasifikasi_keluhan.py` dan hasilnya tersimpan konsisten pada [hasil_evaluasi_model.csv](../../05_data_mining/hasil_evaluasi_model.csv) serta [prediksi_keluhan_test.csv](../../05_data_mining/prediksi_keluhan_test.csv).

## H. Kendala dan Penanganan
- **Kendala:** Beberapa ulasan bintang 1–3 berisi teks netral/positif singkat (misalnya `"Barang okelah"`) sehingga secara intrinsik sulit diprediksi dari teks saja (`FN = 27` pada Logistic Regression). **Penanganan:** Hal ini didokumentasikan sebagai keterbatasan *label noise* pada data ulasan.

## I. Kesimpulan Tahapan
Model Logistic Regression (balanced) memberikan keseimbangan terbaik dalam menangkap keluhan pelanggan (`Recall 74,0%`, `F1 58,8%`) dibandingkan baseline maupun dua model pembanding lainnya.

## J. Bukti Pengerjaan
- [train_klasifikasi_keluhan.py](../../05_data_mining/train_klasifikasi_keluhan.py)
- [hasil_evaluasi_model.csv](../../05_data_mining/hasil_evaluasi_model.csv) dan [prediksi_keluhan_test.csv](../../05_data_mining/prediksi_keluhan_test.csv)
- Folder bukti: [09_data_mining](../bukti_pengerjaan/09_data_mining/README.md).
