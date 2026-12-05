# Log Eksperimen Tugas 3

**Judul:** Regresi Terregularisasi untuk Prediksi Anomali Suhu Tahun Berikutnya
pada Panel Iklim 15 Negara (2000–2023)

**Kelompok:** Kelompok 8 — Pengantar Big Data

**Versi eksperimen:** `t3-1.0`

**Versi data:** `panel-tugas2-1.0`

**Seed:** `42`

> Dataset diindikasikan sintetis. Seluruh hasil adalah latihan metodologis,
> bukan bukti empiris iklim dan bukan klaim kausal.

## 1. Ringkasan Keputusan

| Keputusan | Nilai | Alasan |
|---|---|---|
| Metode | Regresi ridge | Target kontinu, n kecil, fitur berkorelasi, perlu interpretasi dan kontrol overfitting |
| Target | `target_temp_anomaly_next` | Anomali suhu t+1; menghindari level antarnegara yang trivial |
| Unit evaluasi | Negara-tahun | Sesuai grain panel Tugas 2 |
| Horizon | 1 tahun | Hanya pasangan tahun berurutan |
| Split | Train 2001–2017; validation 2018–2020; test 2021–2023 | Berbasis waktu; test tidak dipakai untuk tuning |
| Alpha | 100 | RMSE validation terkecil |
| Baseline | Mean, persistence, country mean, OLS | Pembanding sederhana dan pembanding tanpa regularisasi |
| Metrik utama | MAE, RMSE, R² | Satuan °C, sensitivitas error besar, proporsi variasi |
| Stabilitas | Rolling-origin 4 fold + koefisien antar-fold | Menguji ketergantungan pada satu split |
| Ketidakpastian | Cluster bootstrap 1.000× per negara | Dependensi dalam negara |
| Uji banding | Wilcoxon berpasangan | Error absolut berpasangan per negara-tahun |

## 2. Data dan Versi

| Item | Nilai |
|---|---|
| Panel Tugas 2 | 360 baris; 340 teramati; 20 missing (5,56%) |
| Negara | 15 |
| Periode | 2000–2023 |
| Dataset modeling | 306 baris; 15 negara; target 2001–2023 |
| Baris tanpa t+1 | 15 (tahun terakhir per negara) |
| Baris dengan celah tahun | 19 |
| SHA-256 panel | `28a06c99e0d7f7ec582c86a84d646629aaac972a23e735026f78a9c51488489f` |
| SHA-256 data mentah | `32e1c4fb71964d68add91c1c5cfe855f0c6b275f8573c87c9e124d0d00a10cf2` |

Berkas sisa topik lama `data/processed/ispu_jakarta_clean.csv` tidak digunakan
karena tidak terdokumentasi di Tugas 2 dan tidak relevan dengan panel iklim;
berkas tersebut telah dihapus saat integrasi proyek final.

## 3. Feature Engineering

| Fitur | Definisi | Sumber |
|---|---|---|
| `temp_anomaly_c` | Suhu tahun t dikurangi rata-rata negara 2000–2004 | Tugas 2 |
| `co2_emissions_tons_per_capita` | Emisi CO2 per kapita tahun t | Tugas 2 |
| `renewable_energy_pct` | Pangsa energi terbarukan tahun t | Tugas 2 |
| `forest_area_pct` | Luas hutan tahun t | Tugas 2 |
| `rainfall_mm` | Curah hujan tahun t | Tugas 2 |
| `sea_level_rise_mm` | Kenaikan muka laut tahun t | Tugas 2 |
| `extreme_weather_events` | Kejadian cuaca ekstrem tahun t | Tugas 2 |
| `log_population` | log natural populasi tahun t | Turunan |
| `target_temp_anomaly_next` | `temp_anomaly_c` tahun t+1 | Turunan |

Tidak ada imputasi. Baris yang tidak memiliki t+1 berurutan tidak dipakai.

## 4. Pembagian Data

| Split | n | Negara | Tahun target | Share | Mean target | Std target |
|---|---:|---:|---|---:|---:|---:|
| Train | 221 | 15 | 2001–2017 | 72,22% | −0,2665 | 6,1436 |
| Validation | 41 | 15 | 2018–2020 | 13,40% | 0,4008 | 6,7820 |
| Test | 44 | 15 | 2021–2023 | 14,38% | 1,0378 | 5,8092 |

## 5. Kontrol Kebocoran

1. Target memakai t+1; fitur hanya t.
2. Pasangan tahun tidak berurutan dibuang.
3. `StandardScaler` di-fit di dalam pipeline pada data latih.
4. Alpha dipilih hanya dari validation.
5. Model final di-fit ulang pada train+validation sebelum test.
6. Test dievaluasi sekali; tidak ada iterasi model berdasarkan test.
7. Tidak ada imputasi yang memakai statistik test.

## 6. Model dan Parameter

- Model utama: `make_pipeline(StandardScaler(), Ridge(alpha=...))`.
- Grid alpha: 0,01; 0,1; 1; 10; 100; 1.000.
- Alpha terpilih: **100** (RMSE validation 6,7156).
- Baseline mean: rata-rata target training.
- Baseline persistence: `temp_anomaly_c` tahun berjalan.
- Baseline country mean: rata-rata target per negara; fallback mean global.
- OLS: regresi linear tanpa regularisasi dengan fitur yang sama.

### 6.1 Sensitivitas Alpha (Validation)

| Alpha | MAE | RMSE | R² | Dipilih |
|---:|---:|---:|---:|:---:|
| 0,01 | 5,1687 | 6,7353 | −0,0109 | Tidak |
| 0,10 | 5,1687 | 6,7352 | −0,0109 | Tidak |
| 1,00 | 5,1690 | 6,7348 | −0,0108 | Tidak |
| 10,00 | 5,1716 | 6,7313 | −0,0097 | Tidak |
| 100,00 | 5,2073 | 6,7156 | −0,0050 | Ya |
| 1.000,00 | 5,2917 | 6,7204 | −0,0065 | Tidak |

Kurva sangat datar. Perbedaan RMSE antaralpha hanya sekitar 0,02 °C.

## 7. Hasil Validation

| Model | n | MAE | RMSE | R² | Bias | Skill vs mean |
|---|---:|---:|---:|---:|---:|---:|
| Mean | 41 | 5,3273 | 6,7319 | −0,0099 | 0,6673 | 0,0000 |
| Persistence | 41 | 7,2600 | 9,1286 | −0,8570 | −1,1395 | −0,8388 |
| Country mean | 41 | 5,1117 | 6,8617 | −0,0492 | 0,9161 | −0,0389 |
| OLS | 41 | 5,1687 | 6,7353 | −0,0109 | 0,6481 | −0,0010 |
| Ridge | 41 | 5,2073 | 6,7156 | −0,0050 | 0,6610 | 0,0049 |

## 8. Hasil Test

| Model | n | MAE | RMSE | R² | Bias | Skill vs mean | Std prediksi |
|---|---:|---:|---:|---:|---:|---:|---:|
| Mean | 44 | 4,4198 | 5,8668 | −0,0437 | 1,1999 | 0,0000 | 0,0000 |
| Persistence | 44 | 6,1206 | 7,4177 | −0,6684 | 1,4270 | −0,5986 | 6,4337 |
| Country mean | 44 | 4,1122 | 5,4645 | 0,0946 | 1,2885 | 0,1325 | 2,1649 |
| OLS | 44 | 4,4163 | 5,9089 | −0,0587 | 1,1618 | −0,0144 | 0,8486 |
| Ridge | 44 | 4,3861 | 5,8908 | −0,0522 | 1,1632 | −0,0082 | 0,6177 |

Target std test = 5,8092. Rasio std prediksi/target Ridge = **0,106**.
Korelasi prediksi–aktual Ridge = **0,0007**.

### 8.1 Bootstrap Ridge (Test)

| Metrik | Estimasi | 95% CI bawah | 95% CI atas |
|---|---:|---:|---:|
| MAE | 4,3861 | 3,4809 | 5,3686 |
| RMSE | 5,8908 | 4,7665 | 6,9191 |
| R² | −0,0522 | −0,3490 | 0,0270 |

### 8.2 Uji Wilcoxon Berpasangan (Test)

| Perbandingan | Median selisih \|error\| | p-value | Interpretasi |
|---|---:|---:|---|
| Ridge vs mean | −0,0345 | 0,656 | Tidak berbeda |
| Ridge vs persistence | −0,6858 | 0,032 | Ridge lebih baik daripada persistence |
| Ridge vs country mean | +0,2707 | 0,351 | Tidak berbeda |
| Ridge vs OLS | −0,0127 | 0,421 | Tidak berbeda |

## 9. Error Analysis

### 9.1 Per Negara (Test, Ridge)

| Negara | n | MAE | RMSE | Bias |
|---|---:|---:|---:|---:|
| Mexico | 3 | 7,601 | 9,558 | 7,546 |
| Russia | 3 | 6,827 | 7,436 | 1,499 |
| UK | 3 | 6,574 | 8,445 | 5,362 |
| South Africa | 3 | 6,290 | 7,070 | −6,290 |
| Indonesia | 3 | 5,532 | 6,748 | 4,255 |
| … | … | … | … | … |
| Germany | 2 | 1,653 | 1,816 | 1,653 |
| Argentina | 3 | 1,351 | 2,174 | 1,351 |

Dengan 2–3 observasi per negara, ranking error tidak stabil.

### 9.2 Per Segmen

| Segmen | n | MAE | RMSE | Bias |
|---|---:|---:|---:|---:|
| Pendapatan High | 20 | 4,271 | 5,568 | 0,749 |
| Pendapatan Upper-middle | 18 | 4,484 | 6,172 | 0,780 |
| Pendapatan Lower-middle | 6 | 4,474 | 6,069 | 3,691 |
| Region Asia | 12 | 3,627 | 4,836 | 0,805 |
| Region Amerika Utara | 9 | 5,213 | 7,119 | 4,333 |
| Region Eropa | 8 | 4,687 | 6,223 | 0,616 |
| Region Amerika Selatan | 6 | 2,074 | 3,655 | 1,985 |
| Region Afrika | 3 | 6,290 | 7,070 | −6,290 |
| Region Eurasia | 3 | 6,827 | 7,436 | 1,499 |
| Region Oseania | 3 | 4,420 | 5,301 | 0,022 |

Bias Lower-middle +3,69 °C jauh lebih besar daripada High +0,75 °C, tetapi
n = 6. Ini indikasi awal, bukan bukti diskriminasi.

## 10. Stabilitas Rolling-Origin

| Model | MAE rata-rata | SD MAE | RMSE rata-rata | SD RMSE | R² rata-rata |
|---|---:|---:|---:|---:|---:|
| Mean | 4,894 | 0,796 | 6,178 | 0,852 | −0,031 |
| Persistence | 6,118 | 1,274 | 7,743 | 1,466 | −0,772 |
| Country mean | 4,596 | 0,565 | 6,028 | 0,795 | 0,015 |
| OLS | 4,909 | 0,781 | 6,321 | 0,963 | −0,079 |
| Ridge | 4,901 | 0,779 | 6,306 | 0,954 | −0,074 |

Fold: (≤2011 → 2012–2014), (≤2014 → 2015–2017), (≤2017 → 2018–2020),
(≤2020 → 2021–2023). Peringkat model berubah antar-fold; tidak ada model yang
konsisten unggul.

### 10.1 Koefisien Antar-Fold

| Fitur | Rata-rata | SD | Min | Max | Tanda dominan |
|---|---:|---:|---:|---:|---:|
| Luas hutan | −0,792 | 0,134 | −0,968 | −0,659 | 100% negatif |
| Emisi CO2 | −0,425 | 0,125 | −0,606 | −0,338 | 100% negatif |
| Anomali suhu | 0,244 | 0,351 | −0,265 | 0,528 | 75% positif |
| Energi terbarukan | 0,150 | 0,084 | 0,054 | 0,248 | 100% positif |
| Cuaca ekstrem | −0,149 | 0,079 | −0,201 | −0,034 | 100% negatif |
| Kenaikan muka laut | 0,136 | 0,216 | −0,104 | 0,387 | 75% positif |
| Curah hujan | 0,113 | 0,070 | 0,029 | 0,194 | 100% positif |
| Log populasi | −0,110 | 0,080 | −0,168 | 0,003 | 75% negatif |

Koefisien final (train+validation): luas hutan −0,494; CO2 −0,250; anomali suhu
+0,228; kenaikan muka laut +0,195; curah hujan +0,151; cuaca ekstrem −0,151;
energi terbarukan +0,077; log populasi −0,017. **Bukan efek kausal.**

## 11. Diagnosa dan Interpretasi

1. Ridge tidak mengungguli baseline mean: skill test −0,0082.
2. R² test negatif: model lebih buruk dari rata-rata test dalam MSE.
3. Prediksi hampir konstan: rasio std 0,106.
4. Autokorelasi lag-1 pooled 0,079 (p = 0,166); tidak ada negara signifikan.
5. Persistence buruk: MAE 6,12 °C; R² −0,668.
6. Peringkat model berubah antar-fold.
7. Interval bootstrap R² mencakup nol.

Kesimpulan: tidak ada bukti keterampilan prediktif. Ini konsisten dengan
indikasi dataset sintetis/acak dan dengan EDA Tugas 2 yang menemukan korelasi
lemah.

## 12. Perintah Reproduksi

```bash
python -m src.task3_features
python -m src.task3_models
python -m src.task3_figures
python -m src.task3_report
# atau seluruh pipeline:
python -m src.run_task3
```

## 13. Artefak

- Dataset modeling: `data/processed/task3_modeling_dataset.csv`
- Ringkasan mesin: `tables/t3_summary.json`
- Versi data: `tables/t3_data_version.json`
- Metrik: `tables/t3_metrics.csv`
- Prediksi: `tables/t3_predictions_validation.csv`, `tables/t3_predictions_test.csv`
- Bootstrap: `tables/t3_bootstrap_ci.csv`
- Uji berpasangan: `tables/t3_paired_tests.csv`
- Alpha: `tables/t3_alpha_sensitivity.csv`
- Koefisien: `tables/t3_coefficients.csv`, `tables/t3_coefficient_stability.csv`
- Rolling CV: `tables/t3_rolling_cv.csv`
- Residual: `tables/t3_residual_by_*.csv`, `tables/t3_worst_errors.csv`
- Gambar: `figures/t3_fig_01` … `t3_fig_09`
- Laporan: `docs/milestones/tugas-3/Tugas3_*.pdf`
- Draf artikel: `docs/draft_artikel_metode_hasil.md`

## 14. Hal yang Perlu Dikonfirmasi

- Kontribusi Tugas 3 per anggota (tabel di laporan masih menandai bagian
  Apriansyah sebagai *perlu konfirmasi*).
- URL release/tag `tugas-3` final setelah push ke GitHub.
- Tanggal pengumpulan sesuai LMS.
