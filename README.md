# Tugas 2–3 — Analisis Data Perubahan Iklim

**Regresi Terregularisasi untuk Prediksi Anomali Suhu Tahun Berikutnya pada Panel
Iklim 15 Negara (2000–2023)**

| | |
|---|---|
| **Nama** | Faraj Mu'afa Dhamir |
| **NIM** | 2410631250011 |
| **Kelompok** | Kelompok 8 |
| **Anggota** | Apriansyah Maulana (2410631250042) |
| **Mata kuliah** | Pengantar Big Data |
| **Program studi** | Sistem Informasi — Fakultas Ilmu Komputer, Universitas Singaperbangsa Karawang |
| **Versi eksperimen Tugas 3** | `t3-1.0` |

Repositori ini berisi dua milestone yang saling berkesinambungan:

1. **Tugas 2** — akuisisi data, profiling kualitas, cleaning, integrasi,
   transformasi, EDA, dan laporan PDF.
2. **Tugas 3** — feature engineering, baseline, regresi ridge, evaluasi berbasis
   waktu, error analysis, uji stabilitas, penilaian risiko, dan laporan PDF.

Seluruh angka dan gambar dihasilkan ulang oleh kode. Data mentah dan hasil
preprocessing Tugas 2 tidak diubah; Tugas 3 hanya menambahkan dataset modeling
turunan serta artefak baru.

> **Peringatan interpretasi.** Dataset diindikasikan kuat sebagai data sintetis.
> Semua temuan adalah **latihan metodologis**, bukan bukti empiris iklim, dan
> tidak boleh dibaca sebagai hubungan sebab-akibat.

---

## Tugas 3 — Analisis Lanjutan, Evaluasi, dan Penilaian Risiko

### Ringkasan hasil Tugas 3

- **Metode:** regresi ridge dengan `StandardScaler` di dalam pipeline.
- **Target:** `target_temp_anomaly_next`, yaitu anomali suhu negara pada tahun
  *t*+1.
- **Fitur:** hanya indikator tahun *t* — anomali suhu, CO2 per kapita, energi
  terbarukan, luas hutan, curah hujan, kenaikan muka laut, cuaca ekstrem, dan
  log populasi.
- **Dataset modeling:** **306 observasi** negara-tahun dari **15 negara**.
- **Split berbasis waktu:** train 2001–2017 (**221**), validation 2018–2020
  (**41**), test 2021–2023 (**44**).
- **Alpha terpilih:** **100**, dipilih hanya dari validation.
- **Hasil test Ridge:** MAE **4,386 °C**, RMSE **5,891 °C**, R² **−0,052**,
  skill terhadap baseline rata-rata **−0,008**.
- **Baseline rata-rata:** MAE **4,420 °C**, R² **−0,044**.
- **Persistence:** MAE **6,121 °C**, R² **−0,668**.
- **Country mean:** MAE **4,112 °C**, R² **0,095** (tidak stabil antar-split).
- **Simpangan baku prediksi / target:** **0,106** — model hampir konstan.
- **Autokorelasi lag-1 pooled:** r = **0,079**, p = **0,166**; tidak ada negara
  dengan p < 0,05.

**Kesimpulan utama:** tidak ada bukti keterampilan prediktif out-of-sample.
Ridge tidak mengungguli baseline rata-rata dan R² test negatif. Ini adalah hasil
yang dilaporkan apa adanya, bukan kegagalan yang disembunyikan.

### Cara menjalankan Tugas 3

Prasyarat: Python 3.10+ dan dependensi di `requirements.txt`.

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
python -m src.run_task3
```

Pipeline Tugas 3 menjalankan empat tahap berurutan:

1. `task3_features` — membuat target *t*+1, dataset modeling, split, kamus fitur,
   dan versi data.
2. `task3_models` — menjalankan baseline, Ridge, tuning alpha, evaluasi test,
   cluster bootstrap, Wilcoxon, rolling-origin CV, dan analisis residual.
3. `task3_figures` — membuat 9 visualisasi.
4. `task3_report` — menyusun dua PDF laporan dan draf artikel.

Setiap tahap juga dapat dijalankan terpisah, misalnya:

```bash
python -m src.task3_features
python -m src.task3_models
python -m src.task3_figures
python -m src.task3_report
```

Seluruh proses deterministik dengan seed **42** dan tidak menimpa hasil Tugas 2.

### Keluaran Tugas 3

| Keluaran | Lokasi |
|---|---|
| Laporan PDF (Faraj) | `docs/milestones/tugas-3/Tugas3_2410631250011_Faraj Mu'afa Dhamir_Kelompok8.pdf` |
| Laporan PDF (Apriansyah) | `docs/milestones/tugas-3/Tugas3_2410631250042_Apriansyah Maulana_Kelompok8.pdf` |
| Log eksperimen | `docs/milestones/tugas-3/experiment_log.md` |
| Penilaian risiko | `docs/milestones/tugas-3/risk_assessment.md` |
| Panduan rilis/tag | `docs/milestones/tugas-3/release_guide.md` |
| Draf artikel (Metode & Hasil) | `docs/draft_artikel_metode_hasil.md` |
| Dataset modeling | `data/processed/task3_modeling_dataset.csv` |
| Ringkasan angka kunci | `tables/t3_summary.json` |
| Versi & checksum data | `tables/t3_data_version.json` |
| Metrik semua model | `tables/t3_metrics.csv` |
| Prediksi validation/test | `tables/t3_predictions_validation.csv`, `tables/t3_predictions_test.csv` |
| Sensitivitas alpha | `tables/t3_alpha_sensitivity.csv` |
| Bootstrap & uji berpasangan | `tables/t3_bootstrap_ci.csv`, `tables/t3_paired_tests.csv` |
| Koefisien & stabilitas | `tables/t3_coefficients.csv`, `tables/t3_coefficient_stability.csv` |
| Rolling-origin CV | `tables/t3_rolling_cv.csv` |
| Residual & error terburuk | `tables/t3_residual_by_*.csv`, `tables/t3_worst_errors.csv` |
| Autokorelasi lag-1 | `tables/t3_lag_autocorrelation.csv` |
| Gambar Tugas 3 | `figures/t3_fig_01` … `t3_fig_09` |

### Struktur tambahan Tugas 3

```text
.
├── data/processed/
│   └── task3_modeling_dataset.csv   # 306 observasi siap model
├── src/
│   ├── task3_config.py              # seed, split, fitur, alpha, path
│   ├── task3_features.py            # target t+1 + dataset modeling
│   ├── task3_models.py              # baseline, Ridge, evaluasi, bootstrap, CV
│   ├── task3_figures.py             # 9 visualisasi
│   ├── task3_report.py              # PDF + draf artikel
│   └── run_task3.py                 # orkestrator Tugas 3
├── tables/t3_*.csv|json             # tabel dan ringkasan Tugas 3
├── figures/t3_fig_*.png             # gambar Tugas 3
└── docs/
    ├── draft_artikel_metode_hasil.md
    └── milestones/tugas-3/          # laporan, log, risiko, panduan rilis
```

### Keputusan metodologis Tugas 3

- **Satu metode utama:** Ridge, karena target kontinu, observasi terbatas, dan
  fitur lingkungan saling berkorelasi. Alternatif (klasifikasi, clustering,
  association rule, ARIMA per negara, random forest) ditolak dengan alasan
  metodologis yang didokumentasikan.
- **Unit evaluasi:** negara-tahun, bukan baris mentah, karena kunci
  negara-tahun di data asli tidak unik.
- **Horizon:** satu tahun; hanya pasangan tahun berurutan yang dipakai.
- **Split berbasis waktu:** train/validation/test tidak saling tumpang tindih.
- **Kontrol kebocoran:** scaler di-fit pada data latih; alpha hanya dari
  validation; test dievaluasi sekali; model final di-refit pada
  train+validation.
- **Ketidakpastian:** cluster bootstrap per negara (1.000 replikasi) dan uji
  Wilcoxon berpasangan.
- **Stabilitas:** rolling-origin CV empat fold dan perbandingan koefisien
  antar-fold.

### Batasan Tugas 3

1. Dataset diindikasikan sintetis; hasil tidak merepresentasikan iklim nyata.
2. Hanya 15 negara dan 24 tahun; tidak representatif global.
3. Test hanya 44 observasi dan 15 cluster; ketidakpastian besar.
4. Target hanya satu tahun ke depan; horizon panjang tidak diuji.
5. Ridge linear; hubungan nonlinear tidak dimodelkan (disengaja karena sinyal
   lemah dan n kecil).
6. Tidak ada validasi eksternal pada data resmi.
7. Analisis segmen memiliki n sangat kecil; fairness tidak dapat disimpulkan
   secara definitif.
8. Model tidak layak dipakai untuk kebijakan, peringatan dini, atau perankingan
   negara.

### Kontribusi Tugas 3

| Nama | NIM | Kontribusi |
|---|---|---|
| Faraj Mu'afa Dhamir | 2410631250011 | Feature engineering, baseline, model Ridge, tuning, evaluasi, error analysis, visualisasi, draf laporan, artefak reproduksi |
| Apriansyah Maulana | 2410631250042 | Konsep penelitian dan pertanyaan analitik (Tugas 1–2); reviu metodologi, hasil, dan penilaian risiko **(perlu konfirmasi)** |

> Catatan integritas: repositori tidak memuat catatan kerja Tugas 3 per anggota.
> Baris Apriansyah ditandai *perlu konfirmasi* dan wajib disepakati kelompok
> sebelum unggah.

---

## Tugas 2 — Akuisisi, Kualitas Data, dan EDA

**Analisis Korelasi Emisi CO2 dengan Perubahan Suhu Rata-rata di Indonesia
(2000–2023)**

Repositori ini juga berisi pipeline akuisisi data, profiling kualitas data,
cleaning, integrasi, transformasi, exploratory data analysis (EDA), dan
pembangunan laporan PDF untuk Tugas Kelompok 2. Seluruh angka dan gambar
dihasilkan ulang oleh kode; berkas mentah tidak pernah diedit manual.

### Ringkasan hasil Tugas 2

- Dataset mentah: **1.000 baris × 10 kolom**, **15 negara**, tahun **2000–2023**.
- Kunci `(country, year)` **tidak unik**: hanya **340 dari 360** kombinasi
  negara-tahun yang tersedia, dengan **660 baris** berbagi kunci (1–8 rekaman
  per kunci).
- **20 negara-tahun hilang** (5,56%); Indonesia kehilangan **2013** dan **2017**.
- Tidak ada sel kosong, duplikat baris persis, atau outlier statistik (IQR dan
  |z| > 3).
- Terdapat inkonsistensi domain yang kuat (fluktuasi populasi ekstrem, suhu
  tropis tidak wajar, variabilitas dalam kunci hampir sebesar seluruh data),
  sehingga dataset **kemungkinan besar bersintetis**.
- Indonesia: rata-rata CO2 **10,97 ton/kapita**, rata-rata suhu **18,84 °C**.
- Tren CO2 Indonesia: slope **+0,030/tahun**, p = **0,753** (tidak signifikan).
- Tren suhu Indonesia: slope **+0,203 °C/tahun**, p = **0,170** (tidak
  signifikan).
- Korelasi CO2–suhu Indonesia: **r = 0,176**, p = **0,434**, R² = **0,031**
  (lemah dan tidak signifikan; sensitif terhadap grain agregasi).

Karena itu, seluruh temuan EDA dibaca sebagai **latihan metodologis**, bukan
sebagai bukti empiris tentang iklim Indonesia.

### Dataset

- **Judul**: *Climate Change Dataset — Dataset of Temperature, Emissions, and
  Environmental Trends (2000–2024)*
- **Penerbit**: Bhadra Mohit (Kaggle)
- **Sumber**: <https://www.kaggle.com/datasets/bhadramohit/climatechange-dataset>
- **Lisensi**: Community Data License Agreement
- **Tanggal akses**: 4 Desember 2026
- **Berkas mentah**: `data/raw/climate_change_dataset.csv`
- **SHA-256**: `32e1c4fb71964d68add91c1c5cfe855f0c6b275f8573c87c9e124d0d00a10cf2`

Kaggle API mengembalikan HTTP 403 tanpa kredensial. Berkas diperoleh dari mirror
publik dengan karakteristik identik (1.000 baris, 15 negara, 2000–2023).
Metadata lengkap tersimpan di `data/raw/acquisition_metadata.json` dan
`docs/acquisition_log.md`. Pipeline mendukung penggantian dengan berkas Kaggle
asli tanpa mengubah kode analisis.

### Cara menjalankan Tugas 2

```bash
python -m src.run_pipeline
```

Pipeline menjalankan lima tahap secara berurutan:

1. `acquire_data` — mengunduh data bila belum ada, menghitung SHA-256, menulis
   metadata.
2. `profile_data` — memeriksa null, duplikasi, outlier, distribusi,
   inkonsistensi, label, skema.
3. `clean_transform` — normalisasi, agregasi negara-tahun, panel lengkap,
   integrasi referensi.
4. `eda` — statistik deskriptif, tren, korelasi, perbandingan, 10 gambar.
5. `build_report` — menyusun laporan PDF.

Untuk mengunduh ulang berkas mentah:

```bash
python -m src.run_pipeline --force-download
```

Setiap tahap juga dapat dijalankan terpisah, misalnya `python -m src.eda`.

### Keluaran utama Tugas 2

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

### Keputusan metodologis Tugas 2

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

### Keterbatasan Tugas 2

1. Dataset kemungkinan sintetis dan tidak merepresentasikan iklim Indonesia
   sebenarnya.
2. Cakupan hanya 15 negara sehingga tidak representatif secara global.
3. Grain mentah tidak unik; agregasi mean berpotensi menghilangkan informasi.
4. Terdapat 20 negara-tahun hilang, termasuk Indonesia 2013 dan 2017.
5. Analisis bersifat asosiatif, bukan kausal.
6. Label negara tidak sepenuhnya baku (UK dan USA memakai singkatan).

---

## Release dan tag

| Milestone | Tag | Tautan |
|---|---|---|
| Tugas 2 | `tugas-2` | <https://github.com/Akufaraj/climate-change-bigdata/releases/tag/tugas-2> |
| Tugas 3 | `tugas-3` | <https://github.com/Akufaraj/climate-change-bigdata/releases/tag/tugas-3> (setelah rilis) |

- Repositori: <https://github.com/Akufaraj/climate-change-bigdata>
- Tag Tugas 2: <https://github.com/Akufaraj/climate-change-bigdata/tree/tugas-2>

Seluruh anggota kelompok menggunakan URL release **`tugas-3`** yang sama untuk
pengumpulan Tugas 3. Prosedur pembuatan tag tanpa menghilangkan riwayat Tugas 2
ada di `docs/milestones/tugas-3/release_guide.md`.

## Kontribusi keseluruhan

| Nama | NIM | Kontribusi |
|---|---|---|
| Apriansyah Maulana | 2410631250042 | Konsep penelitian, perumusan pertanyaan analitik, reviu laporan; reviu metodologi/hasil/risiko Tugas 3 (perlu konfirmasi) |
| Faraj Mu'afa Dhamir | 2410631250011 | Akuisisi data, profiling kualitas, cleaning/transformasi, EDA, visualisasi, laporan; fitur, model, evaluasi, error analysis, dan artefak Tugas 3 |
