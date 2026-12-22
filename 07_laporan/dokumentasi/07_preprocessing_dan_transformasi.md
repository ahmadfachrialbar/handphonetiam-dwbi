# 07 — Data Preprocessing dan Perancangan Transformasi

## A. Tujuan Tahapan
Tahap ini memperbaiki logika pembersihan teks, penanganan kamus slang, penyelesaian konflik bobot sentimen InSet, penanganan negasi, serta aturan deteksi enam jenis keluhan sebelum logika tersebut diterapkan pada ETL Pentaho.

## B. Tools dan Teknologi
- **Python 3.12 (`pandas`, `re`, `html`, `csv`)**: melakukan audit kata konflik InSet, analisis 100 kata slang tersering, serta pengujian aturan keluhan pada 100 ulasan acak (`random_state=42`).
- **Script Referensi:** [logika_transformasi_referensi.py](../../04_etl/logika_transformasi_referensi.py) (acuan logika, bukan alat ETL).

## C. Input
- Dataset utama (`shop_id = 113813`, `3.226` ulasan).
- `alay.csv`, `positive.tsv`, `negative.tsv`.

## D. Dasar Pertimbangan dan Pengambilan Keputusan
1. **Mengapa dibuat `lexicon_override.csv`:** Pada kamus InSet mentah terdapat **`1.142` kata tumpang tindih** antara `positive.tsv` dan `negative.tsv` (`189` kata di antaranya muncul pada ulasan toko ini). Pendekatan lama merata-ratakan bobotnya, sehingga kata `bagus` (`+2` dan `-4`) menjadi **`-1,0`**. Oleh karena itu, kata konflik tidak dirata-rata; `19` kata konflik yang sering muncul dan jelas polaritasnya ditetapkan secara eksplisit (`bagus=+2`, `cepat=+3`, `baik=+3`, `kasih=+2`, `rapi=+3`, `lumayan=+1`, `murah=+3`, `mudah=+4`, `ramah=+5`, `memuaskan=+5`, `suka=+3`, `cocok=+4`, `kuat=+2`, `senang=+5`, `rusak=-4`, `sayang=-3`, `maaf=-3`, `habis=-3`, `mati=-5`), sedangkan **`1.123` kata konflik lainnya diberi skor `0`**.
2. **Mengapa dibuat `alay_override.csv`:** Hasil pemeriksaan 100 kata slang tersering menunjukkan salah-peta pada `alay.csv` (contoh: `brg -> bareng`, `dah -> deh`, `d -> ada`, `minta -> meminta`, `da -> sudah`) dan kata slang toko yang belum terdaftar (`thx`, `tq`, `tks`, `trmksh`, `mantab`, `paking`, `cuman`, `recomended`, `tak`). Dibuat `27` aturan override agar normalisasi tetap akurat.
3. **Penanganan Negasi dan Teks Berulang:** Frasa negasi seperti `"tidak rusak"`, `"tidak ada cacat"`, `"tidak mengecewakan"`, `"tidak lama"`, `"tahan lama"`, dan `"belum lama"` dijaga dengan *negative lookbehind* agar tidak memicu flag keluhan. Teks berulang (`351` baris) dipertahankan karena merupakan ulasan singkat yang sah.
4. **Atribut Produk dan HTML:** Kode HTML didecode (`html.unescape`), kolom `sold` berakhiran `rb` dikalikan `1.000`, sedangkan nilai `broken` atau kosong diubah menjadi `NULL`.

## E. Langkah-Langkah Pengerjaan
1. Mengaudit `1.142` kata konflik InSet berdasarkan frekuensi kemunculan pada `shop_id = 113813` dan menghasilkan [lexicon_override.csv](../../04_etl/lexicon_override.csv).
2. Mengaudit 100 token slang tersering pada toko `113813` dan menghasilkan [alay_override.csv](../../04_etl/alay_override.csv) (`27` pemetaan).
3. Memperbarui regex 6 flag keluhan (`f_rusak`, `f_tidak_sesuai`, `f_kualitas`, `f_lambat`, `f_layanan`, `f_kemasan`) pada `logika_transformasi_referensi.py`.
4. Menguji logika pada 100 ulasan acak (`random_state=42`): dari `9` ulasan yang ter-flag, terdapat **`0` false positive** (semua merupakan keluhan nyata termasuk keluhan tersembunyi pada bintang 4); sedangkan `8` ulasan bintang 1–3 tidak ter-flag karena kalimat implisit/spesifik (misalnya beda warna `"pesen yg hitam dikirim yg putih"` atau netral `"Barang okelah"`).
5. Menjalankan ulang `logika_transformasi_referensi.py` untuk memperbarui sheet `EDA` dan `Data_Ulasan` pada `DWBI_handphonetiam.xlsx`.

## F. Output dan Hasil
- [lexicon_override.csv](../../04_etl/lexicon_override.csv) (`1.142` baris: `19` non-nol, `1.123` bernilai `0`).
- [alay_override.csv](../../04_etl/alay_override.csv) (`27` baris pemetaan).
- Pembaruan skor InSet rata-rata per rating: Rating 1 = `-11,92`, Rating 2 = `-8,11`, Rating 3 = `-2,21`, Rating 4 = `2,90`, Rating 5 = `4,94`.
- Deteksi kata kunci keluhan (bintang 1–3 / tersembunyi bintang 4–5) pada `logika_transformasi_referensi.py`: `f_rusak` (`109`/`36`), `f_tidak_sesuai` (`59`/`25`), `f_kualitas` (`46`/`14`), `f_lambat` (`39`/`66`), `f_layanan` (`7`/`2`), `f_kemasan` (`22`/`16`); total `234` dari `521` ulasan bintang 1–3 terklasifikasi.

## G. Validasi dan Pengujian
Uji negasi pada frasa `"tidak rusak"`, `"tidak ada cacat"`, `"tidak mengecewakan"`, dan `"tidak lama"` terbukti menghasilkan `0` pemicuan keluhan terkait.

## H. Kendala dan Penanganan
- **Kendala 1:** Pada uji sampel awal, frasa `"blm lama pakai"` sempat memicu `f_lambat` dan `"tak bisa nyala"` tidak terdeteksi karena `"tak"` belum dinormalisasi ke `"tidak"`. **Penanganan:** Menambahkan `(?<!belum )` pada regex `f_lambat` dan menambahkan `tak,tidak` ke `alay_override.csv`.
- **Kendala 2:** Penyimpanan `DWBI_handphonetiam.xlsx` sempat gagal (`PermissionError`) saat file terbuka di Excel. **Penanganan:** File ditutup oleh pengguna lalu skrip dijalankan ulang hingga sukses.

## I. Kesimpulan Tahapan
Logika preprocessing teks, kamus override, dan aturan keluhan telah tervalidasi dan siap diterjemahkan ke dalam langkah-langkah Pentaho Data Integration pada Tahap 8.

## J. Bukti Pengerjaan
- [lexicon_override.csv](../../04_etl/lexicon_override.csv), [alay_override.csv](../../04_etl/alay_override.csv), [logika_transformasi_referensi.py](../../04_etl/logika_transformasi_referensi.py).
- Folder bukti: [06_preprocessing](../bukti_pengerjaan/06_preprocessing/README.md).
