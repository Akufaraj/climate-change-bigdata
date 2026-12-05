# -*- coding: utf-8 -*-
"""Konfigurasi terpusat untuk pipeline Tugas 2.

Semua path, nama kolom, metadata akuisisi, dan pemetaan referensi negara
didefinisikan di sini agar skrip lain konsisten dan mudah dijalankan ulang.
"""
from __future__ import annotations

from pathlib import Path

# ---------------------------------------------------------------------------
# Path proyek
# ---------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
DOCS_DIR = ROOT / "docs"
TUGAS2_DIR = DOCS_DIR / "milestones" / "tugas-2"
FIG_DIR = ROOT / "figures"
TABLE_DIR = ROOT / "tables"

RAW_FILE = RAW_DIR / "climate_change_dataset.csv"
ACQUISITION_JSON = RAW_DIR / "acquisition_metadata.json"

RECORDS_CLEAN_FILE = PROCESSED_DIR / "climate_change_records_clean.csv"
PANEL_FILE = PROCESSED_DIR / "climate_change_country_year.csv"
INDONESIA_FILE = PROCESSED_DIR / "indonesia_yearly.csv"
COUNTRY_REF_FILE = PROCESSED_DIR / "country_reference.csv"

# ---------------------------------------------------------------------------
# Metadata akuisisi
# ---------------------------------------------------------------------------
DATASET_TITLE = (
    "Climate Change Dataset - Dataset of Temperature, Emissions, and "
    "Environmental Trends (2000-2024)"
)
DATASET_PUBLISHER = "Bhadra Mohit (Kaggle)"
DATASET_URL = "https://www.kaggle.com/datasets/bhadramohit/climatechange-dataset"
DATASET_LICENSE = "Community Data License Agreement"
DATASET_VERSION = "1.0"
ACCESS_DATE = "2026-12-04"
# Kaggle memerlukan autentikasi untuk unduhan API. Mirror publik berikut
# memuat berkas dengan karakteristik identik (1.000 baris, 15 negara,
# 2000-2023) dan digunakan agar pipeline dapat dijalankan ulang tanpa kredensial.
MIRROR_URL = (
    "https://raw.githubusercontent.com/rp-nyu/climatechange-final-ds4a/"
    "main/climate_change_dataset.csv"
)
RAW_FILENAME = "climate_change_dataset.csv"

# ---------------------------------------------------------------------------
# Skema dan pemetaan kolom
# ---------------------------------------------------------------------------
COLUMN_MAP = {
    "Year": "year",
    "Country": "country",
    "Avg Temperature (°C)": "avg_temperature_c",
    "CO2 Emissions (Tons/Capita)": "co2_emissions_tons_per_capita",
    "Sea Level Rise (mm)": "sea_level_rise_mm",
    "Rainfall (mm)": "rainfall_mm",
    "Population": "population",
    "Renewable Energy (%)": "renewable_energy_pct",
    "Extreme Weather Events": "extreme_weather_events",
    "Forest Area (%)": "forest_area_pct",
}

NUMERIC_COLS = [
    "avg_temperature_c",
    "co2_emissions_tons_per_capita",
    "sea_level_rise_mm",
    "rainfall_mm",
    "population",
    "renewable_energy_pct",
    "extreme_weather_events",
    "forest_area_pct",
]

# Rentang validasi yang wajar untuk data iklim agregat negara-tahun.
# Nilai di luar rentang ditandai, bukan otomatis dihapus.
VALID_RANGES = {
    "avg_temperature_c": (-50.0, 60.0),
    "co2_emissions_tons_per_capita": (0.0, 100.0),
    "sea_level_rise_mm": (-500.0, 500.0),
    "rainfall_mm": (0.0, 20000.0),
    "population": (1.0, 2_000_000_000.0),
    "renewable_energy_pct": (0.0, 100.0),
    "extreme_weather_events": (0.0, 1000.0),
    "forest_area_pct": (0.0, 100.0),
}

# ---------------------------------------------------------------------------
# Integrasi referensi negara (atribut konteks, bukan data pengukuran)
# ---------------------------------------------------------------------------
COUNTRY_META = {
    "Argentina": {"region": "Amerika Selatan", "income_group": "Upper-middle"},
    "Australia": {"region": "Oseania", "income_group": "High"},
    "Brazil": {"region": "Amerika Selatan", "income_group": "Upper-middle"},
    "Canada": {"region": "Amerika Utara", "income_group": "High"},
    "China": {"region": "Asia", "income_group": "Upper-middle"},
    "France": {"region": "Eropa", "income_group": "High"},
    "Germany": {"region": "Eropa", "income_group": "High"},
    "India": {"region": "Asia", "income_group": "Lower-middle"},
    "Indonesia": {"region": "Asia", "income_group": "Lower-middle"},
    "Japan": {"region": "Asia", "income_group": "High"},
    "Mexico": {"region": "Amerika Utara", "income_group": "Upper-middle"},
    "Russia": {"region": "Eurasia", "income_group": "Upper-middle"},
    "South Africa": {"region": "Afrika", "income_group": "Upper-middle"},
    "UK": {"region": "Eropa", "income_group": "High"},
    "USA": {"region": "Amerika Utara", "income_group": "High"},
}

# Negara pembanding yang dirujuk pada pertanyaan analitik Tugas 1.
COMPARATOR_COUNTRIES = ["Indonesia", "India", "China", "USA"]

# ---------------------------------------------------------------------------
# Identitas laporan
# ---------------------------------------------------------------------------
STUDENT_NAME = "Faraj Mu'afa Dhamir"
STUDENT_NIM = "2410631250011"
GROUP_NAME = "Kelompok 8"
GROUP_MEMBERS = [
    ("Apriansyah Maulana", "2410631250042"),
    ("Faraj Mu'afa Dhamir", "2410631250011"),
]
COURSE = "Pengantar Big Data"
LECTURER = "Nono Heryana, S.Kom., M.Kom."
PROGRAM = "Program Studi Sistem Informasi"
FACULTY = "Fakultas Ilmu Komputer"
UNIVERSITY = "Universitas Singaperbangsa Karawang"
YEAR = "2026"

REPORT_PDF = TUGAS2_DIR / (
    f"Tugas2_{STUDENT_NIM}_{STUDENT_NAME}_{GROUP_NAME.replace(' ', '')}.pdf"
)

# ---------------------------------------------------------------------------
# Util
# ---------------------------------------------------------------------------
def ensure_dirs() -> None:
    """Buat seluruh direktori keluaran bila belum ada."""
    for path in (
        RAW_DIR,
        PROCESSED_DIR,
        DOCS_DIR,
        TUGAS2_DIR,
        FIG_DIR,
        TABLE_DIR,
    ):
        path.mkdir(parents=True, exist_ok=True)


def save_csv(df, path: Path, **kwargs) -> None:
    """Simpan CSV dengan encoding yang ramah Excel, LF konsisten, dan tanpa indeks."""
    path.parent.mkdir(parents=True, exist_ok=True)
    kwargs.setdefault("lineterminator", "\n")
    df.to_csv(path, index=False, encoding="utf-8-sig", **kwargs)
