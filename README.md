# Final Project Pengantar Big Data — Kelompok 8

**Evaluasi Empiris Regresi Ridge dan Keterbatasan Data Sintetis dalam Prediksi Anomali Suhu Tahun Berikutnya pada Panel Iklim 15 Negara (2000–2023)**

| Atribut | Keterangan |
|---|---|
| **Kelompok** | Kelompok 8 |
| **Anggota 1** | Faraj Mu'afa Dhamir (NIM: `2410631250011`) |
| **Anggota 2** | Apriansyah Maulana (NIM: `2410631250042`) |
| **Mata kuliah** | Pengantar Big Data |
| **Dosen pengampu** | Nono Heryana, S.Kom., M.Kom. |
| **Program studi** | Sistem Informasi — Fakultas Ilmu Komputer, Universitas Singaperbangsa Karawang |
| **Versi eksperimen / data** | `t3-1.0` / `panel-tugas2-1.0` |
| **Seed deterministik** | `42` |

> **Peringatan interpretasi.** Audit kualitas data menunjukkan dataset sumber diindikasikan kuat bersifat **sintetis/simulasi**. Seluruh temuan merupakan **latihan metodologis**, **bukan** bukti empiris tentang iklim nyata di Indonesia maupun negara lain, dan **tidak boleh** dipakai sebagai dasar kebijakan atau klaim kausal.

---

## Ringkasan Penelitian Terintegrasi (Tugas 1–4)

Repositori ini mengintegrasikan seluruh tahapan penelitian Kelompok 8 menjadi satu alur tunggal yang konsisten:

1. **Perumusan & Revisi Tugas 1:** Mengoreksi klaim awal Data Card — rentang tahun aktual adalah **2000–2023** (bukan 2000–2024), berkas mentah memuat **1.000 baris** dengan kunci `(country, year)` ganda (340 dari 360 kombinasi tersedia; 660 baris berbagi kunci), dan terdapat **20 kombinasi hilang** termasuk Indonesia 2013 & 2017. Sisa topik lama Tugas 1 (`ispu_jakarta_clean.csv`) telah dibersihkan.
2. **Akuisisi, Kualitas Data & EDA (`src/run_pipeline.py`):**
   - Checksum SHA-256 data mentah: `32e1c4fb71964d68add91c1c5cfe855f0c6b275f8573c87c9e124d0d00a10cf2`.
   - Indikasi sintetis: simpangan baku suhu dalam satu negara-tahun **7,78 °C**, fluktuasi populasi ekstrem (Mexico 2021 sebesar **2.373,35%**), suhu Indonesia turun hingga **12,7 °C**.
   - Indonesia: rata-rata CO₂ **10,97 ton/kapita** (peringkat 6/15), rata-rata suhu **18,84 °C** (peringkat 13/15). Tren CO₂ (+0,030/tahun; *p* = 0,753) dan tren suhu (+0,203 °C/tahun; *p* = 0,170) tidak signifikan.
   - Korelasi CO₂–suhu Indonesia lemah dan sensitif terhadap *grain* agregasi: mean *r* = **0,176** (*p* = 0,434; *R*² = 0,031), median *r* = **0,064**, baris mentah *r* = **−0,091**.
3. **Pemodelan Prediktif & Penilaian Risiko (`src/run_task3.py`):**
   - Dataset modeling: **306 observasi** berurutan dari 15 negara; target `target_temp_anomaly_next` (*t*+1 terhadap baseline 2000–2004).
   - Split berbasis waktu: Train 2001–2017 (**221**), Validation 2018–2020 (**41**), Test 2021–2023 (**44**).
   - `make_pipeline(StandardScaler(), Ridge(alpha))` dengan *alpha* terpilih = **100** (dari validation).
   - Hasil test Ridge: MAE **4,386 °C** (95% CI: 3,481–5,369), RMSE **5,891 °C** (95% CI: 4,767–6,919), *R*² **−0,052** (95% CI: −0,349–0,027), *skill* vs mean **−0,008**, uji Wilcoxon vs mean *p* = **0,656** (tidak berbeda signifikan).
   - Rasio simpangan baku prediksi/target hanya **0,106** (model hampir konstan); autokorelasi lag-1 *pooled* *r* = **0,079** (*p* = 0,166).
   - **Kesimpulan utama:** Tidak ada bukti keterampilan prediktif *out-of-sample*.
4. **Artikel Jurnal, Presentasi & Reproduksibilitas (`src/build_final_outputs.py`):**
   - Artikel ilmiah final berbahasa Indonesia (`article/artikel_final.md` & `article/ArtikelFinal_Kelompok08.pdf`).
   - Presentasi final (`Presentasi_Kelompok08.pdf`), laporan uji reproduksibilitas (`docs/reproducibility_report.md`), dan template refleksi anggota (`docs/milestones/tugas-4/`).

---

## Cara Menjalankan Ulang dari Lingkungan Kosong (Reproduksibilitas)

Prasyarat: **Python 3.10+** (teruji pada **Python 3.13.5**, Windows 11). Seluruh versi dependensi di-pin di `requirements.txt`.

```bash
# 1. Buat dan aktifkan virtual environment baru
python -m venv .venv
# Windows (PowerShell / CMD):
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

# 2. Instal dependensi ter-pin
pip install -r requirements.txt

# 3. Jalankan pipeline Tugas 2 (akuisisi, profiling, cleaning, EDA, laporan)
python -m src.run_pipeline

# 4. Jalankan pipeline Tugas 3 (feature engineering, Ridge, evaluasi, grafik, laporan)
python -m src.run_task3

# 5. Bangun luaran final Tugas 4 (PDF artikel, presentasi, template refleksi)
python -m src.build_final_outputs
```

> **Catatan uji reproduksibilitas:** Hasil pengujian teknis pada `.venv` baru tercatat lengkap pada [`docs/reproducibility_report.md`](docs/reproducibility_report.md). Daftar periksa eksekusi mandiri oleh anggota non-penulis-utama kode (**Apriansyah Maulana**) tersedia pada Bagian 5 dokumen tersebut untuk dijalankan dan diisi sebelum pengumpulan final.

---

## Struktur Repositori Final

```text
.
├── article/
│   ├── artikel_final.md                  # Sumber Markdown artikel jurnal final
│   └── ArtikelFinal_Kelompok08.pdf       # PDF artikel jurnal final
├── data/
│   ├── raw/                              # climate_change_dataset.csv + acquisition_metadata.json
│   └── processed/                        # Data bersih, panel 360 baris, subset Indonesia, dataset modeling 306 baris
├── docs/
│   ├── acquisition_log.md                # Log akuisisi & SHA-256
│   ├── cleaning_notes.md                 # Catatan cleaning, integrasi & transformasi
│   ├── data_dictionary.md                # Kamus data lengkap
│   ├── data_quality_report.md            # Laporan audit kualitas data
│   ├── eda_report.md                     # Laporan EDA
│   ├── reproducibility_report.md         # Laporan uji reproduksibilitas & checklist Apriansyah
│   ├── draft_artikel_data.md             # Draf awal bagian data (Tugas 2)
│   ├── draft_artikel_metode_hasil.md     # Draf awal metode & hasil (Tugas 3)
│   └── milestones/
│       ├── tugas-1/                      # Data card & laporan Tugas 1
│       ├── tugas-2/                      # Laporan PDF Tugas 2
│       ├── tugas-3/                      # Log eksperimen, risk assessment, panduan rilis & PDF Tugas 3
│       └── tugas-4/                      # Template refleksi (Refleksi_NIM.pdf) & panduan rilis final
├── figures/                              # fig_01..fig_10 (EDA) & t3_fig_01..t3_fig_09 (Pemodelan)
├── src/                                  # Seluruh skrip deterministik pipeline Tugas 2, 3, & Final
├── tables/                               # 47 berkas CSV & JSON sumber seluruh angka artikel/presentasi
├── LICENSE                               # Lisensi MIT
├── Presentasi_Kelompok08.pdf             # Berkas presentasi final kelompok (10 slide 16:9)
├── README.md                             # Dokumentasi utama proyek final
└── requirements.txt                      # Dependensi Python ter-pin
```

---

## Rilis GitHub (`final`) dan Panduan Pengumpulan LMS

- **Repositori GitHub:** <https://github.com/Akufaraj/climate-change-bigdata>
- **Tag/Release Final:** `[PLACEHOLDER_RELEASE_FINAL — buat tag 'final' & release setelah push: https://github.com/Akufaraj/climate-change-bigdata/releases/tag/final]`
- **Riwayat Milestone Sebelumnya:** tag `tugas-2` (<https://github.com/Akufaraj/climate-change-bigdata/releases/tag/tugas-2>) dan `tugas-3`.

Setiap anggota mengunggah berkas masing-masing melalui akun LMS pribadi dengan penamaan berikut (detail langkah push & pembuatan tag ada di [`docs/milestones/tugas-4/release_and_submission_guide.md`](docs/milestones/tugas-4/release_and_submission_guide.md)):

| Anggota | Artikel Final | Refleksi Pribadi | URL LMS |
|---|---|---|---|
| Faraj Mu'afa Dhamir (`2410631250011`) | `ArtikelFinal_2410631250011_Faraj Mu'afa Dhamir_Kelompok08.pdf` | `Refleksi_2410631250011.pdf` | URL repo + URL release/tag `final` yang sama |
| Apriansyah Maulana (`2410631250042`) | `ArtikelFinal_2410631250042_Apriansyah Maulana_Kelompok08.pdf` | `Refleksi_2410631250042.pdf` | URL repo + URL release/tag `final` yang sama |

---

## Kontribusi Anggota

| Nama | NIM | Kontribusi | Status |
|---|---|---|---|
| Faraj Mu'afa Dhamir | 2410631250011 | Akuisisi data, audit kualitas, cleaning, EDA, feature engineering, model Ridge & baseline, evaluasi, visualisasi, uji reproduksibilitas teknis, artikel & presentasi | Terverifikasi |
| Apriansyah Maulana | 2410631250042 | Konsep penelitian & pertanyaan analitik (Tugas 1–2); reviu metodologi, hasil, penilaian risiko, serta uji reproduksibilitas mandiri (Tugas 3–4) | **Perlu konfirmasi anggota** & isian refleksi |
