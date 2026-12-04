# Tugas 2 — Akuisisi, Kualitas Data, dan EDA

**Analisis Korelasi Emisi CO2 dengan Perubahan Suhu Rata-rata di Indonesia (2000–2023)**

| | |
|---|---|
| **Nama** | Faraj Mu'afa Dhamir |
| **NIM** | 2410631250011 |
| **Kelompok** | Kelompok 8 |
| **Anggota** | Apriansyah Maulana (2410631250042) |
| **Mata kuliah** | Pengantar Big Data |
| **Program studi** | Sistem Informasi — Fakultas Ilmu Komputer, Universitas Singaperbangsa Karawang |

Repositori ini berisi pipeline akuisisi data, profiling kualitas data, cleaning,
integrasi, transformasi, exploratory data analysis (EDA), dan pembangunan laporan
PDF untuk Tugas Kelompok 2. Seluruh angka dan gambar dihasilkan ulang oleh kode;
berkas mentah tidak pernah diedit manual.

## Ringkasan hasil

- Dataset mentah: **1.000 baris × 10 kolom**, **15 negara**, tahun **2000–2023**.
- Kunci `(country, year)` **tidak unik**: hanya **340 dari 360** kombinasi negara-tahun
  yang tersedia, dengan **660 baris** berbagi kunci (1–8 rekaman per kunci).
- **20 negara-tahun hilang** (5,56%); Indonesia kehilangan **2013** dan **2017**.
- Tidak ada sel kosong, duplikat baris persis, atau outlier statistik (IQR dan |z| > 3).
- Terdapat inkonsistensi domain yang kuat (fluktuasi populasi ekstrem, suhu tropis
  tidak wajar, variabilitas dalam kunci hampir sebesar seluruh data), sehingga
  dataset **kemungkinan besar bersintetis**.
- Indonesia: rata-rata CO2 **10,97 ton/kapita**, rata-rata suhu **18,84 °C**.
- Tren CO2 Indonesia: slope **+0,030/tahun**, p = **0,753** (tidak signifikan).
- Tren suhu Indonesia: slope **+0,203 °C/tahun**, p = **0,170** (tidak signifikan).
- Korelasi CO2–suhu Indonesia: **r = 0,176**, p = **0,434**, R² = **0,031**
  (lemah dan tidak signifikan; sensitif terhadap grain agregasi).

Karena itu, seluruh temuan EDA dibaca sebagai **latihan metodologis**, bukan
sebagai bukti empiris tentang iklim Indonesia.

## Dataset

- **Judul**: *Climate Change Dataset — Dataset of Temperature, Emissions, and
  Environmental Trends (2000–2024)*
- **Penerbit**: Bhadra Mohit (Kaggle)
- **Sumber**: <https://www.kaggle.com/datasets/bhadramohit/climatechange-dataset>
- **Lisensi**: Community Data License Agreement
- **Tanggal akses**: 4 Desember 2026
- **Berkas mentah**: `data/raw/climate_change_dataset.csv`
- **SHA-256**: `32e1c4fb71964d68add91c1c5cfe855f0c6b275f8573c87c9e124d0d00a10cf2`

Kaggle API mengembalikan HTTP 403 tanpa kredensial. Berkas diperoleh dari
mirror publik dengan karakteristik identik (1.000 baris, 15 negara, 2000–2023).
Metadata lengkap tersimpan di `data/raw/acquisition_metadata.json` dan
`docs/acquisition_log.md`. Pipeline mendukung penggantian dengan berkas Kaggle
asli tanpa mengubah kode analisis.

## Struktur repositori

```text
.
├── data/
│   ├── raw/                         # data mentah (tidak diubah)
│   └── processed/                   # data bersih, panel, subset Indonesia
├── src/
│   ├── config.py                    # path, metadata, pemetaan kolom
│   ├── utils.py                     # util format Markdown/angka
│   ├── acquire_data.py              # unduh + checksum + metadata
│   ├── profile_data.py              # profiling kualitas data
│   ├── clean_transform.py           # cleaning, integrasi, transformasi
│   ├── eda.py                       # statistik + 10 visualisasi
│   ├── build_report.py              # laporan PDF (ReportLab)
│   └── run_pipeline.py              # orkestrator seluruh tahap
├── figures/                         # 10 gambar EDA
├── tables/                          # tabel profiling, EDA, kamus data
├── docs/
│   ├── data_quality_report.md
│   ├── cleaning_notes.md
│   ├── data_dictionary.md
│   ├── eda_report.md
│   ├── draft_artikel_data.md
│   └── milestones/tugas-2/          # laporan PDF
├── requirements.txt
└── README.md
```

## Cara menjalankan

Prasyarat: Python 3.10+.

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
python -m src.run_pipeline
```

Pipeline menjalankan lima tahap secara berurutan:

1. `acquire_data` — mengunduh data bila belum ada, menghitung SHA-256, menulis metadata.
2. `profile_data` — memeriksa null, duplikasi, outlier, distribusi, inkonsistensi, label, skema.
3. `clean_transform` — normalisasi, agregasi negara-tahun, panel lengkap, integrasi referensi.
4. `eda` — statistik deskriptif, tren, korelasi, perbandingan, 10 gambar.
5. `build_report` — menyusun laporan PDF.

Untuk mengunduh ulang berkas mentah:

```bash
python -m src.run_pipeline --force-download
```

Setiap tahap juga dapat dijalankan terpisah, misalnya `python -m src.eda`.

## Keluaran utama

| Keluaran | Lokasi |
|---|---|
| Laporan PDF | `docs/milestones/tugas-2/Tugas2_2410631250011_Faraj Mu'afa Dhamir_Kelompok8.pdf` |
| Data mentah | `data/raw/climate_change_dataset.csv` |
| Metadata akuisisi | `data/raw/acquisition_metadata.json` |
| Rekaman bersih | `data/processed/climate_change_records_clean.csv` |
| Panel negara-tahun | `data/processed/climate_change_country_year.csv` |
| Subset Indonesia | `data/processed/indonesia_yearly.csv` |
| Referensi negara | `data/processed/country_reference.csv` |
| Kamus data | `docs/data_dictionary.md`, `tables/data_dictionary.csv` |
| Laporan kualitas | `docs/data_quality_report.md` |
| Catatan cleaning | `docs/cleaning_notes.md` |
| Laporan EDA | `docs/eda_report.md` |
| Draf artikel | `docs/draft_artikel_data.md` |
| Gambar EDA | `figures/fig_01` … `fig_10` |
| Tabel EDA | `tables/tb_*.csv` |

## Keputusan metodologis

- **Grain analisis**: negara-tahun. Data mentah memiliki beberapa baris per
  negara-tahun sehingga tidak dapat dianalisis langsung sebagai panel.
- **Agregasi**: mean untuk analisis utama; median disimpan sebagai pembanding
  sensitivitas. Tidak ada bobot atau urutan pengukuran yang tersedia.
- **Missing**: dipertahankan sebagai baris dengan `is_observed = False`; tidak
  diimputasi pada data analitis.
- **Outlier**: ditandai dan dilaporkan, tidak dihapus, karena tidak ada dasar
  domain yang kuat untuk menghapus.
- **Korelasi**: dilaporkan apa adanya, termasuk sensitivitas terhadap grain
  (raw r = −0,091; mean r = 0,176; median r = 0,064).

## Keterbatasan

1. Dataset kemungkinan sintetis dan tidak merepresentasikan iklim Indonesia sebenarnya.
2. Cakupan hanya 15 negara sehingga tidak representatif secara global.
3. Grain mentah tidak unik; agregasi mean berpotensi menghilangkan informasi.
4. Terdapat 20 negara-tahun hilang, termasuk Indonesia 2013 dan 2017.
5. Analisis bersifat asosiatif, bukan kausal.
6. Label negara tidak sepenuhnya baku (UK dan USA memakai singkatan).

## Release dan tag

Tag rilis tugas: **`tugas-2`**

- Repositori: <https://github.com/Akufaraj/climate-change-bigdata>
- Release: <https://github.com/Akufaraj/climate-change-bigdata/releases/tag/tugas-2>
- Tag: <https://github.com/Akufaraj/climate-change-bigdata/tree/tugas-2>

Seluruh anggota kelompok menggunakan URL release yang sama:
<https://github.com/Akufaraj/climate-change-bigdata/releases/tag/tugas-2>

## Kontribusi

| Nama | NIM | Kontribusi |
|---|---|---|
| Apriansyah Maulana | 2410631250042 | Konsep penelitian, perumusan pertanyaan analitik, reviu laporan |
| Faraj Mu'afa Dhamir | 2410631250011 | Akuisisi data, profiling kualitas, cleaning/transformasi, EDA, visualisasi, laporan, dan artefak |
