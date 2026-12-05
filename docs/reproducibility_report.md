# Laporan Uji Reproduksibilitas — Proyek Final Kelompok 8

**Proyek:** Regresi Ridge untuk Prediksi Anomali Suhu Tahun Berikutnya pada Panel Iklim 15 Negara (2000–2023)  
**Kelompok:** Kelompok 8 — Pengantar Big Data, Program Studi Sistem Informasi, FASILKOM, Universitas Singaperbangsa Karawang  
**Anggota:** Faraj Mu'afa Dhamir (2410631250011) dan Apriansyah Maulana (2410631250042)  
**Tanggal uji teknis:** 5 Desember 2026

> **Catatan integritas:** Pengujian teknis di Bagian 1–4 dilakukan pada lingkungan virtual bersih (`.venv` baru) di mesin pengembang untuk memverifikasi kesesuaian keluaran kode terhadap berkas `tables/` bawaan. Pengujian oleh anggota non-penulis-utama kode (**Apriansyah Maulana**) **belum diklaim selesai** dan disediakan daftar periksa khusus pada Bagian 5 untuk dijalankan serta diisi secara mandiri mengikuti `README.md`.

---

## 1. Lingkungan Pengujian Teknis

| Komponen | Nilai |
|---|---|
| Sistem operasi | `Windows-11-10.0.26300-SP0` |
| Versi Python | `3.13.5` |
| Lingkungan | Virtual environment baru (`.venv`) dari nol |
| Perintah instalasi | `pip install -r requirements.txt` |
| Versi paket teruji (di-pin) | `pandas==3.1.2`, `numpy==2.5.5`, `matplotlib==3.11.2`, `scipy==1.18.1`, `scikit-learn==1.9.1`, `reportlab==5.1.3` |
| Seed acak | `42` (`src/task3_config.py`) |
| Versi eksperimen / data | `t3-1.0` / `panel-tugas2-1.0` |

---

## 2. Urutan Perintah dan Waktu Eksekusi

Seluruh perintah dijalankan dari direktori akar repositori setelah aktivasi `.venv`:

1. **Pipeline Tugas 2 (`python -m src.run_pipeline`)** — selesai dalam **11,9 detik** (exit code `0`):
   - `akuisisi` (`0,0 dtk`): berkas mentah `data/raw/climate_change_dataset.csv` terverifikasi (unduhan dilewati karena sudah ada), SHA-256 `32e1c4fb71964d68add91c1c5cfe855f0c6b275f8573c87c9e124d0d00a10cf2`, profil `1.000 × 10`, 15 negara, 2000–2023.
   - `profiling` (`0,2 dtk`): 340 kunci unik negara-tahun, 20 kunci hilang, 0 outlier IQR.
   - `cleaning` (`0,1 dtk`): 1.000 baris bersih, 340 agregat, 360 baris panel (20 missing); korelasi Indonesia `raw=-0,091`, `mean=0,176`, `median=0,064`.
   - `eda` (`5,5 dtk`): menghasilkan 10 gambar (`figures/fig_01` s.d. `fig_10`) dan `docs/eda_report.md`; Indonesia `r=0,176 (p=0,434)`, slope CO2 `+0,030`, slope suhu `+0,203`.
   - `laporan` (`6,0 dtk`): membangun PDF laporan Tugas 2 (`2.297.096` byte).

2. **Pipeline Tugas 3 (`python -m src.run_task3`)** — selesai dalam **17,1 detik** (exit code `0`):
   - `feature engineering` (`0,1 dtk`): menghasilkan `data/processed/task3_modeling_dataset.csv` (**306 baris**, train `221`, validation `41`, test `44`).
   - `model dan evaluasi` (`6,6 dtk`): alpha terpilih `100.0`; test Ridge MAE `4,3861 °C`, RMSE `5,8908 °C`, R² `−0,0522`, skill vs mean `−0,0082`.
   - `visualisasi` (`3,4 dtk`): menghasilkan 9 gambar (`figures/t3_fig_01` s.d. `t3_fig_09`).
   - `laporan dan artikel` (`7,0 dtk`): membangun dua PDF laporan Tugas 3 serta `docs/draft_artikel_metode_hasil.md`.

---

## 3. Perbandingan Keluaran dengan Baseline `tables/` Sebelumnya

Seluruh 47 berkas di `tables/` sebelum dan sesudah eksekusi ulang dibandingkan secara terprogram:

| Kelompok Berkas | Jumlah | Hasil Perbandingan | Keterangan |
|---|---:|---|---|
| Berkas Tugas 2 (`tb_*.csv`, `data_dictionary.csv`, `*.json`) & `t3_feature_dictionary.csv`, `t3_split_summary.csv` | 30 | **Identik 100%** (mengabaikan CRLF/LF) | Tidak ada perbedaan angka maupun teks. |
| Berkas metrik/prediksi/residual Tugas 3 (`t3_*.csv`) | 15 | Selisih numerik maks. **`1,776 × 10⁻¹⁴`** | Perbedaan presisi floating-point mesin (IEEE 754) antar-versi `numpy`/`scipy`/`scikit-learn`. |
| `t3_paired_tests.csv` & `t3_summary.json` | 2 | Selisih teks disengaja pada kolom `interpretasi` (4 baris) + epsilon numerik | Perbaikan logika signifikansi Wilcoxon `p < 0,05` (lihat Bagian 4). |
| Checksum SHA-256 sumber data (`t3_data_version.json`) | 3 berkas | **Identik byte-for-byte** | `raw`: `32e1c4...`; `panel`: `28a06c...`; `records_clean`: `d004db...` |

---

## 4. Masalah yang Ditemukan dan Perbaikan yang Dilakukan

| No. | Temuan / Masalah | Akar Masalah | Perbaikan yang Diterapkan |
|---|---|---|---|
| 1 | Berkas sisa Tugas 1 (`data/processed/ispu_jakarta_clean.csv`) masih tersimpan | Sisa topik kualitas udara Jakarta sebelum migrasi ke dataset iklim | Berkas dihapus; catatan di `experiment_log.md` dan `src/task3_report.py` diperbarui agar konsisten. |
| 2 | Label `interpretasi` uji Wilcoxon pada `src/task3_models.py` menulis `"Ridge lebih baik (error absolut lebih kecil)"` untuk `ridge_vs_mean` (`p = 0,656`) dan `ridge_vs_ols` (`p = 0,421`) | Percabangan hanya memeriksa `diff.median() < 0` tanpa `p_value < 0,05` | Diperbaiki pada `src/task3_models.py` agar mensyaratkan `p_value < 0,05`; nilai statistik dan `p_value` tidak berubah dan kini sinkron dengan narasi `"Tidak berbeda signifikan (p >= 0,05)"`. |
| 3 | SHA-256 `climate_change_country_year.csv` dan `climate_change_records_clean.csv` berubah saat dijalankan ulang di Windows | `pandas.DataFrame.to_csv()` memakai pemisah baris bawaan OS (`\r\n` di Windows vs `\n` di Linux) | Ditambahkan `lineterminator="\n"` pada `config.save_csv()` di `src/config.py` dan ekspor matriks korelasi di `src/eda.py`; SHA-256 kembali identik (`28a06c...` dan `d004db...`). |
| 4 | `requirements.txt` tidak mem-pin versi paket (`>=`) | Risiko perbedaan versi pustaka saat dijalankan ulang oleh anggota lain | Seluruh 6 dependensi inti di-pin ke versi teruji (`pandas==3.1.2`, `numpy==2.5.5`, `matplotlib==3.11.2`, `scipy==1.18.1`, `scikit-learn==1.9.1`, `reportlab==5.1.3`). |
| 5 | `.gitignore` belum mengecualikan `task-4-lms.pdf` dan berkas sementara artikel | Aturan lama hanya mengecualikan `task-3-lms.pdf` | Ditambahkan `task-4-lms.pdf`, `task-*-lms.pdf`, dan ekstensi bantu LaTeX ke `.gitignore`. |
| 6 | Observasi non-fatal saat eksekusi ulang | (a) `acquire_data.py` memperbarui field `accessed_at_utc` pada `acquisition_metadata.json` setiap kali dijalankan; (b) di lingkungan terisolasi muncul peringatan `Permission denied` pada cache font matplotlib (`fontlist-*.json`) | Didokumentasikan sebagai perilaku normal; tidak memengaruhi angka, grafik PNG, atau keluaran PDF. |

---

## 5. Checklist Uji Reproduksibilitas oleh Anggota Non-Penulis-Utama Kode

Bagian ini **wajib dijalankan dan diisi oleh Apriansyah Maulana (NIM 2410631250042)** dari lingkungan kosong hanya bermodalkan `README.md`:

- **Penguji:** Apriansyah Maulana (2410631250042)
- **Tanggal pengujian:** `____ / ____ / 2026`
- **OS & Versi Python yang digunakan:** `__________________________`

| No. | Langkah Verifikasi (`README.md`) | Status | Catatan / Hasil yang Diamati |
|---:|---|---|---|
| 1 | Clone repositori / ekstrak rilis di direktori baru yang bersih | `[ ]` | |
| 2 | Buat virtual environment baru (`python -m venv .venv`) dan aktifkan | `[ ]` | |
| 3 | Instal dependensi (`pip install -r requirements.txt`) tanpa error | `[ ]` | |
| 4 | Jalankan `python -m src.run_pipeline` hingga selesai (exit code 0) | `[ ]` | Waktu eksekusi: `____` detik |
| 5 | Jalankan `python -m src.run_task3` hingga selesai (exit code 0) | `[ ]` | Waktu eksekusi: `____` detik |
| 6 | Verifikasi hasil kunci `tables/t3_summary.json`: `selected_alpha == 100.0`, `test_ridge_mae ≈ 4.386`, `test_ridge_r2 ≈ -0.052` | `[ ]` | |
| 7 | Verifikasi SHA-256 data mentah (`32e1c4...`) dan panel (`28a06c...`) di `tables/t3_data_version.json` | `[ ]` | |
| 8 | Verifikasi seluruh gambar di `figures/` dan PDF di `article/` serta `docs/milestones/` terbuka normal | `[ ]` | |
| 9 | Catat kendala (jika ada) dan tanda tangani konfirmasi kontribusi Tugas 3–4 | `[ ]` | |
