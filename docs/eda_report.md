# Laporan EDA — Tugas 2

**Dataset:** Climate Change Dataset - Dataset of Temperature, Emissions, and Environmental Trends (2000-2024)
**Level analisis:** negara-tahun (panel 15 negara x 24 tahun)
**Observasi teramati:** 340 dari 360 baris panel
**Missing:** 20 negara-tahun (Indonesia: 2013, 2017)

## 1. Pertanyaan Analitik

1. Bagaimana tren emisi CO2 per kapita Indonesia 2000-2023?
2. Bagaimana tren suhu rata-rata Indonesia pada periode yang sama?
3. Seberapa kuat korelasi statistik antara emisi CO2 dan suhu rata-rata Indonesia?
4. Bagaimana posisi tren Indonesia dibanding India, China, dan USA?

## 2. Metode

- **Agregasi:** nilai numerik dirata-rata per negara-tahun (mean); median
  disimpan untuk sensitivitas.
- **Tren:** regresi linear sederhana nilai terhadap tahun, dilengkapi
  korelasi peringkat Spearman.
- **Korelasi:** Pearson, Spearman, dan regresi linear CO2 vs suhu.
- **Perbandingan:** statistik deskriptif per negara dan tahun pembanding.
- **Signifikansi:** alpha 0,05; p-value dilaporkan apa adanya.
- **Visualisasi:** dibuat oleh `src/eda.py` dan disimpan di `figures/`.

## 3. Statistik Deskriptif

### 3.1 Seluruh panel teramati (n = 340)

| variabel | n | mean | std | min | q1 | median | q3 | max | skew | kurtosis |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| avg_temperature_c | 340 | 19.8615 | 5.9651 | 5.1 | 16.15 | 19.9464 | 23.5333 | 34.8 | 0.0319 | -0.041 |
| co2_emissions_tons_per_capita | 340 | 10.4881 | 4.0395 | 0.8 | 7.8 | 10.5875 | 13 | 19.9 | 0.0018 | -0.2826 |
| sea_level_rise_mm | 340 | 3.0289 | 0.8014 | 1.1 | 2.5333 | 3.0163 | 3.55 | 4.9 | 0.0534 | -0.199 |
| rainfall_mm | 340 | 1,707.66 | 505.6933 | 557 | 1,386.00 | 1,687.00 | 2,044.90 | 2,989.00 | 0.0777 | -0.1403 |
| population | 340 | 694,132,726.92 | 287,583,932.76 | 30,190,953.00 | 512,187,370.99 | 713,228,444.33 | 894,033,106.71 | 1,328,981,569.00 | -0.1721 | -0.4707 |
| renewable_energy_pct | 340 | 27.5619 | 9.1544 | 5.65 | 21.2825 | 26.6929 | 33.225 | 50 | 0.268 | -0.2077 |
| extreme_weather_events | 340 | 7.3464 | 2.9779 | 0 | 5.3938 | 7.45 | 9.2708 | 14 | -0.1471 | -0.1694 |
| forest_area_pct | 340 | 40.778 | 12.4772 | 11.2 | 33.9967 | 40.5417 | 49.625 | 68.3 | -0.1431 | -0.3174 |

### 3.2 Indonesia (n = 22)

| variabel | n | mean | std | min | q1 | median | q3 | max | skew | kurtosis |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| avg_temperature_c | 22 | 18.8397 | 4.8631 | 12.7 | 14.955 | 18.75 | 21.8 | 29.1 | 0.6296 | -0.354 |
| co2_emissions_tons_per_capita | 22 | 10.9693 | 3.0785 | 3.45 | 9.4425 | 11.4167 | 12.6833 | 16.7 | -0.4368 | 0.7472 |
| sea_level_rise_mm | 22 | 2.6478 | 0.618 | 1.55 | 2.2107 | 2.625 | 3.2238 | 3.5 | -0.2581 | -1.1775 |
| rainfall_mm | 22 | 1,744.54 | 517.9282 | 586 | 1,390.92 | 1,825.71 | 2,089.02 | 2,692.00 | -0.3613 | -0.0987 |
| population | 22 | 741,088,267.06 | 259,593,090.89 | 320,398,832.50 | 575,818,075.20 | 747,787,542.52 | 834,181,281.12 | 1,250,899,821.00 | 0.3412 | -0.3593 |
| renewable_energy_pct | 22 | 28.5684 | 10.2027 | 11.8667 | 22.605 | 26.6095 | 37.75 | 47.7 | 0.2754 | -0.9195 |
| extreme_weather_events | 22 | 7.6432 | 2.5957 | 3 | 6.1071 | 8.45 | 9.875 | 11 | -0.4667 | -0.8661 |
| forest_area_pct | 22 | 41.4372 | 11.1201 | 18.25 | 36.0775 | 44.1875 | 50.325 | 58.6 | -0.6233 | -0.3498 |

## 4. Pertanyaan 1 — Tren Emisi CO2 Indonesia

![Tren CO2 Indonesia](../figures/fig_01_tren_co2_indonesia.png)

- Rata-rata emisi CO2 per kapita Indonesia: **10.97 ton/kapita/tahun**.
- Nilai awal 2000: **13.94**;
  nilai akhir 2023: **12.90**.
- Perubahan absolut: **-1.04 ton/kapita**
  (-7.5%).
- Slope tren: **+0.030 ton/kapita/tahun**
  (p = 0,753; R² = 0.005).
- Korelasi peringkat tahun vs CO2: rho = 0,067,
  p = 0,766.

**Interpretasi.** Arah slope positif
tetapi tidak signifikan secara statistik
pada alpha 0,05. Fluktuasi tahunan jauh lebih besar daripada tren jangka panjang.
Garis putus-putus pada 2013 dan 2017 menandai tahun yang tidak tersedia di
dataset sumber; nilai tidak diinterpolasi.

## 5. Pertanyaan 2 — Tren Suhu Indonesia

![Tren suhu Indonesia](../figures/fig_02_tren_suhu_indonesia.png)

- Rata-rata suhu Indonesia: **18.84 °C**.
- Nilai awal 2000: **23.59 °C**;
  nilai akhir 2023: **28.15 °C**.
- Perubahan: **+4.56 °C**.
- Slope tren: **+0.203 °C/tahun**
  (p = 0,170; R² = 0.092).
- Korelasi peringkat tahun vs suhu: rho = 0,237,
  p = 0,288.

**Interpretasi.** Tren suhu positif
dan tidak signifikan
secara statistik. Variasi antartahun sangat besar, sehingga garis tren tidak
menggambarkan kenaikan suhu yang mulus. Nilai suhu Indonesia juga tidak
konsisten dengan iklim tropis (lihat laporan kualitas data), sehingga tren ini
**tidak boleh ditafsirkan sebagai perubahan iklim Indonesia yang sebenarnya**.

## 6. Pertanyaan 3 — Korelasi CO2 dan Suhu Indonesia

![Scatter CO2 vs suhu](../figures/fig_03_scatter_co2_suhu_indonesia.png)

| uji | statistik | p_value | n | keterangan |
| --- | --- | --- | --- | --- |
| Pearson (CO2 vs suhu) | 0.1757 | 0.4342 | 22 | Korelasi linear |
| Spearman (CO2 vs suhu) | 0.1406 | 0.5325 | 22 | Korelasi peringkat, robust terhadap outlier |
| Regresi linear (slope) | 0.2775 | 0.4342 | 22 | Perubahan suhu (°C) per 1 ton CO2/kapita |
| Regresi linear (R²) | 0.0309 | 0.4342 | 22 | Proporsi variasi suhu yang dijelaskan CO2 |

**Hasil utama.**

- Pearson r = **0,176** (p = 0,434; n = 22).
- R² = **0.031**, artinya CO2 hanya menjelaskan sekitar
  **3.1%** variasi suhu.
- Interval kepercayaan 95% untuk r: **[-0,266, 0,556]**.
- Slope regresi: **+0.278 °C per 1 ton CO2/kapita**.
- Spearman rho = **0,141** (p = 0,532).

**Interpretasi.** Korelasi **lemah dan tidak signifikan** pada alpha 0,05.
Interval kepercayaan mencakup nilai nol, sehingga arah hubungan pun tidak dapat
disimpulkan dengan yakin. Hasil ini konsisten dengan catatan Tugas 1 bahwa
korelasi dataset ini mendekati nol. Analisis sensitivitas menunjukkan hasil
berubah menurut grain: r = -0,091 pada baris mentah, 0,176 pada agregasi mean,
dan 0,064 pada agregasi median. Ketidakstabilan ini menegaskan bahwa dataset
tidak mendukung klaim hubungan yang kuat.

![Heatmap korelasi](../figures/fig_07_heatmap_korelasi.png)

Heatmap memperlihatkan bahwa korelasi suhu dengan variabel lain umumnya lemah;
beberapa pasangan variabel lain memiliki korelasi moderat yang kemungkinan
besar merupakan artefak data acak, bukan hubungan substantif.

## 7. Pertanyaan 4 — Perbandingan dengan India, China, dan USA

![Perbandingan CO2](../figures/fig_04_perbandingan_co2_negara.png)

![Perbandingan suhu](../figures/fig_05_perbandingan_suhu_negara.png)

| negara | region | mean_co2 | mean_temp | co2_2000 | co2_2023 | co2_pct_change | temp_change | rank_co2_mean |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| UK | Eropa | 12.5 | 16.92 | 10.9875 | 14.3 | 30.15 | 7.11 | 1 |
| USA | Amerika Utara | 11.78 | 19.89 | 13.04 | 11.2429 | -13.78 | 0.82 | 2 |
| Brazil | Amerika Selatan | 11.68 | 21.7 | 14.6 | 13.1 | -10.27 | -11.85 | 3 |
| France | Eropa | 11.39 | 19.44 | 14.6 | 11.625 | -20.38 | 3.15 | 4 |
| China | Asia | 11.31 | 20.07 | 6.925 | 9.3333 | 34.78 | -5.1 | 5 |
| Indonesia | Asia | 10.97 | 18.84 | 13.9429 | 12.9 | -7.48 | 4.56 | 6 |
| Japan | Asia | 10.89 | 20.83 | - | 4.8 | - | - | 7 |
| Argentina | Amerika Selatan | 10.88 | 18.27 | 3.9 | 12.2833 | 214.96 | 3.73 | 8 |
| India | Asia | 10.75 | 18.95 | 12.25 | 17.65 | 44.08 | 5.65 | 9 |
| Canada | Amerika Utara | 10.41 | 21.06 | 8.85 | 7.9 | -10.73 | 1.4 | 10 |
| Germany | Eropa | 10.08 | 20.73 | 5.95 | 10.9 | 83.19 | 11.55 | 11 |
| Russia | Eurasia | 9.19 | 20.34 | 9.9 | 11.4 | 15.15 | 19.9 | 12 |
| South Africa | Afrika | 9.01 | 20.5 | 13.9857 | 15 | 7.25 | -6.51 | 13 |
| Mexico | Amerika Utara | 8.86 | 20.25 | 4.4 | 9.75 | 121.59 | 3.1 | 14 |
| Australia | Oseania | 7.69 | 19.85 | 10.4667 | 9.2 | -12.1 | -0.43 | 15 |

**Interpretasi.**

- Rata-rata CO2 Indonesia **10.97 ton/kapita**,
  peringkat **6 dari 15** negara berdasarkan rata-rata CO2.
- China: **11.31**; USA: **11.78**;
  India: **10.75** ton/kapita.
- Perubahan CO2 2000-2023: Indonesia **-7.5%**,
  India **+44.1%**,
  China **+34.8%**,
  USA **-13.8%**.
- Rata-rata suhu Indonesia **18.84 °C**,
  peringkat **13 dari 15**.

Pola perbandingan ini **tidak dapat dipakai untuk menyimpulkan posisi riil
Indonesia di dunia** karena dataset hanya memuat 15 negara dan nilainya
indikatif/sintetis. Perbandingan tetap berguna sebagai latihan membaca tren
dan sebagai pembanding internal dataset.

## 8. Distribusi dan Outlier

![Distribusi variabel](../figures/fig_06_distribusi_variabel.png)

![Boxplot variabel](../figures/fig_08_boxplot_variabel.png)

Distribusi seluruh variabel cukup lebar dan hampir simetris. Boxplot tidak
menampilkan outlier statistik yang mencolok, konsisten dengan profiling
(IQR = 0, |z| > 3 = 0). Namun, rentang nilai suhu dan fluktuasi populasi tetap
tidak wajar secara domain. Outlier statistik yang tidak terdeteksi **bukan**
bukti data berkualitas baik.

## 9. Kelengkapan Panel

![Kelengkapan panel](../figures/fig_09_kelengkapan_panel.png)

![Tahun teramati](../figures/fig_10_tahun_teramati.png)

Panel memiliki 20 sel negara-tahun kosong (5,56%).
Indonesia kehilangan 2013 dan 2017. Negara dengan kelengkapan terendah adalah
Australia dan Japan (masing-masing 21 tahun teramati); negara terlengkap
mencapai 24 tahun. Missing tidak diimputasi pada data analitis.

## 10. Kesimpulan EDA

1. **Tren CO2 Indonesia** dalam dataset ini naik
   secara marginal (+0.030 ton/kapita/tahun) tetapi
   **tidak signifikan** (p = 0,753).
2. **Tren suhu Indonesia** naik
   sangat kecil (+0.203 °C/tahun) dan
   **tidak signifikan** (p = 0,170).
3. **Korelasi CO2-suhu** lemah (r = 0,176) dan tidak signifikan
   (p = 0,434); R² hanya 0.031.
4. **Posisi Indonesia** berada di peringkat 6 dari 15 negara
   berdasarkan rata-rata CO2, tetapi perbandingan ini hanya berlaku internal
   dataset.
5. **Keterbatasan utama:** dataset kemungkinan sintetis, grain mentah tidak
   unik, 20 negara-tahun hilang, dan nilai beberapa variabel tidak masuk akal
   secara domain. Hasil EDA adalah latihan metodologis, bukan bukti empiris
   tentang iklim Indonesia.

## 11. Artefak

- Tabel: `tables/tb_descriptive_processed.csv`, `tables/tb_descriptive_indonesia.csv`,
  `tables/tb_correlation_tests.csv`, `tables/tb_trend_tests.csv`,
  `tables/tb_country_comparison.csv`, `tables/tb_indonesia_yearly_eda.csv`.
- Gambar: `figures/fig_01` s.d. `figures/fig_10`.
- Ringkasan mesin: `tables/eda_summary.json`.
