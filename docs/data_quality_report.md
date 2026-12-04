# Laporan Kualitas Data — Tugas 2

**Dataset:** Climate Change Dataset - Dataset of Temperature, Emissions, and Environmental Trends (2000-2024)
**Sumber:** https://www.kaggle.com/datasets/bhadramohit/climatechange-dataset
**Tanggal akses:** 2026-12-04
**Berkas mentah:** `data/raw/climate_change_dataset.csv`
**SHA-256:** `32e1c4fb71964d68add91c1c5cfe855f0c6b275f8573c87c9e124d0d00a10cf2`

## 1. Ringkasan Eksekutif

Dataset terdiri atas **1,000 baris dan 10 kolom**, mencakup
**15 negara** dan **2000–2023**.
Secara struktural tidak ditemukan sel kosong, duplikat baris persis, maupun
outlier statistik dengan metode IQR/z-score. Namun, terdapat temuan penting
yang memengaruhi analisis:

1. **Grain data tidak unik per negara-tahun.** Hanya terdapat
   **340 kombinasi negara-tahun unik** dari
   **360** yang diharapkan. Artinya ada
   **660 baris** yang berbagi kunci negara-tahun yang
   sama (1–8 rekaman per kunci).
2. **Sebanyak 20 kombinasi negara-tahun tidak tersedia**
   (5.56%),
   termasuk Indonesia pada 2013 dan 2017.
3. **Variabilitas di dalam satu kunci sangat besar.** Rata-rata simpangan baku
   suhu di dalam satu negara-tahun mencapai
   **7.78 °C**, hampir sebanding dengan simpangan baku seluruh data.
   Ini menunjukkan baris dengan kunci yang sama bukan pengukuran berulang yang
   konsisten, melainkan kemungkinan besar **data sintetis/acak**.
4. **Tidak ada outlier statistik**, tetapi ada **inkonsistensi logis**:
   populasi berfluktuasi tidak wajar (hingga
   **2373.3%** dari tahun sebelumnya
   untuk Mexico pada
   2021), dan suhu negara tropis dapat
   turun sampai belasan derajat Celsius.
5. **Label negara tidak sepenuhnya baku**: `UK` dan `USA` memakai singkatan,
   sedangkan negara lain memakai nama penuh.

Kesimpulan: dataset **layak dipakai untuk latihan pipeline dan EDA**, tetapi
**tidak layak** untuk klaim empiris tentang iklim Indonesia. Semua interpretasi
harus disertai keterbatasan ini.

## 2. Struktur dan Tipe Data

| kolom | tipe_pandas | non_null | null | null_pct | unique | contoh_nilai |
| --- | --- | --- | --- | --- | --- | --- |
| Year | int64 | 1,000 | 0 | 0 | 24 | 2006; 2019; 2014 |
| Country | str | 1,000 | 0 | 0 | 15 | UK; USA; France |
| Avg Temperature (°C) | float64 | 1,000 | 0 | 0 | 292 | 8.9; 31.0; 33.9 |
| CO2 Emissions (Tons/Capita) | float64 | 1,000 | 0 | 0 | 194 | 9.3; 4.8; 2.8 |
| Sea Level Rise (mm) | float64 | 1,000 | 0 | 0 | 41 | 3.1; 4.2; 2.2 |
| Rainfall (mm) | int64 | 1,000 | 0 | 0 | 799 | 1441; 2407; 1241 |
| Population | int64 | 1,000 | 0 | 0 | 1,000 | 530911230; 107364344; 441101758 |
| Renewable Energy (%) | float64 | 1,000 | 0 | 0 | 407 | 20.4; 49.2; 33.3 |
| Extreme Weather Events | int64 | 1,000 | 0 | 0 | 15 | 14; 8; 9 |
| Forest Area (%) | float64 | 1,000 | 0 | 0 | 473 | 59.8; 31.0; 35.5 |

**Catatan skema.** Nama kolom asli memuat spasi, tanda kurung, dan satuan.
Oleh karena itu, tahap cleaning menormalkannya menjadi `snake_case`
(misalnya `Avg Temperature (°C)` menjadi `avg_temperature_c`). Tidak ada
perubahan skema antarsnapshot karena hanya tersedia satu berkas; yang ada
adalah **perubahan skema yang direncanakan** pada tahap transformasi.

## 3. Kelengkapan (Missing Values)

| kolom | jumlah_missing | persen_missing | status |
| --- | --- | --- | --- |
| year | 0 | 0 | Lengkap |
| country | 0 | 0 | Lengkap |
| avg_temperature_c | 0 | 0 | Lengkap |
| co2_emissions_tons_per_capita | 0 | 0 | Lengkap |
| sea_level_rise_mm | 0 | 0 | Lengkap |
| rainfall_mm | 0 | 0 | Lengkap |
| population | 0 | 0 | Lengkap |
| renewable_energy_pct | 0 | 0 | Lengkap |
| extreme_weather_events | 0 | 0 | Lengkap |
| forest_area_pct | 0 | 0 | Lengkap |

Secara sel, **tidak ada missing value**. Namun, kelengkapan pada level
**kombinasi negara-tahun** berbeda: 20 kombinasi tidak muncul.
Daftar lengkapnya:

| negara | tahun |
| --- | --- |
| Argentina | 2011 |
| Argentina | 2017 |
| Australia | 2007 |
| Australia | 2009 |
| Australia | 2013 |
| Canada | 2011 |
| China | 2002 |
| China | 2005 |
| China | 2009 |
| Germany | 2020 |
| India | 2010 |
| Indonesia | 2013 |
| Indonesia | 2017 |
| Japan | 2000 |
| Japan | 2013 |
| South Africa | 2005 |
| UK | 2008 |
| UK | 2013 |
| USA | 2010 |
| USA | 2017 |

Missing pada level panel ini harus ditangani secara eksplisit. Pipeline
mempertahankannya sebagai baris kosong bertanda `is_observed = False` agar
pembaca tahu bahwa nilainya memang tidak tersedia, bukan nol.

## 4. Duplikasi dan Grain Data

| metrik | nilai |
| --- | --- |
| Duplikat baris persis | 0 |
| Kombinasi negara-tahun unik | 340 |
| Kombinasi negara-tahun diharapkan | 360 |
| Kombinasi negara-tahun hilang | 20 |
| Baris dengan kunci negara-tahun ganda | 660 |
| Kunci dengan lebih dari satu rekaman | 262 |
| Rekaman terbanyak pada satu kunci | 8 |
| Rata-rata rekaman per kunci | 2.94 |

Distribusi jumlah rekaman per kunci:

| jumlah_rekaman_per_kunci | jumlah_kunci | jumlah_baris |
| --- | --- | --- |
| 1 | 78 | 78 |
| 2 | 82 | 164 |
| 3 | 72 | 216 |
| 4 | 45 | 180 |
| 5 | 35 | 175 |
| 6 | 13 | 78 |
| 7 | 11 | 77 |
| 8 | 4 | 32 |

**Implikasi.** Kunci alami dataset mentah adalah **(country, year)**, tetapi
kunci tersebut **tidak unik**. Sebelum analisis, data harus diagregasi ke
level negara-tahun. Pipeline menggunakan **rata-rata** nilai numerik per
negara-tahun dan menyimpan `n_records` sebagai penanda berapa banyak baris
mentah yang diagregasi. Rata-rata dipilih karena tidak ada informasi bobot
atau urutan pengukuran; median dapat menjadi alternatif sensitivitas.

## 5. Outlier

| variabel | q1 | q3 | iqr | batas_bawah | batas_atas | outlier_iqr | outlier_z3 | min | max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| avg_temperature_c | 12.175 | 27.225 | 15.05 | -10.4 | 49.8 | 0 | 0 | 5 | 34.9 |
| co2_emissions_tons_per_capita | 5.575 | 15.4 | 9.825 | -9.1625 | 30.1375 | 0 | 0 | 0.5 | 20 |
| sea_level_rise_mm | 2 | 4 | 2 | -1 | 7 | 0 | 0 | 1 | 5 |
| rainfall_mm | 1,098.75 | 2,362.50 | 1,263.75 | -796.875 | 4,258.12 | 0 | 0 | 501 | 2,999.00 |
| population | 343,624,166.00 | 1,073,868,037.25 | 730,243,871.25 | -751,741,640.88 | 2,169,233,844.12 | 0 | 0 | 3,660,891.00 | 1,397,016,073.00 |
| renewable_energy_pct | 16.1 | 38.925 | 22.825 | -18.1375 | 73.1625 | 0 | 0 | 5.1 | 50 |
| extreme_weather_events | 3 | 11 | 8 | -9 | 23 | 0 | 0 | 0 | 14 |
| forest_area_pct | 25.6 | 55.8 | 30.2 | -19.7 | 101.1 | 0 | 0 | 10.1 | 70 |

Dengan aturan **1,5 x IQR** dan **|z| > 3**, tidak ada observasi yang
teridentifikasi sebagai outlier statistik. Rentang nilai mentah juga berada
di dalam batas validasi yang wajar:

| variabel | batas_valid_min | batas_valid_max | observasi_min | observasi_max | nilai_di_luar_rentang | status |
| --- | --- | --- | --- | --- | --- | --- |
| avg_temperature_c | -50 | 60 | 5 | 34.9 | 0 | OK |
| co2_emissions_tons_per_capita | 0 | 100 | 0.5 | 20 | 0 | OK |
| sea_level_rise_mm | -500 | 500 | 1 | 5 | 0 | OK |
| rainfall_mm | 0 | 20,000.00 | 501 | 2,999.00 | 0 | OK |
| population | 1 | 2,000,000,000.00 | 3,660,891.00 | 1,397,016,073.00 | 0 | OK |
| renewable_energy_pct | 0 | 100 | 5.1 | 50 | 0 | OK |
| extreme_weather_events | 0 | 1,000.00 | 0 | 14 | 0 | OK |
| forest_area_pct | 0 | 100 | 10.1 | 70 | 0 | OK |

Meskipun demikian, **tidak adanya outlier statistik bukan berarti data bersih**.
Pada data sintetis, nilai ekstrem dapat tersebar sehingga tidak terdeteksi IQR,
tetapi tetap tidak masuk akal secara domain (lihat Bagian 7).

## 6. Distribusi

| variabel | n | mean | std | min | q1 | median | q3 | max | skew | kurtosis |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| avg_temperature_c | 1,000.00 | 19.8831 | 8.5429 | 5 | 12.175 | 20.1 | 27.225 | 34.9 | 0.0033 | -1.1743 |
| co2_emissions_tons_per_capita | 1,000.00 | 10.4258 | 5.6147 | 0.5 | 5.575 | 10.7 | 15.4 | 20 | -0.0775 | -1.1679 |
| sea_level_rise_mm | 1,000.00 | 3.0096 | 1.1461 | 1 | 2 | 3 | 4 | 5 | -0.0249 | -1.192 |
| rainfall_mm | 1,000.00 | 1,738.76 | 708.9766 | 501 | 1,098.75 | 1,726.00 | 2,362.50 | 2,999.00 | 0.0166 | -1.2077 |
| population | 1,000.00 | 705,383,046.61 | 409,390,996.88 | 3,660,891.00 | 343,624,166.00 | 713,116,635.50 | 1,073,868,037.25 | 1,397,016,073.00 | -0.0201 | -1.2247 |
| renewable_energy_pct | 1,000.00 | 27.3005 | 12.9708 | 5.1 | 16.1 | 27.15 | 38.925 | 50 | 0.0335 | -1.1939 |
| extreme_weather_events | 1,000.00 | 7.291 | 4.4227 | 0 | 3 | 8 | 11 | 14 | -0.1111 | -1.2223 |
| forest_area_pct | 1,000.00 | 40.572 | 17.399 | 10.1 | 25.6 | 41.15 | 55.8 | 70 | -0.0649 | -1.2327 |

Distribusi setiap variabel cukup lebar dan hampir simetris. Variabel
`population` memiliki skala jutaan hingga miliaran sehingga perlu dibaca
terpisah dan tidak boleh dibandingkan langsung dengan variabel lain tanpa
standardisasi. Visualisasi distribusi (histogram dan boxplot) disajikan pada
laporan EDA (`figures/fig_06_distribusi_variabel.png` dan
`figures/fig_08_boxplot_variabel.png`).

## 7. Inkonsistensi dan Validasi Domain

### 7.1 Variabilitas di dalam kunci negara-tahun

| variabel | std_keseluruhan | rata_rata_std_dalam_kunci | std_maks_dalam_kunci | rasio_terhadap_std_keseluruhan |
| --- | --- | --- | --- | --- |
| avg_temperature_c | 8.5429 | 7.7847 | 19.7283 | 0.9112 |
| co2_emissions_tons_per_capita | 5.6147 | 4.941 | 12.8693 | 0.88 |
| sea_level_rise_mm | 1.1461 | 1.0389 | 2.4749 | 0.9065 |
| rainfall_mm | 708.9766 | 639.0774 | 1,683.62 | 0.9014 |
| population | 409,390,996.88 | 366,675,367.98 | 850,187,786.34 | 0.8957 |
| renewable_energy_pct | 12.9708 | 11.5247 | 29.9813 | 0.8885 |
| extreme_weather_events | 4.4227 | 3.984 | 9.8995 | 0.9008 |
| forest_area_pct | 17.399 | 15.7378 | 39.1737 | 0.9045 |

Rasio rata-rata simpangan baku dalam kunci terhadap simpangan baku
keseluruhan mendekati 1 untuk hampir semua variabel. Artinya, variasi antar
baris dalam negara-tahun yang sama **hampir sama besarnya** dengan variasi
seluruh dataset. Ini adalah indikasi kuat bahwa baris-baris tersebut bukan
pengukuran berulang dari fenomena yang sama, melainkan **sampel acak**.

### 7.2 Fluktuasi populasi yang tidak wajar

| negara | perubahan_populasi_maks_pct | tahun |
| --- | --- | --- |
| Mexico | 2,373.35 | 2021 |
| India | 2,258.55 | 2007 |
| UK | 1,932.95 | 2021 |
| Canada | 722.22 | 2012 |
| South Africa | 721.78 | 2019 |

Perubahan populasi tahunan di dunia nyata biasanya hanya beberapa persen.
Lonjakan puluhan hingga ratusan persen dalam satu tahun, lalu turun kembali,
menunjukkan nilai populasi tidak konsisten secara demografis.

### 7.3 Rentang suhu per negara

| negara | suhu_min | suhu_max | co2_rata_rata | region |
| --- | --- | --- | --- | --- |
| Argentina | 5.7 | 34.7 | 10.4478 | Amerika Selatan |
| Australia | 5.4 | 34.5 | 8.9 | Oseania |
| Brazil | 5 | 34.9 | 10.8388 | Amerika Selatan |
| Canada | 5.5 | 34.2 | 10.1134 | Amerika Utara |
| China | 5.4 | 34.8 | 10.8358 | Asia |
| France | 5.1 | 34.8 | 10.9667 | Eropa |
| Germany | 5.1 | 34.7 | 9.8803 | Eropa |
| India | 5.3 | 34.9 | 10.6943 | Asia |
| Indonesia | 5.5 | 34.4 | 11.0213 | Asia |
| Japan | 5.7 | 34.5 | 10.9603 | Asia |
| Mexico | 5.1 | 34.5 | 9.3473 | Amerika Utara |
| Russia | 5.3 | 34.2 | 8.9676 | Eurasia |
| South Africa | 5 | 34.8 | 9.6178 | Afrika |
| UK | 5 | 33.5 | 12.6508 | Eropa |
| USA | 5.5 | 34.6 | 10.8822 | Amerika Utara |

Indonesia sebagai negara tropis memiliki suhu minimum yang sangat rendah
(hingga belasan derajat Celsius) dan rentang suhu yang lebar. Nilai ini tidak
konsisten dengan iklim tropis Indonesia dan memperkuat dugaan data sintetis.

### 7.4 Label dan kategori

- Jumlah label negara: **15**.
- Label dengan masalah spasi: **tidak ada**.
- Singkatan tidak baku: **UK, USA**.
- Tahun di luar 2000–2023: **0**.

Label `UK` dan `USA` dipertahankan pada data mentah, lalu dipetakan ke nama
panjang pada tabel referensi integrasi agar konsisten dengan negara lain.

## 8. Perubahan Skema

Dataset hanya tersedia sebagai satu snapshot, sehingga **tidak ada perubahan
skema historis** yang dapat dideteksi. Pemeriksaan yang dilakukan:

| Pemeriksaan | Hasil |
|---|---|
| Jumlah kolom sesuai Data Card Tugas 1 | Ya, 10 kolom |
| Kolom bertipe numerik sesuai deskripsi | Ya, 8 kolom numerik + tahun + negara |
| Rentang tahun sesuai Data Card | Ya, 2000–2023 (bukan 2000–2024) |
| Nama kolom konsisten | Ya, tetapi memuat spasi/satuan dan perlu normalisasi |
| Tipe data berubah antarbaris | Tidak |

## 9. Dampak terhadap Analisis

1. **Agregasi wajib** sebelum analisis tren/korelasi karena kunci tidak unik.
2. **Missing 20 negara-tahun** harus dilaporkan; interpolasi hanya boleh untuk
   visualisasi, bukan untuk uji statistik.
3. **Korelasi sensitif terhadap grain**: korelasi level baris mentah Indonesia
   adalah **-0,091**, sedangkan setelah agregasi negara-tahun menjadi
   **0,176**. Perbedaan ini harus dijelaskan, bukan dipilih yang paling cocok.
4. **Klaim kausal tidak boleh dibuat.** Dataset kemungkinan sintetis dan tidak
   merepresentasikan iklim Indonesia sebenarnya.
5. **Outlier tidak dihapus** karena tidak ada dasar domain yang kuat dan
   penghapusan akan mengurangi transparansi. Nilai tetap disimpan dan diberi
   catatan.

## 10. Rekomendasi

- Gunakan level analisis **negara-tahun** (panel) untuk EDA.
- Laporkan `n_records` dan status `is_observed` pada setiap baris panel.
- Sertakan analisis sensitivitas agregasi (mean vs median) bila diperlukan.
- Jangan mengklaim dataset sebagai data resmi BMKG/NOAA.
- Perbarui Data Card Tugas 1: periode data adalah **2000–2023**, jumlah baris
  **1.000**, dan terdapat **20 kombinasi negara-tahun yang hilang**.
