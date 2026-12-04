# -*- coding: utf-8 -*-
"""Cleaning, integrasi, dan transformasi data Tugas 2.

Alur:
1. Baca data mentah apa adanya.
2. Normalisasi nama kolom dan tipe data.
3. Validasi rentang dan tandai (bukan hapus) nilai bermasalah.
4. Simpan versi baris-level yang sudah bersih.
5. Agregasi ke grain negara-tahun (mean dan median untuk sensitivitas).
6. Bentuk panel lengkap 15 negara x 24 tahun dan tandai observasi hilang.
7. Integrasikan referensi negara (region, income group, nama panjang).
8. Turunkan variabel analitis (anomali suhu, indeks CO2, dekade, dsb.).
9. Tulis data siap analisis ke ``data/processed/``.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from src import config
from src.utils import md_table, save_json


def load_raw() -> pd.DataFrame:
    return pd.read_csv(config.RAW_FILE, encoding="utf-8-sig")


def clean_records(raw: pd.DataFrame) -> tuple[pd.DataFrame, list[dict]]:
    """Bersihkan data baris-level tanpa mengubah nilai asli."""
    steps = []
    df = raw.rename(columns=config.COLUMN_MAP).copy()
    steps.append(
        {
            "langkah": "Normalisasi nama kolom",
            "sebelum": f"{raw.shape[1]} kolom",
            "sesudah": f"{df.shape[1]} kolom snake_case",
            "keterangan": "Pemetaan 1:1, tidak ada kolom hilang",
        }
    )

    df.insert(0, "record_id", np.arange(1, len(df) + 1))
    df["country"] = df["country"].astype(str).str.strip()
    df["year"] = pd.to_numeric(df["year"], errors="coerce").astype("Int64")
    for column in config.NUMERIC_COLS:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    steps.append(
        {
            "langkah": "Trim label negara dan cast tipe",
            "sebelum": f"{len(df):,} baris",
            "sesudah": f"{len(df):,} baris",
            "keterangan": "country di-strip; year dan 8 variabel numerik di-cast",
        }
    )

    # Validasi rentang: tandai, jangan hapus.
    df["flag_out_of_range"] = False
    range_flags = {}
    for column, (low, high) in config.VALID_RANGES.items():
        flag = (df[column] < low) | (df[column] > high)
        range_flags[column] = int(flag.sum())
        df["flag_out_of_range"] = df["flag_out_of_range"] | flag
    steps.append(
        {
            "langkah": "Validasi rentang domain",
            "sebelum": f"{len(df):,} baris",
            "sesudah": f"{int(df['flag_out_of_range'].sum())} baris ditandai",
            "keterangan": "Nilai di luar rentang wajar ditandai, tidak dihapus",
        }
    )

    before = len(df)
    df = df.drop_duplicates(
        subset=["year", "country"] + config.NUMERIC_COLS
    ).reset_index(drop=True)
    df["record_id"] = np.arange(1, len(df) + 1)
    steps.append(
        {
            "langkah": "Hapus duplikat baris persis",
            "sebelum": f"{before:,} baris",
            "sesudah": f"{len(df):,} baris",
            "keterangan": f"{before - len(df)} baris duplikat dihapus",
        }
    )

    key_counts = df.groupby(["country", "year"]).size()
    df["n_records_in_key"] = df.groupby(["country", "year"])[
        "record_id"
    ].transform("size")
    df["is_duplicate_key"] = df["n_records_in_key"] > 1
    steps.append(
        {
            "langkah": "Tandai kunci negara-tahun ganda",
            "sebelum": f"{len(df):,} baris",
            "sesudah": f"{int(df['is_duplicate_key'].sum()):,} baris bertanda",
            "keterangan": (
                f"{len(key_counts):,} kunci unik; "
                f"{len(df) - len(key_counts):,} baris berbagi kunci"
            ),
        }
    )

    return df, steps


def build_country_reference() -> pd.DataFrame:
    rows = []
    for country in sorted(config.COUNTRY_META):
        meta = config.COUNTRY_META[country]
        rows.append(
            {
                "country": country,
                "country_full": {
                    "UK": "United Kingdom",
                    "USA": "United States",
                }.get(country, country),
                "region": meta["region"],
                "income_group": meta["income_group"],
                "is_asean": country == "Indonesia",
                "is_comparator": country in config.COMPARATOR_COUNTRIES,
            }
        )
    return pd.DataFrame(rows)


def aggregate_country_year(records: pd.DataFrame) -> pd.DataFrame:
    """Agregasi ke grain negara-tahun: mean (utama) dan median (sensitivitas)."""
    named = {"n_records": ("record_id", "size")}
    for column in config.NUMERIC_COLS:
        named[column] = (column, "mean")
    named["avg_temperature_c_median"] = ("avg_temperature_c", "median")
    named["co2_emissions_tons_per_capita_median"] = (
        "co2_emissions_tons_per_capita",
        "median",
    )
    agg = (
        records.groupby(["country", "year"], as_index=False)
        .agg(**named)
        .sort_values(["country", "year"], ignore_index=True)
    )
    return agg


def build_panel(agg: pd.DataFrame, reference: pd.DataFrame) -> pd.DataFrame:
    countries = sorted(reference["country"])
    years = sorted(agg["year"].unique())
    panel = pd.MultiIndex.from_product(
        [countries, years], names=["country", "year"]
    ).to_frame(index=False)

    panel = panel.merge(agg, on=["country", "year"], how="left")
    panel["n_records"] = panel["n_records"].fillna(0).astype(int)
    panel["is_observed"] = panel["n_records"] > 0
    panel["missing_reason"] = np.where(
        panel["is_observed"],
        "",
        "Tidak ada rekaman pada dataset sumber",
    )

    panel = panel.merge(reference, on="country", how="left")
    panel["year"] = panel["year"].astype(int)
    panel["decade"] = (panel["year"] // 10) * 10

    # Baseline suhu 2000-2004 per negara; fallback ke rata-rata seluruh periode.
    baseline = (
        panel.loc[panel["year"].between(2000, 2004)]
        .groupby("country")["avg_temperature_c"]
        .mean()
    )
    fallback = panel.groupby("country")["avg_temperature_c"].mean()
    baseline = baseline.fillna(fallback)
    panel["temp_baseline_2000_2004"] = panel["country"].map(baseline)
    panel["temp_anomaly_c"] = (
        panel["avg_temperature_c"] - panel["temp_baseline_2000_2004"]
    )

    # Perubahan dan indeks terhadap tahun 2000.
    base_2000 = (
        panel.loc[panel["year"] == 2000]
        .set_index("country")[
            ["co2_emissions_tons_per_capita", "avg_temperature_c"]
        ]
    )
    panel["co2_2000"] = panel["country"].map(
        base_2000["co2_emissions_tons_per_capita"]
    )
    panel["temp_2000"] = panel["country"].map(base_2000["avg_temperature_c"])
    panel["co2_change_from_2000"] = (
        panel["co2_emissions_tons_per_capita"] - panel["co2_2000"]
    )
    panel["temp_change_from_2000"] = (
        panel["avg_temperature_c"] - panel["temp_2000"]
    )
    panel["co2_index_2000"] = (
        panel["co2_emissions_tons_per_capita"] / panel["co2_2000"] * 100
    )

    ordered = [
        "country",
        "country_full",
        "year",
        "decade",
        "region",
        "income_group",
        "is_asean",
        "is_comparator",
        "is_observed",
        "n_records",
        "missing_reason",
    ] + config.NUMERIC_COLS + [
        "avg_temperature_c_median",
        "co2_emissions_tons_per_capita_median",
        "temp_baseline_2000_2004",
        "temp_anomaly_c",
        "co2_2000",
        "temp_2000",
        "co2_change_from_2000",
        "temp_change_from_2000",
        "co2_index_2000",
    ]
    return panel[ordered].sort_values(["country", "year"], ignore_index=True)


def build_data_dictionary() -> pd.DataFrame:
    grain_raw = "1 baris = 1 rekaman mentah; kunci (country, year) tidak unik"
    grain_panel = "1 baris = 1 negara-tahun (panel lengkap)"
    rows = [
        {
            "nama_kolom": "record_id",
            "nama_asli": "-",
            "tipe": "integer",
            "satuan": "-",
            "deskripsi": "Nomor unik rekaman baris-level setelah cleaning",
            "peran": "identifikator",
            "grain": grain_raw,
            "missing": "Tidak ada",
        },
        {
            "nama_kolom": "country",
            "nama_asli": "Country",
            "tipe": "string",
            "satuan": "-",
            "deskripsi": "Nama negara (15 kategori, termasuk UK dan USA)",
            "peran": "kunci komposit",
            "grain": "keduanya",
            "missing": "Tidak ada",
        },
        {
            "nama_kolom": "country_full",
            "nama_asli": "-",
            "tipe": "string",
            "satuan": "-",
            "deskripsi": "Nama panjang negara hasil integrasi label",
            "peran": "atribut referensi",
            "grain": grain_panel,
            "missing": "Tidak ada",
        },
        {
            "nama_kolom": "year",
            "nama_asli": "Year",
            "tipe": "integer",
            "satuan": "tahun",
            "deskripsi": "Tahun observasi, 2000-2023",
            "peran": "kunci komposit",
            "grain": "keduanya",
            "missing": "Tidak ada",
        },
        {
            "nama_kolom": "decade",
            "nama_asli": "-",
            "tipe": "integer",
            "satuan": "dekade",
            "deskripsi": "Dekade tahun (2000, 2010, 2020) untuk agregasi deskriptif",
            "peran": "turunan",
            "grain": grain_panel,
            "missing": "Tidak ada",
        },
        {
            "nama_kolom": "region",
            "nama_asli": "-",
            "tipe": "string",
            "satuan": "-",
            "deskripsi": "Benua/region negara dari tabel referensi",
            "peran": "atribut referensi",
            "grain": grain_panel,
            "missing": "Tidak ada",
        },
        {
            "nama_kolom": "income_group",
            "nama_asli": "-",
            "tipe": "string",
            "satuan": "-",
            "deskripsi": "Kelompok pendapatan negara (konteks, bukan variabel iklim)",
            "peran": "atribut referensi",
            "grain": grain_panel,
            "missing": "Tidak ada",
        },
        {
            "nama_kolom": "is_asean",
            "nama_asli": "-",
            "tipe": "boolean",
            "satuan": "-",
            "deskripsi": "Penanda negara ASEAN (hanya Indonesia pada dataset ini)",
            "peran": "turunan",
            "grain": grain_panel,
            "missing": "Tidak ada",
        },
        {
            "nama_kolom": "is_comparator",
            "nama_asli": "-",
            "tipe": "boolean",
            "satuan": "-",
            "deskripsi": "Penanda negara pembanding: Indonesia, India, China, USA",
            "peran": "turunan",
            "grain": grain_panel,
            "missing": "Tidak ada",
        },
        {
            "nama_kolom": "is_observed",
            "nama_asli": "-",
            "tipe": "boolean",
            "satuan": "-",
            "deskripsi": "True jika kombinasi negara-tahun ada di data mentah",
            "peran": "penanda kualitas",
            "grain": grain_panel,
            "missing": "Tidak ada",
        },
        {
            "nama_kolom": "n_records",
            "nama_asli": "-",
            "tipe": "integer",
            "satuan": "baris",
            "deskripsi": "Jumlah rekaman mentah yang diagregasi pada negara-tahun",
            "peran": "penanda kualitas",
            "grain": grain_panel,
            "missing": "0 untuk negara-tahun yang tidak tersedia",
        },
        {
            "nama_kolom": "missing_reason",
            "nama_asli": "-",
            "tipe": "string",
            "satuan": "-",
            "deskripsi": "Alasan nilai panel kosong",
            "peran": "penanda kualitas",
            "grain": grain_panel,
            "missing": "String kosong bila teramati",
        },
        {
            "nama_kolom": "avg_temperature_c",
            "nama_asli": "Avg Temperature (°C)",
            "tipe": "float",
            "satuan": "°C",
            "deskripsi": "Suhu rata-rata tahunan negara (rata-rata rekaman mentah)",
            "peran": "target eksploratif",
            "grain": grain_panel,
            "missing": "20 negara-tahun (5,56%)",
        },
        {
            "nama_kolom": "co2_emissions_tons_per_capita",
            "nama_asli": "CO2 Emissions (Tons/Capita)",
            "tipe": "float",
            "satuan": "ton CO2/kapita/tahun",
            "deskripsi": "Emisi CO2 per kapita (rata-rata rekaman mentah)",
            "peran": "prediktor utama",
            "grain": grain_panel,
            "missing": "20 negara-tahun (5,56%)",
        },
        {
            "nama_kolom": "sea_level_rise_mm",
            "nama_asli": "Sea Level Rise (mm)",
            "tipe": "float",
            "satuan": "mm",
            "deskripsi": "Kenaikan permukaan laut",
            "peran": "fitur",
            "grain": grain_panel,
            "missing": "20 negara-tahun (5,56%)",
        },
        {
            "nama_kolom": "rainfall_mm",
            "nama_asli": "Rainfall (mm)",
            "tipe": "float",
            "satuan": "mm/tahun",
            "deskripsi": "Curah hujan tahunan",
            "peran": "fitur",
            "grain": grain_panel,
            "missing": "20 negara-tahun (5,56%)",
        },
        {
            "nama_kolom": "population",
            "nama_asli": "Population",
            "tipe": "float",
            "satuan": "jiwa",
            "deskripsi": "Populasi negara",
            "peran": "fitur/konteks",
            "grain": grain_panel,
            "missing": "20 negara-tahun (5,56%)",
        },
        {
            "nama_kolom": "renewable_energy_pct",
            "nama_asli": "Renewable Energy (%)",
            "tipe": "float",
            "satuan": "%",
            "deskripsi": "Pangsa energi terbarukan",
            "peran": "fitur",
            "grain": grain_panel,
            "missing": "20 negara-tahun (5,56%)",
        },
        {
            "nama_kolom": "extreme_weather_events",
            "nama_asli": "Extreme Weather Events",
            "tipe": "float",
            "satuan": "kejadian/tahun",
            "deskripsi": "Jumlah kejadian cuaca ekstrem",
            "peran": "fitur",
            "grain": grain_panel,
            "missing": "20 negara-tahun (5,56%)",
        },
        {
            "nama_kolom": "forest_area_pct",
            "nama_asli": "Forest Area (%)",
            "tipe": "float",
            "satuan": "%",
            "deskripsi": "Persentase luas hutan",
            "peran": "fitur",
            "grain": grain_panel,
            "missing": "20 negara-tahun (5,56%)",
        },
        {
            "nama_kolom": "avg_temperature_c_median",
            "nama_asli": "-",
            "tipe": "float",
            "satuan": "°C",
            "deskripsi": "Median suhu pada rekaman mentah per negara-tahun (sensitivitas)",
            "peran": "turunan",
            "grain": grain_panel,
            "missing": "20 negara-tahun (5,56%)",
        },
        {
            "nama_kolom": "co2_emissions_tons_per_capita_median",
            "nama_asli": "-",
            "tipe": "float",
            "satuan": "ton CO2/kapita/tahun",
            "deskripsi": "Median CO2 per kapita per negara-tahun (sensitivitas)",
            "peran": "turunan",
            "grain": grain_panel,
            "missing": "20 negara-tahun (5,56%)",
        },
        {
            "nama_kolom": "temp_baseline_2000_2004",
            "nama_asli": "-",
            "tipe": "float",
            "satuan": "°C",
            "deskripsi": "Rata-rata suhu negara 2000-2004 sebagai baseline anomali",
            "peran": "turunan",
            "grain": grain_panel,
            "missing": "Tidak ada (fallback rata-rata periode)",
        },
        {
            "nama_kolom": "temp_anomaly_c",
            "nama_asli": "-",
            "tipe": "float",
            "satuan": "°C",
            "deskripsi": "Selisih suhu terhadap baseline 2000-2004",
            "peran": "turunan",
            "grain": grain_panel,
            "missing": "Mengikuti missing suhu",
        },
        {
            "nama_kolom": "co2_2000",
            "nama_asli": "-",
            "tipe": "float",
            "satuan": "ton CO2/kapita",
            "deskripsi": "Nilai CO2 per kapita tahun 2000 per negara",
            "peran": "turunan",
            "grain": grain_panel,
            "missing": "Japan 2000 (tidak tersedia)",
        },
        {
            "nama_kolom": "temp_2000",
            "nama_asli": "-",
            "tipe": "float",
            "satuan": "°C",
            "deskripsi": "Nilai suhu tahun 2000 per negara",
            "peran": "turunan",
            "grain": grain_panel,
            "missing": "Japan 2000 (tidak tersedia)",
        },
        {
            "nama_kolom": "co2_change_from_2000",
            "nama_asli": "-",
            "tipe": "float",
            "satuan": "ton CO2/kapita",
            "deskripsi": "Perubahan CO2 per kapita terhadap tahun 2000",
            "peran": "turunan",
            "grain": grain_panel,
            "missing": "Mengikuti missing CO2/2000",
        },
        {
            "nama_kolom": "temp_change_from_2000",
            "nama_asli": "-",
            "tipe": "float",
            "satuan": "°C",
            "deskripsi": "Perubahan suhu terhadap tahun 2000",
            "peran": "turunan",
            "grain": grain_panel,
            "missing": "Mengikuti missing suhu/2000",
        },
        {
            "nama_kolom": "co2_index_2000",
            "nama_asli": "-",
            "tipe": "float",
            "satuan": "indeks (2000=100)",
            "deskripsi": "Indeks CO2 per kapita dengan tahun 2000 sebagai basis",
            "peran": "turunan",
            "grain": grain_panel,
            "missing": "Mengikuti missing CO2/2000",
        },
    ]
    return pd.DataFrame(rows)


def main() -> dict:
    config.ensure_dirs()
    raw = load_raw()
    records, steps = clean_records(raw)
    reference = build_country_reference()
    agg = aggregate_country_year(records)
    panel = build_panel(agg, reference)
    dictionary = build_data_dictionary()

    indonesia = panel.loc[panel["country"] == "Indonesia"].copy()

    config.save_csv(records, config.RECORDS_CLEAN_FILE)
    config.save_csv(panel, config.PANEL_FILE)
    config.save_csv(indonesia, config.INDONESIA_FILE)
    config.save_csv(reference, config.COUNTRY_REF_FILE)
    config.save_csv(dictionary, config.TABLE_DIR / "data_dictionary.csv")

    # Sensitivitas agregasi untuk Indonesia.
    ind_obs = indonesia.dropna(
        subset=["co2_emissions_tons_per_capita", "avg_temperature_c"]
    )
    r_mean, p_mean = stats.pearsonr(
        ind_obs["co2_emissions_tons_per_capita"],
        ind_obs["avg_temperature_c"],
    )
    r_median, p_median = stats.pearsonr(
        ind_obs["co2_emissions_tons_per_capita_median"],
        ind_obs["avg_temperature_c_median"],
    )
    ind_raw = raw[raw["Country"] == "Indonesia"]
    r_raw, p_raw = stats.pearsonr(
        ind_raw["CO2 Emissions (Tons/Capita)"],
        ind_raw["Avg Temperature (°C)"],
    )

    steps.append(
        {
            "langkah": "Agregasi ke grain negara-tahun",
            "sebelum": f"{len(records):,} baris",
            "sesudah": f"{len(agg):,} baris",
            "keterangan": "Mean untuk analisis utama; median disimpan untuk sensitivitas",
        }
    )
    steps.append(
        {
            "langkah": "Pembentukan panel lengkap",
            "sebelum": f"{len(agg):,} baris teramati",
            "sesudah": f"{len(panel):,} baris (15 negara x 24 tahun)",
            "keterangan": f"{int((~panel['is_observed']).sum())} baris ditandai tidak teramati",
        }
    )
    steps.append(
        {
            "langkah": "Integrasi referensi negara",
            "sebelum": f"{panel['country'].nunique()} label negara",
            "sesudah": f"{panel['country'].nunique()} baris referensi",
            "keterangan": "Menambah country_full, region, income_group, is_asean, is_comparator",
        }
    )
    steps.append(
        {
            "langkah": "Derivasi variabel analitis",
            "sebelum": "23 kolom dasar panel",
            "sesudah": f"{len(panel.columns)} kolom",
            "keterangan": (
                "decade, temp_anomaly_c, co2_change_from_2000, "
                "temp_change_from_2000, co2_index_2000"
            ),
        }
    )

    # Catatan cleaning
    steps_df = pd.DataFrame(steps)
    sensitivity = pd.DataFrame(
        [
            {
                "level": "Baris mentah Indonesia",
                "n": len(ind_raw),
                "r_pearson": r_raw,
                "p_value": p_raw,
            },
            {
                "level": "Agregasi mean negara-tahun",
                "n": len(ind_obs),
                "r_pearson": r_mean,
                "p_value": p_mean,
            },
            {
                "level": "Agregasi median negara-tahun",
                "n": len(ind_obs),
                "r_pearson": r_median,
                "p_value": p_median,
            },
        ]
    )
    config.save_csv(sensitivity, config.TABLE_DIR / "tb_aggregation_sensitivity.csv")

    dictionary_md = md_table(
        dictionary[
            [
                "nama_kolom",
                "tipe",
                "satuan",
                "peran",
                "missing",
                "deskripsi",
            ]
        ]
    )
    text = f"""# Catatan Cleaning, Integrasi, dan Transformasi — Tugas 2

## 1. Prinsip

- Data mentah **tidak diedit manual**; seluruh perubahan dilakukan oleh
  `src/clean_transform.py`.
- Nilai yang mencurigakan **ditandai**, bukan langsung dihapus.
- Missing pada level panel **dipertahankan** sebagai baris kosong dengan
  penanda `is_observed = False`.
- Agregasi utama memakai **mean** per negara-tahun; **median** disimpan untuk
  analisis sensitivitas.

## 2. Ringkasan Langkah

{md_table(steps_df)}

## 3. Keputusan Cleaning

### 3.1 Duplikasi

Tidak ada duplikat baris persis. Namun, kunci `(country, year)` tidak unik:
terdapat **{len(records):,} baris** untuk **{len(agg):,} kombinasi
negara-tahun**. Sebanyak **{int(records['is_duplicate_key'].sum()):,} baris**
berada pada kunci ganda. Baris-baris ini **tidak dihapus** karena bukan
duplikat persis; nilainya berbeda dan tidak ada dasar untuk memilih salah satu.
Mereka diagregasi ke level negara-tahun.

### 3.2 Missing value

- Missing sel pada data mentah: **0**.
- Missing pada level panel: **{int((~panel['is_observed']).sum())} negara-tahun**
  (5,56%), termasuk Indonesia 2013 dan 2017.
- Penanganan: tetap kosong, diberi `is_observed = False` dan `missing_reason`.
- **Tidak ada imputasi** pada data analitis. Imputasi/interpolasi hanya boleh
  dipakai untuk visualisasi dan harus diberi catatan.

### 3.3 Outlier

- Outlier IQR: **0**.
- Outlier z-score (|z| > 3): **0**.
- Nilai di luar rentang validasi: **0**.
- Keputusan: **tidak ada penghapusan outlier**. Alasannya, tidak ada dasar
  domain yang kuat dan data diduga sintetis; menghapus nilai hanya akan
  menyembunyikan masalah.

### 3.4 Inkonsistensi yang dipertahankan

- Populasi berfluktuasi tidak wajar secara demografis.
- Suhu Indonesia dapat turun sampai belasan derajat Celsius.
- Baris dalam satu negara-tahun bervariasi hampir sebesar seluruh dataset.
- Label `UK` dan `USA` memakai singkatan.

Semua ini dicatat sebagai keterbatasan, bukan diperbaiki dengan asumsi yang
tidak dapat dipertanggungjawabkan.

## 4. Integrasi

Tabel referensi negara (`data/processed/country_reference.csv`) menambahkan:

| Atribut | Kegunaan |
|---|---|
| `country_full` | Menyamakan label singkatan (UK/USA) dengan nama panjang |
| `region` | Analisis deskriptif antarregion |
| `income_group` | Konteks pembanding, bukan variabel iklim |
| `is_asean` | Penanda Indonesia sebagai fokus |
| `is_comparator` | Penanda Indonesia, India, China, USA |

Integrasi dilakukan dengan **left join** pada `country`, sehingga tidak ada
baris panel yang hilang atau bertambah.

## 5. Transformasi

| Variabel turunan | Rumus | Tujuan |
|---|---|---|
| `decade` | `(year // 10) * 10` | Agregasi deskriptif per dekade |
| `temp_baseline_2000_2004` | Rata-rata suhu 2000-2004 per negara | Baseline anomali |
| `temp_anomaly_c` | `avg_temperature_c - temp_baseline_2000_2004` | Perubahan relatif |
| `co2_change_from_2000` | `co2 - co2_2000` | Perubahan absolut |
| `temp_change_from_2000` | `temp - temp_2000` | Perubahan absolut |
| `co2_index_2000` | `co2 / co2_2000 * 100` | Indeks 2000=100 |
| `n_records` | Jumlah baris mentah per negara-tahun | Transparansi agregasi |
| `is_observed` | `n_records > 0` | Penanda missing panel |

## 6. Sensitivitas Agregasi

{md_table(sensitivity)}

Korelasi Indonesia berubah dari **{r_raw:.3f}** (baris mentah) menjadi
**{r_mean:.3f}** (mean) dan **{r_median:.3f}** (median). Perbedaan ini
menunjukkan bahwa hasil korelasi **tidak stabil terhadap pilihan grain dan
agregasi**. Karena itu, laporan tidak boleh menyimpulkan hubungan yang kuat
hanya dari salah satu angka.

## 7. Output Data

| Berkas | Grain | Baris | Keterangan |
|---|---|---|---|
| `data/raw/climate_change_dataset.csv` | rekaman mentah | 1.000 | Tidak diubah |
| `data/processed/climate_change_records_clean.csv` | rekaman baris-level | {len(records):,} | Nama kolom dan tipe sudah distandarkan |
| `data/processed/climate_change_country_year.csv` | negara-tahun | {len(panel):,} | Panel lengkap, siap EDA |
| `data/processed/indonesia_yearly.csv` | negara-tahun | {len(indonesia):,} | Subset Indonesia |
| `data/processed/country_reference.csv` | negara | {len(reference):,} | Tabel referensi integrasi |

## 8. Kamus Data

Kamus data lengkap tersedia di `docs/data_dictionary.md` dan
`tables/data_dictionary.csv`. Ringkasannya:

{dictionary_md}
"""
    path = config.DOCS_DIR / "cleaning_notes.md"
    path.write_text(text, encoding="utf-8")

    # Kamus data markdown
    dict_text = f"""# Kamus Data — Tugas 2

**Dataset:** {config.DATASET_TITLE}
**Grain data mentah:** satu baris = satu rekaman; kunci `(country, year)` tidak unik.
**Grain data olahan:** satu baris = satu kombinasi `(country, year)` pada panel 15 negara x 24 tahun.
**Kunci:** `country` + `year`.
**Target eksploratif:** `avg_temperature_c`.
**Missing:** data mentah 0 sel kosong; panel memiliki 20 negara-tahun tidak teramati (5,56%).

{md_table(dictionary)}

## Catatan Satuan dan Kategori

- `country`: 15 kategori: {', '.join(sorted(panel['country'].unique()))}.
- `region`: {', '.join(sorted(panel['region'].dropna().unique()))}.
- `income_group`: {', '.join(sorted(panel['income_group'].dropna().unique()))}.
- `avg_temperature_c` dalam derajat Celsius; `co2_emissions_tons_per_capita`
  dalam ton CO2 per kapita per tahun; `sea_level_rise_mm` dalam milimeter;
  `rainfall_mm` dalam milimeter per tahun; `population` dalam jiwa;
  `renewable_energy_pct` dan `forest_area_pct` dalam persen;
  `extreme_weather_events` dalam jumlah kejadian per tahun.
"""
    (config.DOCS_DIR / "data_dictionary.md").write_text(dict_text, encoding="utf-8")

    summary = {
        "raw_rows": int(len(raw)),
        "clean_records": int(len(records)),
        "aggregated_rows": int(len(agg)),
        "panel_rows": int(len(panel)),
        "panel_observed": int(panel["is_observed"].sum()),
        "panel_missing": int((~panel["is_observed"]).sum()),
        "indonesia_rows": int(len(indonesia)),
        "indonesia_observed": int(indonesia["is_observed"].sum()),
        "indonesia_missing_years": [
            int(y) for y in indonesia.loc[~indonesia["is_observed"], "year"]
        ],
        "r_raw_indonesia": round(float(r_raw), 4),
        "p_raw_indonesia": round(float(p_raw), 4),
        "r_mean_indonesia": round(float(r_mean), 4),
        "p_mean_indonesia": round(float(p_mean), 4),
        "r_median_indonesia": round(float(r_median), 4),
        "p_median_indonesia": round(float(p_median), 4),
    }
    save_json(summary, config.TABLE_DIR / "cleaning_summary.json")

    print(
        f"[clean] records={len(records):,}, agregat={len(agg):,}, "
        f"panel={len(panel):,}, missing={summary['panel_missing']}"
    )
    print(
        f"[clean] korelasi Indonesia: raw={r_raw:.3f}, "
        f"mean={r_mean:.3f}, median={r_median:.3f}"
    )
    print(f"[clean] catatan: {(config.DOCS_DIR / 'cleaning_notes.md').relative_to(config.ROOT)}")
    return summary


if __name__ == "__main__":
    main()
