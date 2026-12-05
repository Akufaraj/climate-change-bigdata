# -*- coding: utf-8 -*-
"""Konfigurasi eksperimen Tugas 3.

Seluruh parameter yang memengaruhi hasil eksperimen dikumpulkan di sini agar
eksperimen dapat dijalankan ulang secara konsisten. Nilai seed, batas split,
fitur, dan grid alpha tidak boleh diubah tanpa memperbarui dokumentasi
``docs/milestones/tugas-3/experiment_log.md``.
"""
from __future__ import annotations

from pathlib import Path

from src import config

# ---------------------------------------------------------------------------
# Path keluaran Tugas 3
# ---------------------------------------------------------------------------
TUGAS3_DIR = config.DOCS_DIR / "milestones" / "tugas-3"
MODELING_FILE = config.PROCESSED_DIR / "task3_modeling_dataset.csv"
SUMMARY_JSON = config.TABLE_DIR / "t3_summary.json"
DATA_VERSION_JSON = config.TABLE_DIR / "t3_data_version.json"

# ---------------------------------------------------------------------------
# Versi eksperimen
# ---------------------------------------------------------------------------
EXPERIMENT_VERSION = "t3-1.0"
RANDOM_SEED = 42
DATA_VERSION = "panel-tugas2-1.0"

# ---------------------------------------------------------------------------
# Definisi target dan fitur
# ---------------------------------------------------------------------------
# Target: anomali suhu negara pada tahun t+1. Anomali dihitung terhadap
# rata-rata negara 2000-2004 (variabel ``temp_anomaly_c`` dari Tugas 2).
TARGET_COLUMN = "target_temp_anomaly_next"

FEATURES = [
    "temp_anomaly_c",
    "co2_emissions_tons_per_capita",
    "renewable_energy_pct",
    "forest_area_pct",
    "rainfall_mm",
    "sea_level_rise_mm",
    "extreme_weather_events",
    "log_population",
]

FEATURE_LABELS = {
    "temp_anomaly_c": "Anomali suhu tahun berjalan",
    "co2_emissions_tons_per_capita": "Emisi CO2 per kapita",
    "renewable_energy_pct": "Pangsa energi terbarukan",
    "forest_area_pct": "Luas hutan",
    "rainfall_mm": "Curah hujan",
    "sea_level_rise_mm": "Kenaikan muka laut",
    "extreme_weather_events": "Kejadian cuaca ekstrem",
    "log_population": "Log populasi",
}

FEATURE_UNITS = {
    "temp_anomaly_c": "°C",
    "co2_emissions_tons_per_capita": "ton CO2/kapita",
    "renewable_energy_pct": "%",
    "forest_area_pct": "%",
    "rainfall_mm": "mm/tahun",
    "sea_level_rise_mm": "mm",
    "extreme_weather_events": "kejadian/tahun",
    "log_population": "log(jiwa)",
}

# ---------------------------------------------------------------------------
# Split berbasis waktu (tahun target, bukan tahun fitur)
# ---------------------------------------------------------------------------
TRAIN_START = 2001
TRAIN_END = 2017
VALIDATION_START = 2018
VALIDATION_END = 2020
TEST_START = 2021
TEST_END = 2023

# ---------------------------------------------------------------------------
# Model dan evaluasi
# ---------------------------------------------------------------------------
ALPHA_GRID = [0.01, 0.1, 1.0, 10.0, 100.0, 1000.0]
DEFAULT_ALPHA = 10.0  # dipakai untuk rolling-origin CV; lihat catatan metodologi
N_BOOTSTRAP = 1000
BOOTSTRAP_ALPHA = 0.05

# Fold rolling-origin: (akhir train, awal test, akhir test)
# Train bersifat expanding; test selalu 3 tahun setelah train.
ROLLING_FOLDS = [
    (2011, 2012, 2014),
    (2014, 2015, 2017),
    (2017, 2018, 2020),
    (2020, 2021, 2023),
]

# ---------------------------------------------------------------------------
# Identitas
# ---------------------------------------------------------------------------
PRIMARY_NAME = config.STUDENT_NAME
PRIMARY_NIM = config.STUDENT_NIM
GROUP = config.GROUP_NAME
MEMBERS = config.GROUP_MEMBERS

# ---------------------------------------------------------------------------
# Util
# ---------------------------------------------------------------------------
def ensure_dirs() -> None:
    """Buat direktori keluaran Tugas 3."""
    for path in (config.FIG_DIR, config.TABLE_DIR, TUGAS3_DIR, config.PROCESSED_DIR):
        Path(path).mkdir(parents=True, exist_ok=True)
