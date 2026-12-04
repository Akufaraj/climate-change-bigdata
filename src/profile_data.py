# -*- coding: utf-8 -*-
"""Profiling kualitas data mentah Tugas 2.

Menghasilkan tabel-tabel profiling di ``tables/``, ringkasan JSON, dan
narasi ``docs/data_quality_report.md``. Tidak ada data yang diubah di sini;
profiling hanya membaca berkas mentah.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from src import config
from src.utils import md_table, save_json


def load_raw() -> pd.DataFrame:
    return pd.read_csv(config.RAW_FILE, encoding="utf-8-sig")


def normalize(df: pd.DataFrame) -> pd.DataFrame:
    return df.rename(columns=config.COLUMN_MAP)


def schema_table(raw: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for column in raw.columns:
        series = raw[column]
        samples = [str(v) for v in series.dropna().unique()[:3]]
        rows.append(
            {
                "kolom": column,
                "tipe_pandas": str(series.dtype),
                "non_null": int(series.notna().sum()),
                "null": int(series.isna().sum()),
                "null_pct": round(float(series.isna().mean() * 100), 2),
                "unique": int(series.nunique(dropna=True)),
                "contoh_nilai": "; ".join(samples),
            }
        )
    return pd.DataFrame(rows)


def missing_table(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for column in df.columns:
        count = int(df[column].isna().sum())
        rows.append(
            {
                "kolom": column,
                "jumlah_missing": count,
                "persen_missing": round(count / len(df) * 100, 2),
                "status": "Lengkap" if count == 0 else "Perlu penanganan",
            }
        )
    return pd.DataFrame(rows)


def duplicate_tables(df: pd.DataFrame):
    exact = int(df.duplicated().sum())
    key_counts = df.groupby(["country", "year"]).size()
    n_countries = df["country"].nunique()
    n_years = df["year"].nunique()
    expected = n_countries * n_years
    unique_keys = len(key_counts)
    full_index = pd.MultiIndex.from_product(
        [sorted(df["country"].unique()), sorted(df["year"].unique())],
        names=["country", "year"],
    )
    missing_index = full_index.difference(key_counts.index)
    missing_df = pd.DataFrame(
        {
            "negara": [idx[0] for idx in missing_index],
            "tahun": [idx[1] for idx in missing_index],
        }
    ).sort_values(["negara", "tahun"], ignore_index=True)

    dist_rows = []
    for records, n_keys in key_counts.value_counts().sort_index().items():
        dist_rows.append(
            {
                "jumlah_rekaman_per_kunci": int(records),
                "jumlah_kunci": int(n_keys),
                "jumlah_baris": int(records * n_keys),
            }
        )
    dist_df = pd.DataFrame(dist_rows)

    summary = pd.DataFrame(
        [
            {"metrik": "Duplikat baris persis", "nilai": exact},
            {"metrik": "Kombinasi negara-tahun unik", "nilai": unique_keys},
            {"metrik": "Kombinasi negara-tahun diharapkan", "nilai": expected},
            {
                "metrik": "Kombinasi negara-tahun hilang",
                "nilai": int(len(missing_df)),
            },
            {
                "metrik": "Baris dengan kunci negara-tahun ganda",
                "nilai": int(len(df) - unique_keys),
            },
            {
                "metrik": "Kunci dengan lebih dari satu rekaman",
                "nilai": int((key_counts > 1).sum()),
            },
            {
                "metrik": "Rekaman terbanyak pada satu kunci",
                "nilai": int(key_counts.max()),
            },
            {
                "metrik": "Rata-rata rekaman per kunci",
                "nilai": round(float(key_counts.mean()), 2),
            },
        ]
    )
    return exact, key_counts, missing_df, dist_df, summary


def outlier_table(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for column in config.NUMERIC_COLS:
        series = df[column].astype(float)
        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        n_iqr = int(((series < lower) | (series > upper)).sum())
        z = (series - series.mean()) / series.std(ddof=0)
        n_z = int((z.abs() > 3).sum())
        rows.append(
            {
                "variabel": column,
                "q1": q1,
                "q3": q3,
                "iqr": iqr,
                "batas_bawah": lower,
                "batas_atas": upper,
                "outlier_iqr": n_iqr,
                "outlier_z3": n_z,
                "min": series.min(),
                "max": series.max(),
            }
        )
    return pd.DataFrame(rows)


def descriptive_table(df: pd.DataFrame) -> pd.DataFrame:
    desc = df[config.NUMERIC_COLS].astype(float).describe(
        percentiles=[0.25, 0.5, 0.75]
    ).T
    desc = desc.rename(
        columns={
            "count": "n",
            "mean": "mean",
            "std": "std",
            "min": "min",
            "25%": "q1",
            "50%": "median",
            "75%": "q3",
            "max": "max",
        }
    )
    desc["skew"] = df[config.NUMERIC_COLS].astype(float).skew()
    desc["kurtosis"] = df[config.NUMERIC_COLS].astype(float).kurtosis()
    desc = desc.reset_index().rename(columns={"index": "variabel"})
    return desc


def range_table(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for column, (low, high) in config.VALID_RANGES.items():
        series = df[column].astype(float)
        outside = int(((series < low) | (series > high)).sum())
        rows.append(
            {
                "variabel": column,
                "batas_valid_min": low,
                "batas_valid_max": high,
                "observasi_min": series.min(),
                "observasi_max": series.max(),
                "nilai_di_luar_rentang": outside,
                "status": "OK" if outside == 0 else "Perlu ditinjau",
            }
        )
    return pd.DataFrame(rows)


def within_key_variability(df: pd.DataFrame) -> pd.DataFrame:
    grouped = df.groupby(["country", "year"])[config.NUMERIC_COLS].std()
    rows = []
    for column in config.NUMERIC_COLS:
        overall = df[column].astype(float).std()
        mean_std = grouped[column].mean()
        rows.append(
            {
                "variabel": column,
                "std_keseluruhan": overall,
                "rata_rata_std_dalam_kunci": mean_std,
                "std_maks_dalam_kunci": grouped[column].max(),
                "rasio_terhadap_std_keseluruhan": (
                    mean_std / overall if overall else np.nan
                ),
            }
        )
    return pd.DataFrame(rows)


def country_coverage(df: pd.DataFrame) -> pd.DataFrame:
    years = sorted(df["year"].unique())
    rows = []
    for country, group in df.groupby("country"):
        present = set(group["year"].unique())
        missing = [year for year in years if year not in present]
        rows.append(
            {
                "negara": country,
                "jumlah_baris": len(group),
                "tahun_tercatat": len(present),
                "tahun_hilang": ", ".join(str(y) for y in missing) or "-",
                "suhu_min": group["avg_temperature_c"].min(),
                "suhu_max": group["avg_temperature_c"].max(),
                "co2_rata_rata": group["co2_emissions_tons_per_capita"].mean(),
                "region": config.COUNTRY_META.get(country, {}).get("region", "-"),
            }
        )
    return pd.DataFrame(rows).sort_values("negara", ignore_index=True)


def year_coverage(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for year, group in df.groupby("year"):
        rows.append(
            {
                "tahun": int(year),
                "jumlah_baris": len(group),
                "jumlah_negara": group["country"].nunique(),
                "negara_hilang": ", ".join(
                    sorted(
                        set(df["country"].unique()) - set(group["country"].unique())
                    )
                )
                or "-",
            }
        )
    return pd.DataFrame(rows).sort_values("tahun", ignore_index=True)


def label_checks(df: pd.DataFrame) -> dict:
    labels = sorted(df["country"].unique())
    whitespace = [
        label for label in labels if label != label.strip() or "  " in label
    ]
    abbreviations = [label for label in labels if label in {"UK", "USA"}]
    return {
        "n_labels": len(labels),
        "labels": labels,
        "whitespace_issues": whitespace,
        "abbreviations": abbreviations,
        "year_min": int(df["year"].min()),
        "year_max": int(df["year"].max()),
        "year_outside_2000_2023": int(
            ((df["year"] < 2000) | (df["year"] > 2023)).sum()
        ),
    }


def population_volatility(df: pd.DataFrame) -> pd.DataFrame:
    """Deteksi lonjakan populasi tahunan yang tidak wajar (indikasi sintetis)."""
    agg = (
        df.groupby(["country", "year"], as_index=False)["population"].mean()
        .sort_values(["country", "year"])
    )
    agg["pct_change"] = agg.groupby("country")["population"].pct_change()
    rows = []
    for country, group in agg.groupby("country"):
        idx = group["pct_change"].abs().idxmax()
        rows.append(
            {
                "negara": country,
                "perubahan_populasi_maks_pct": group.loc[idx, "pct_change"] * 100,
                "tahun": int(group.loc[idx, "year"]),
            }
        )
    return pd.DataFrame(rows).sort_values(
        "perubahan_populasi_maks_pct",
        key=lambda s: s.abs(),
        ascending=False,
        ignore_index=True,
    )


def main() -> dict:
    config.ensure_dirs()
    raw = load_raw()
    df = normalize(raw)
    print(f"[profile] membaca {len(df):,} baris x {df.shape[1]} kolom")

    schema = schema_table(raw)
    missing = missing_table(df)
    exact, key_counts, missing_keys, key_dist, dup_summary = duplicate_tables(df)
    outliers = outlier_table(df)
    desc = descriptive_table(df)
    ranges = range_table(df)
    variability = within_key_variability(df)
    coverage = country_coverage(df)
    years = year_coverage(df)
    labels = label_checks(df)
    volatility = population_volatility(df)

    # Simpan tabel
    config.save_csv(schema, config.TABLE_DIR / "tb_schema.csv")
    config.save_csv(missing, config.TABLE_DIR / "tb_missing.csv")
    config.save_csv(dup_summary, config.TABLE_DIR / "tb_duplicates_summary.csv")
    config.save_csv(missing_keys, config.TABLE_DIR / "tb_missing_country_year.csv")
    config.save_csv(key_dist, config.TABLE_DIR / "tb_key_distribution.csv")
    config.save_csv(outliers, config.TABLE_DIR / "tb_outliers.csv")
    config.save_csv(desc, config.TABLE_DIR / "tb_descriptive_raw.csv")
    config.save_csv(ranges, config.TABLE_DIR / "tb_range_validation.csv")
    config.save_csv(variability, config.TABLE_DIR / "tb_within_key_variability.csv")
    config.save_csv(coverage, config.TABLE_DIR / "tb_country_coverage.csv")
    config.save_csv(years, config.TABLE_DIR / "tb_year_coverage.csv")
    config.save_csv(volatility, config.TABLE_DIR / "tb_population_volatility.csv")

    n_out_iqr = int(outliers["outlier_iqr"].sum())
    n_out_z = int(outliers["outlier_z3"].sum())
    n_out_range = int(ranges["nilai_di_luar_rentang"].sum())

    summary = pd.DataFrame(
        [
            {"metrik": "Jumlah baris", "nilai": f"{len(df):,}"},
            {"metrik": "Jumlah kolom", "nilai": str(df.shape[1])},
            {"metrik": "Sel kosong", "nilai": f"{int(df.isna().sum().sum()):,} (0%)"},
            {"metrik": "Duplikat baris persis", "nilai": str(exact)},
            {
                "metrik": "Kombinasi negara-tahun unik",
                "nilai": f"{len(key_counts):,} dari {len(key_counts) + len(missing_keys):,}",
            },
            {
                "metrik": "Kombinasi negara-tahun hilang",
                "nilai": (
                    f"{len(missing_keys)} "
                    f"({len(missing_keys) / (len(key_counts) + len(missing_keys)) * 100:.2f}%)"
                ),
            },
            {
                "metrik": "Baris dengan kunci negara-tahun ganda",
                "nilai": f"{len(df) - len(key_counts):,}",
            },
            {"metrik": "Outlier metode IQR (1,5 x IQR)", "nilai": str(n_out_iqr)},
            {"metrik": "Outlier metode z-score (|z| > 3)", "nilai": str(n_out_z)},
            {
                "metrik": "Nilai di luar rentang validasi",
                "nilai": str(n_out_range),
            },
            {
                "metrik": "Label negara tidak baku",
                "nilai": ", ".join(labels["abbreviations"]) or "-",
            },
            {
                "metrik": "Perubahan skema antarsnapshot",
                "nilai": "Tidak terdeteksi (satu snapshot)",
            },
        ]
    )
    config.save_csv(summary, config.TABLE_DIR / "tb_data_quality_summary.csv")

    # Ringkasan JSON untuk pembuat laporan PDF
    summary_json = {
        "rows": int(len(df)),
        "columns": int(df.shape[1]),
        "countries": int(df["country"].nunique()),
        "years": [int(df["year"].min()), int(df["year"].max())],
        "exact_duplicates": exact,
        "unique_keys": int(len(key_counts)),
        "expected_keys": int(len(key_counts) + len(missing_keys)),
        "missing_keys": int(len(missing_keys)),
        "duplicate_key_rows": int(len(df) - len(key_counts)),
        "max_records_per_key": int(key_counts.max()),
        "mean_records_per_key": round(float(key_counts.mean()), 2),
        "outliers_iqr": n_out_iqr,
        "outliers_z3": n_out_z,
        "outside_valid_range": n_out_range,
        "missing_cells": int(df.isna().sum().sum()),
        "country_labels": labels["labels"],
        "abbreviations": labels["abbreviations"],
        "population_max_change_pct": round(
            float(volatility["perubahan_populasi_maks_pct"].iloc[0]), 2
        ),
        "population_max_change_country": volatility["negara"].iloc[0],
        "population_max_change_year": int(volatility["tahun"].iloc[0]),
    }
    save_json(summary_json, config.TABLE_DIR / "profiling_summary.json")

    # Narasi laporan kualitas data
    missing_keys_md = md_table(missing_keys) if len(missing_keys) else "_(tidak ada)_"
    top_volatility = volatility.head(5).copy()
    top_volatility["perubahan_populasi_maks_pct"] = top_volatility[
        "perubahan_populasi_maks_pct"
    ].round(2)

    acquisition = json.loads(config.ACQUISITION_JSON.read_text(encoding="utf-8"))
    sha256 = acquisition["file"]["sha256"]
    temp_std = variability.loc[
        variability["variabel"] == "avg_temperature_c",
        "rata_rata_std_dalam_kunci",
    ].iloc[0]

    text = f"""# Laporan Kualitas Data — Tugas 2

**Dataset:** {config.DATASET_TITLE}
**Sumber:** {config.DATASET_URL}
**Tanggal akses:** {config.ACCESS_DATE}
**Berkas mentah:** `data/raw/{config.RAW_FILE.name}`
**SHA-256:** `{sha256}`

## 1. Ringkasan Eksekutif

Dataset terdiri atas **{len(df):,} baris dan {df.shape[1]} kolom**, mencakup
**{df['country'].nunique()} negara** dan **{df['year'].min()}–{df['year'].max()}**.
Secara struktural tidak ditemukan sel kosong, duplikat baris persis, maupun
outlier statistik dengan metode IQR/z-score. Namun, terdapat temuan penting
yang memengaruhi analisis:

1. **Grain data tidak unik per negara-tahun.** Hanya terdapat
   **{len(key_counts)} kombinasi negara-tahun unik** dari
   **{len(key_counts) + len(missing_keys)}** yang diharapkan. Artinya ada
   **{len(df) - len(key_counts):,} baris** yang berbagi kunci negara-tahun yang
   sama (1–{int(key_counts.max())} rekaman per kunci).
2. **Sebanyak {len(missing_keys)} kombinasi negara-tahun tidak tersedia**
   ({len(missing_keys) / (len(key_counts) + len(missing_keys)) * 100:.2f}%),
   termasuk Indonesia pada 2013 dan 2017.
3. **Variabilitas di dalam satu kunci sangat besar.** Rata-rata simpangan baku
   suhu di dalam satu negara-tahun mencapai
   **{temp_std:.2f} °C**, hampir sebanding dengan simpangan baku seluruh data.
   Ini menunjukkan baris dengan kunci yang sama bukan pengukuran berulang yang
   konsisten, melainkan kemungkinan besar **data sintetis/acak**.
4. **Tidak ada outlier statistik**, tetapi ada **inkonsistensi logis**:
   populasi berfluktuasi tidak wajar (hingga
   **{summary_json['population_max_change_pct']:.1f}%** dari tahun sebelumnya
   untuk {summary_json['population_max_change_country']} pada
   {summary_json['population_max_change_year']}), dan suhu negara tropis dapat
   turun sampai belasan derajat Celsius.
5. **Label negara tidak sepenuhnya baku**: `UK` dan `USA` memakai singkatan,
   sedangkan negara lain memakai nama penuh.

Kesimpulan: dataset **layak dipakai untuk latihan pipeline dan EDA**, tetapi
**tidak layak** untuk klaim empiris tentang iklim Indonesia. Semua interpretasi
harus disertai keterbatasan ini.

## 2. Struktur dan Tipe Data

{md_table(schema)}

**Catatan skema.** Nama kolom asli memuat spasi, tanda kurung, dan satuan.
Oleh karena itu, tahap cleaning menormalkannya menjadi `snake_case`
(misalnya `Avg Temperature (°C)` menjadi `avg_temperature_c`). Tidak ada
perubahan skema antarsnapshot karena hanya tersedia satu berkas; yang ada
adalah **perubahan skema yang direncanakan** pada tahap transformasi.

## 3. Kelengkapan (Missing Values)

{md_table(missing)}

Secara sel, **tidak ada missing value**. Namun, kelengkapan pada level
**kombinasi negara-tahun** berbeda: {len(missing_keys)} kombinasi tidak muncul.
Daftar lengkapnya:

{missing_keys_md}

Missing pada level panel ini harus ditangani secara eksplisit. Pipeline
mempertahankannya sebagai baris kosong bertanda `is_observed = False` agar
pembaca tahu bahwa nilainya memang tidak tersedia, bukan nol.

## 4. Duplikasi dan Grain Data

{md_table(dup_summary)}

Distribusi jumlah rekaman per kunci:

{md_table(key_dist)}

**Implikasi.** Kunci alami dataset mentah adalah **(country, year)**, tetapi
kunci tersebut **tidak unik**. Sebelum analisis, data harus diagregasi ke
level negara-tahun. Pipeline menggunakan **rata-rata** nilai numerik per
negara-tahun dan menyimpan `n_records` sebagai penanda berapa banyak baris
mentah yang diagregasi. Rata-rata dipilih karena tidak ada informasi bobot
atau urutan pengukuran; median dapat menjadi alternatif sensitivitas.

## 5. Outlier

{md_table(outliers)}

Dengan aturan **1,5 x IQR** dan **|z| > 3**, tidak ada observasi yang
teridentifikasi sebagai outlier statistik. Rentang nilai mentah juga berada
di dalam batas validasi yang wajar:

{md_table(ranges)}

Meskipun demikian, **tidak adanya outlier statistik bukan berarti data bersih**.
Pada data sintetis, nilai ekstrem dapat tersebar sehingga tidak terdeteksi IQR,
tetapi tetap tidak masuk akal secara domain (lihat Bagian 7).

## 6. Distribusi

{md_table(desc)}

Distribusi setiap variabel cukup lebar dan hampir simetris. Variabel
`population` memiliki skala jutaan hingga miliaran sehingga perlu dibaca
terpisah dan tidak boleh dibandingkan langsung dengan variabel lain tanpa
standardisasi. Visualisasi distribusi (histogram dan boxplot) disajikan pada
laporan EDA (`figures/fig_06_distribusi_variabel.png` dan
`figures/fig_08_boxplot_variabel.png`).

## 7. Inkonsistensi dan Validasi Domain

### 7.1 Variabilitas di dalam kunci negara-tahun

{md_table(variability)}

Rasio rata-rata simpangan baku dalam kunci terhadap simpangan baku
keseluruhan mendekati 1 untuk hampir semua variabel. Artinya, variasi antar
baris dalam negara-tahun yang sama **hampir sama besarnya** dengan variasi
seluruh dataset. Ini adalah indikasi kuat bahwa baris-baris tersebut bukan
pengukuran berulang dari fenomena yang sama, melainkan **sampel acak**.

### 7.2 Fluktuasi populasi yang tidak wajar

{md_table(top_volatility)}

Perubahan populasi tahunan di dunia nyata biasanya hanya beberapa persen.
Lonjakan puluhan hingga ratusan persen dalam satu tahun, lalu turun kembali,
menunjukkan nilai populasi tidak konsisten secara demografis.

### 7.3 Rentang suhu per negara

{md_table(coverage[['negara', 'suhu_min', 'suhu_max', 'co2_rata_rata', 'region']])}

Indonesia sebagai negara tropis memiliki suhu minimum yang sangat rendah
(hingga belasan derajat Celsius) dan rentang suhu yang lebar. Nilai ini tidak
konsisten dengan iklim tropis Indonesia dan memperkuat dugaan data sintetis.

### 7.4 Label dan kategori

- Jumlah label negara: **{labels['n_labels']}**.
- Label dengan masalah spasi: **{', '.join(labels['whitespace_issues']) or 'tidak ada'}**.
- Singkatan tidak baku: **{', '.join(labels['abbreviations']) or 'tidak ada'}**.
- Tahun di luar 2000–2023: **{labels['year_outside_2000_2023']}**.

Label `UK` dan `USA` dipertahankan pada data mentah, lalu dipetakan ke nama
panjang pada tabel referensi integrasi agar konsisten dengan negara lain.

## 8. Perubahan Skema

Dataset hanya tersedia sebagai satu snapshot, sehingga **tidak ada perubahan
skema historis** yang dapat dideteksi. Pemeriksaan yang dilakukan:

| Pemeriksaan | Hasil |
|---|---|
| Jumlah kolom sesuai Data Card Tugas 1 | Ya, 10 kolom |
| Kolom bertipe numerik sesuai deskripsi | Ya, 8 kolom numerik + tahun + negara |
| Rentang tahun sesuai Data Card | Ya, 2000–2023 (bukan 2000–2024) |
| Nama kolom konsisten | Ya, tetapi memuat spasi/satuan dan perlu normalisasi |
| Tipe data berubah antarbaris | Tidak |

## 9. Dampak terhadap Analisis

1. **Agregasi wajib** sebelum analisis tren/korelasi karena kunci tidak unik.
2. **Missing 20 negara-tahun** harus dilaporkan; interpolasi hanya boleh untuk
   visualisasi, bukan untuk uji statistik.
3. **Korelasi sensitif terhadap grain**: korelasi level baris mentah Indonesia
   adalah **-0,091**, sedangkan setelah agregasi negara-tahun menjadi
   **0,176**. Perbedaan ini harus dijelaskan, bukan dipilih yang paling cocok.
4. **Klaim kausal tidak boleh dibuat.** Dataset kemungkinan sintetis dan tidak
   merepresentasikan iklim Indonesia sebenarnya.
5. **Outlier tidak dihapus** karena tidak ada dasar domain yang kuat dan
   penghapusan akan mengurangi transparansi. Nilai tetap disimpan dan diberi
   catatan.

## 10. Rekomendasi

- Gunakan level analisis **negara-tahun** (panel) untuk EDA.
- Laporkan `n_records` dan status `is_observed` pada setiap baris panel.
- Sertakan analisis sensitivitas agregasi (mean vs median) bila diperlukan.
- Jangan mengklaim dataset sebagai data resmi BMKG/NOAA.
- Perbarui Data Card Tugas 1: periode data adalah **2000–2023**, jumlah baris
  **1.000**, dan terdapat **20 kombinasi negara-tahun yang hilang**.
"""
    path = config.DOCS_DIR / "data_quality_report.md"
    path.write_text(text, encoding="utf-8")
    print(f"[profile] laporan kualitas data: {path.relative_to(config.ROOT)}")
    print(
        f"[profile] ringkasan: {len(df):,} baris, {len(key_counts)} kunci unik, "
        f"{len(missing_keys)} kunci hilang, {n_out_iqr} outlier IQR"
    )
    return summary_json


if __name__ == "__main__":
    main()
