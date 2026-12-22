"""Klasifikasi prediktif flag_keluhan (rating <= 3) dari teks ulasan.

Mengambil data dari dw_handphonetiam.fact_ulasan (tanpa fitur rating/nilai_rating/
flag_puas/flag_parah agar bebas kebocoran label), melakukan stratified split 80/20,
membandingkan baseline dengan beberapa model klasifikasi, dan menyimpan hasil ke
tabel baru dm_evaluasi_model dan dm_prediksi_keluhan di MySQL.
"""

from pathlib import Path
import csv
import re
import numpy as np
import pandas as pd
import pymysql
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.svm import LinearSVC

BASE = Path(__file__).resolve().parent.parent
OUT_DIR = Path(__file__).resolve().parent

DB_CFG = dict(
    host="localhost",
    port=3307,
    user="root",
    password="",
    database="dw_handphonetiam",
    charset="utf8mb4",
)


def load_alay_map() -> dict:
    """Muat kamus alay dan alay_override untuk normalisasi teks ulasan."""
    alay = {}
    with open(BASE / "02_data" / "pendukung" / "alay.csv", encoding="utf-8", errors="replace") as f:
        for row in csv.DictReader(f):
            alay.setdefault(row["slang"], row["formal"])
    with open(BASE / "04_etl" / "alay_override.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            alay[row["slang"]] = row["formal"]
    return alay


def normalize_text(text: str, alay: dict) -> str:
    """Ubah teks ke huruf kecil, ambil huruf alfabet, dan normalisasi slang."""
    tokens = re.findall(r"[a-z]+", str(text).lower())
    return " ".join(alay.get(w, w) for w in tokens)


def main():
    conn = pymysql.connect(**DB_CFG)
    df = pd.read_sql(
        "SELECT ulasan_key, produk_key, subkategori_key, teks_ulasan, flag_keluhan FROM fact_ulasan",
        conn,
    )

    alay = load_alay_map()
    df["teks_bersih"] = df["teks_ulasan"].map(lambda t: normalize_text(t, alay))

    X_train, X_test, y_train, y_test, idx_train, idx_test = train_test_split(
        df["teks_bersih"],
        df["flag_keluhan"],
        df.index,
        test_size=0.20,
        stratify=df["flag_keluhan"],
        random_state=42,
    )

    vec = TfidfVectorizer(ngram_range=(1, 2), min_df=2, max_features=5000)
    X_tr_vec = vec.fit_transform(X_train)
    X_te_vec = vec.transform(X_test)

    models = [
        ("Baseline (Most Frequent)", True, DummyClassifier(strategy="most_frequent")),
        (
            "Logistic Regression (balanced)",
            False,
            LogisticRegression(class_weight="balanced", C=1.0, max_iter=1000, random_state=42),
        ),
        (
            "LinearSVC (balanced)",
            False,
            LinearSVC(class_weight="balanced", C=1.0, random_state=42),
        ),
        (
            "Random Forest (balanced)",
            False,
            RandomForestClassifier(
                n_estimators=200, class_weight="balanced", random_state=42, n_jobs=-1
            ),
        ),
    ]

    eval_rows = []
    preds_by_model = {}

    for name, is_base, clf in models:
        clf.fit(X_tr_vec, y_train)
        y_pred = clf.predict(X_te_vec)

        if hasattr(clf, "predict_proba"):
            prob = clf.predict_proba(X_te_vec)[:, 1]
        elif hasattr(clf, "decision_function"):
            raw_score = clf.decision_function(X_te_vec)
            prob = 1.0 / (1.0 + np.exp(-raw_score))
        else:
            prob = y_pred.astype(float)

        tn, fp, fn, tp = confusion_matrix(y_test, y_pred).ravel()
        eval_rows.append(
            {
                "model_name": name,
                "is_baseline": int(is_base),
                "accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
                "precision_keluhan": round(float(precision_score(y_test, y_pred, zero_division=0)), 4),
                "recall_keluhan": round(float(recall_score(y_test, y_pred, zero_division=0)), 4),
                "f1_keluhan": round(float(f1_score(y_test, y_pred, zero_division=0)), 4),
                "tn": int(tn),
                "fp": int(fp),
                "fn": int(fn),
                "tp": int(tp),
            }
        )
        preds_by_model[name] = (y_pred, prob)

    eval_df = pd.DataFrame(eval_rows)
    non_base = eval_df[eval_df["is_baseline"] == 0]
    best_name = non_base.loc[non_base["f1_keluhan"].idxmax(), "model_name"]
    eval_df["is_best"] = (eval_df["model_name"] == best_name).astype(int)

    best_pred, best_prob = preds_by_model[best_name]
    test_df = df.loc[idx_test, ["ulasan_key", "produk_key", "subkategori_key", "flag_keluhan"]].copy()
    test_df = test_df.rename(columns={"flag_keluhan": "flag_keluhan_aktual"})
    test_df["prediksi_keluhan"] = best_pred.astype(int)
    test_df["skor_kepercayaan"] = np.round(best_prob, 4)
    test_df["model_terbaik"] = best_name

    # Simpan ke CSV
    eval_df.to_csv(OUT_DIR / "hasil_evaluasi_model.csv", index=False)
    test_df.to_csv(OUT_DIR / "prediksi_keluhan_test.csv", index=False)

    # Simpan ke tabel baru MySQL tanpa mengubah tabel existing
    with conn.cursor() as cur:
        cur.execute("DROP TABLE IF EXISTS dm_evaluasi_model")
        cur.execute(
            """
            CREATE TABLE dm_evaluasi_model (
                id INT AUTO_INCREMENT PRIMARY KEY,
                model_name VARCHAR(80) NOT NULL,
                is_baseline TINYINT NOT NULL,
                accuracy DECIMAL(5,4) NOT NULL,
                precision_keluhan DECIMAL(5,4) NOT NULL,
                recall_keluhan DECIMAL(5,4) NOT NULL,
                f1_keluhan DECIMAL(5,4) NOT NULL,
                tn INT NOT NULL,
                fp INT NOT NULL,
                fn INT NOT NULL,
                tp INT NOT NULL,
                is_best TINYINT NOT NULL
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """
        )
        cur.executemany(
            """
            INSERT INTO dm_evaluasi_model
            (model_name, is_baseline, accuracy, precision_keluhan, recall_keluhan, f1_keluhan, tn, fp, fn, tp, is_best)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            [
                (
                    r.model_name, r.is_baseline, r.accuracy, r.precision_keluhan,
                    r.recall_keluhan, r.f1_keluhan, r.tn, r.fp, r.fn, r.tp, r.is_best,
                )
                for r in eval_df.itertuples()
            ],
        )

        cur.execute("DROP TABLE IF EXISTS dm_prediksi_keluhan")
        cur.execute(
            """
            CREATE TABLE dm_prediksi_keluhan (
                ulasan_key INT PRIMARY KEY,
                produk_key INT NOT NULL,
                subkategori_key INT NOT NULL,
                flag_keluhan_aktual TINYINT NOT NULL,
                prediksi_keluhan TINYINT NOT NULL,
                skor_kepercayaan DECIMAL(5,4) NOT NULL,
                model_terbaik VARCHAR(80) NOT NULL
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """
        )
        cur.executemany(
            """
            INSERT INTO dm_prediksi_keluhan
            (ulasan_key, produk_key, subkategori_key, flag_keluhan_aktual, prediksi_keluhan, skor_kepercayaan, model_terbaik)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            [
                (
                    int(r.ulasan_key), int(r.produk_key), int(r.subkategori_key),
                    int(r.flag_keluhan_aktual), int(r.prediksi_keluhan),
                    float(r.skor_kepercayaan), str(r.model_terbaik),
                )
                for r in test_df.itertuples()
            ],
        )
    conn.commit()
    conn.close()

    print(f"Total: {len(df)} | Train: {len(X_train)} (keluhan={int(y_train.sum())}) | Test: {len(X_test)} (keluhan={int(y_test.sum())})")
    print(eval_df.to_string(index=False))
    print(f"Model terbaik (F1 keluhan): {best_name}")


if __name__ == "__main__":
    main()
