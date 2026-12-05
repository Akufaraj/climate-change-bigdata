# -*- coding: utf-8 -*-
"""Feature engineering untuk eksperimen prediksi suhu Tugas 3.

Prinsip utama:
- Unit analisis adalah negara-tahun.
- Target adalah anomali suhu pada tahun berikutnya (horizon satu tahun).
- Fitur hanya memakai informasi yang tersedia pada tahun berjalan (t).
- Pasangan tahun yang tidak berurutan dibuang agar horizon tetap konsisten.
- Tidak ada imputasi; baris yang tidak memenuhi syarat tidak dipakai.

Jalankan dari root repositori:
    python -m src.task3_features
"""
from __future__ import annotations

import hashlib
import json

import numpy as np
import pandas as pd

from src import config, task3_config as t3
from src.utils import save_json


def sha256(path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def assign_split(target_year: int) -> str:
    if t3.TRAIN_START <= target_year <= t3.TRAIN_END:
        return "train"
    if t3.VALIDATION_START <= target_year <= t3.VALIDATION_END:
        return "validation"
    if t3.TEST_START <= target_year <= t3.TEST_END:
        return "test"
    return "unused"


def build_modeling_dataset(panel: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    required = {
        "country",
        "country_full",
        "year",
        "region",
        "income_group",
        "is_observed",
        "temp_anomaly_c",
        "avg_temperature_c",
        *[name for name in t3.FEATURES if name != "log_population"],
    }
    missing = required.difference(panel.columns)
    if missing:
        raise ValueError(f"Kolom wajib tidak ditemukan: {sorted(missing)}")

    observed = panel[panel["is_observed"]].copy()
    observed = observed.sort_values(["country", "year"]).reset_index(drop=True)

    # Target satu tahun ke depan. Shift(-1) dilakukan per negara agar tidak
    # menyeberang batas negara.
    observed["next_year"] = observed.groupby("country")["year"].shift(-1)
    observed["target_temp_anomaly_next"] = observed.groupby("country")[
        "temp_anomaly_c"
    ].shift(-1)

    has_next = observed["target_temp_anomaly_next"].notna()
    consecutive = (observed["next_year"] - observed["year"]) == 1
    eligible = has_next & consecutive

    excluded_last = int((~has_next).sum())
    excluded_gap = int((has_next & ~consecutive).sum())

    data = observed[eligible].copy()
    data["target_year"] = data["next_year"].astype(int)
    data["horizon_years"] = (data["target_year"] - data["year"]).astype(int)
    data["log_population"] = np.log(data["population"].clip(lower=1.0))
    data["split"] = data["target_year"].map(assign_split)

    # Kolom yang disimpan: kunci, konteks, fitur, target, dan penanda kualitas.
    keep = [
        "country",
        "country_full",
        "region",
        "income_group",
        "year",
        "target_year",
        "horizon_years",
        "split",
        "n_records",
        *t3.FEATURES,
        "avg_temperature_c",
        "population",
        t3.TARGET_COLUMN,
    ]
    data = data[keep].reset_index(drop=True)

    if data.isna().any().any():
        raise ValueError("Dataset modeling masih memuat nilai kosong.")
    if (data["horizon_years"] != 1).any():
        raise ValueError("Horizon harus tepat satu tahun.")
    if data.duplicated(["country", "year"]).any():
        raise ValueError("Kunci negara-tahun tidak unik pada dataset modeling.")

    diagnostics = {
        "panel_rows": int(len(panel)),
        "panel_observed": int(panel["is_observed"].sum()),
        "panel_missing": int((~panel["is_observed"]).sum()),
        "observed_before_pairing": int(len(observed)),
        "excluded_no_next_year": excluded_last,
        "excluded_nonconsecutive_gap": excluded_gap,
        "modeling_rows": int(len(data)),
        "countries": int(data["country"].nunique()),
        "target_year_min": int(data["target_year"].min()),
        "target_year_max": int(data["target_year"].max()),
    }
    return data, diagnostics


def split_summary(data: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for split in ["train", "validation", "test"]:
        subset = data[data["split"] == split]
        rows.append(
            {
                "split": split,
                "n": int(len(subset)),
                "negara": int(subset["country"].nunique()),
                "tahun_target_awal": int(subset["target_year"].min()),
                "tahun_target_akhir": int(subset["target_year"].max()),
                "share_pct": round(100 * len(subset) / len(data), 2),
                "mean_target": round(float(subset[t3.TARGET_COLUMN].mean()), 4),
                "std_target": round(float(subset[t3.TARGET_COLUMN].std()), 4),
            }
        )
    return pd.DataFrame(rows)


def feature_dictionary() -> pd.DataFrame:
    rows = []
    for name in t3.FEATURES:
        if name == "log_population":
            source = "population"
            transform = "log natural dari population"
            role = "fitur"
        elif name == "temp_anomaly_c":
            source = "avg_temperature_c"
            transform = "suhu - rata-rata negara 2000-2004"
            role = "fitur (lag 0)"
        else:
            source = name
            transform = "nilai panel Tugas 2 (agregasi mean)"
            role = "fitur"
        rows.append(
            {
                "nama_kolom": name,
                "label": t3.FEATURE_LABELS[name],
                "satuan": t3.FEATURE_UNITS[name],
                "peran": role,
                "sumber": source,
                "transformasi": transform,
                "missing": "tidak ada pada dataset modeling",
            }
        )
    rows.append(
        {
            "nama_kolom": t3.TARGET_COLUMN,
            "label": "Anomali suhu tahun berikutnya",
            "satuan": "°C",
            "peran": "target",
            "sumber": "temp_anomaly_c",
            "transformasi": "nilai t+1, hanya pasangan tahun berurutan",
            "missing": "baris tanpa t+1 berurutan tidak dipakai",
        }
    )
    return pd.DataFrame(rows)


def main() -> Path:
    t3.ensure_dirs()
    panel = pd.read_csv(config.PANEL_FILE, encoding="utf-8-sig")
    data, diagnostics = build_modeling_dataset(panel)

    data.to_csv(t3.MODELING_FILE, index=False, encoding="utf-8-sig")
    summary = split_summary(data)
    summary.to_csv(
        config.TABLE_DIR / "t3_split_summary.csv",
        index=False,
        encoding="utf-8-sig",
    )
    dictionary = feature_dictionary()
    dictionary.to_csv(
        config.TABLE_DIR / "t3_feature_dictionary.csv",
        index=False,
        encoding="utf-8-sig",
    )

    version = {
        "experiment_version": t3.EXPERIMENT_VERSION,
        "data_version": t3.DATA_VERSION,
        "random_seed": t3.RANDOM_SEED,
        "target": t3.TARGET_COLUMN,
        "target_definition": (
            "Anomali suhu negara pada tahun t+1 terhadap rata-rata negara "
            "2000-2004; hanya pasangan tahun berurutan."
        ),
        "features": t3.FEATURES,
        "split_rule": {
            "train_target_years": [t3.TRAIN_START, t3.TRAIN_END],
            "validation_target_years": [
                t3.VALIDATION_START,
                t3.VALIDATION_END,
            ],
            "test_target_years": [t3.TEST_START, t3.TEST_END],
            "unit": "negara-tahun",
        },
        "source_files": {
            "raw": {
                "path": str(config.RAW_FILE.relative_to(config.ROOT)),
                "sha256": sha256(config.RAW_FILE),
            },
            "panel": {
                "path": str(config.PANEL_FILE.relative_to(config.ROOT)),
                "sha256": sha256(config.PANEL_FILE),
            },
            "records_clean": {
                "path": str(config.RECORDS_CLEAN_FILE.relative_to(config.ROOT)),
                "sha256": sha256(config.RECORDS_CLEAN_FILE),
            },
        },
        "diagnostics": diagnostics,
    }
    save_json(version, t3.DATA_VERSION_JSON)

    print("Dataset modeling:", t3.MODELING_FILE)
    print(json.dumps(diagnostics, indent=2, ensure_ascii=False))
    print("\nRingkasan split:")
    print(summary.to_string(index=False))
    return t3.MODELING_FILE


if __name__ == "__main__":
    main()
