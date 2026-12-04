# Catatan Cleaning, Integrasi, dan Transformasi — Tugas 2

## 1. Prinsip

- Data mentah **tidak diedit manual**; seluruh perubahan dilakukan oleh
  `src/clean_transform.py`.
- Nilai yang mencurigakan **ditandai**, bukan langsung dihapus.
- Missing pada level panel **dipertahankan** sebagai baris kosong dengan
  penanda `is_observed = False`.
- Agregasi utama memakai **mean** per negara-tahun; **median** disimpan untuk
  analisis sensitivitas.

## 2. Ringkasan Langkah

| langkah | sebelum | sesudah | keterangan |
| --- | --- | --- | --- |
| Normalisasi nama kolom | 10 kolom | 10 kolom snake_case | Pemetaan 1:1, tidak ada kolom hilang |
| Trim label negara dan cast tipe | 1,000 baris | 1,000 baris | country di-strip; year dan 8 variabel numerik di-cast |
| Validasi rentang domain | 1,000 baris | 0 baris ditandai | Nilai di luar rentang wajar ditandai, tidak dihapus |
| Hapus duplikat baris persis | 1,000 baris | 1,000 baris | 0 baris duplikat dihapus |
| Tandai kunci negara-tahun ganda | 1,000 baris | 922 baris bertanda | 340 kunci unik; 660 baris berbagi kunci |
| Agregasi ke grain negara-tahun | 1,000 baris | 340 baris | Mean untuk analisis utama; median disimpan untuk sensitivitas |
| Pembentukan panel lengkap | 340 baris teramati | 360 baris (15 negara x 24 tahun) | 20 baris ditandai tidak teramati |
| Integrasi referensi negara | 15 label negara | 15 baris referensi | Menambah country_full, region, income_group, is_asean, is_comparator |
| Derivasi variabel analitis | 23 kolom dasar panel | 28 kolom | decade, temp_anomaly_c, co2_change_from_2000, temp_change_from_2000, co2_index_2000 |

## 3. Keputusan Cleaning

### 3.1 Duplikasi

Tidak ada duplikat baris persis. Namun, kunci `(country, year)` tidak unik:
terdapat **1,000 baris** untuk **340 kombinasi
negara-tahun**. Sebanyak **922 baris**
berada pada kunci ganda. Baris-baris ini **tidak dihapus** karena bukan
duplikat persis; nilainya berbeda dan tidak ada dasar untuk memilih salah satu.
Mereka diagregasi ke level negara-tahun.

### 3.2 Missing value

- Missing sel pada data mentah: **0**.
- Missing pada level panel: **20 negara-tahun**
  (5,56%), termasuk Indonesia 2013 dan 2017.
- Penanganan: tetap kosong, diberi `is_observed = False` dan `missing_reason`.
- **Tidak ada imputasi** pada data analitis. Imputasi/interpolasi hanya boleh
  dipakai untuk visualisasi dan harus diberi catatan.

### 3.3 Outlier

- Outlier IQR: **0**.
- Outlier z-score (|z| > 3): **0**.
- Nilai di luar rentang validasi: **0**.
- Keputusan: **tidak ada penghapusan outlier**. Alasannya, tidak ada dasar
  domain yang kuat dan data diduga sintetis; menghapus nilai hanya akan
  menyembunyikan masalah.

### 3.4 Inkonsistensi yang dipertahankan

- Populasi berfluktuasi tidak wajar secara demografis.
- Suhu Indonesia dapat turun sampai belasan derajat Celsius.
- Baris dalam satu negara-tahun bervariasi hampir sebesar seluruh dataset.
- Label `UK` dan `USA` memakai singkatan.

Semua ini dicatat sebagai keterbatasan, bukan diperbaiki dengan asumsi yang
tidak dapat dipertanggungjawabkan.

## 4. Integrasi

Tabel referensi negara (`data/processed/country_reference.csv`) menambahkan:

| Atribut | Kegunaan |
|---|---|
| `country_full` | Menyamakan label singkatan (UK/USA) dengan nama panjang |
| `region` | Analisis deskriptif antarregion |
| `income_group` | Konteks pembanding, bukan variabel iklim |
| `is_asean` | Penanda Indonesia sebagai fokus |
| `is_comparator` | Penanda Indonesia, India, China, USA |

Integrasi dilakukan dengan **left join** pada `country`, sehingga tidak ada
baris panel yang hilang atau bertambah.

## 5. Transformasi

| Variabel turunan | Rumus | Tujuan |
|---|---|---|
| `decade` | `(year // 10) * 10` | Agregasi deskriptif per dekade |
| `temp_baseline_2000_2004` | Rata-rata suhu 2000-2004 per negara | Baseline anomali |
| `temp_anomaly_c` | `avg_temperature_c - temp_baseline_2000_2004` | Perubahan relatif |
| `co2_change_from_2000` | `co2 - co2_2000` | Perubahan absolut |
| `temp_change_from_2000` | `temp - temp_2000` | Perubahan absolut |
| `co2_index_2000` | `co2 / co2_2000 * 100` | Indeks 2000=100 |
| `n_records` | Jumlah baris mentah per negara-tahun | Transparansi agregasi |
| `is_observed` | `n_records > 0` | Penanda missing panel |

## 6. Sensitivitas Agregasi

| level | n | r_pearson | p_value |
| --- | --- | --- | --- |
| Baris mentah Indonesia | 75 | -0.0907 | 0.439 |
| Agregasi mean negara-tahun | 22 | 0.1757 | 0.4342 |
| Agregasi median negara-tahun | 22 | 0.0642 | 0.7764 |

Korelasi Indonesia berubah dari **-0.091** (baris mentah) menjadi
**0.176** (mean) dan **0.064** (median). Perbedaan ini
menunjukkan bahwa hasil korelasi **tidak stabil terhadap pilihan grain dan
agregasi**. Karena itu, laporan tidak boleh menyimpulkan hubungan yang kuat
hanya dari salah satu angka.

## 7. Output Data

| Berkas | Grain | Baris | Keterangan |
|---|---|---|---|
| `data/raw/climate_change_dataset.csv` | rekaman mentah | 1.000 | Tidak diubah |
| `data/processed/climate_change_records_clean.csv` | rekaman baris-level | 1,000 | Nama kolom dan tipe sudah distandarkan |
| `data/processed/climate_change_country_year.csv` | negara-tahun | 360 | Panel lengkap, siap EDA |
| `data/processed/indonesia_yearly.csv` | negara-tahun | 24 | Subset Indonesia |
| `data/processed/country_reference.csv` | negara | 15 | Tabel referensi integrasi |

## 8. Kamus Data

Kamus data lengkap tersedia di `docs/data_dictionary.md` dan
`tables/data_dictionary.csv`. Ringkasannya:

| nama_kolom | tipe | satuan | peran | missing | deskripsi |
| --- | --- | --- | --- | --- | --- |
| record_id | integer | - | identifikator | Tidak ada | Nomor unik rekaman baris-level setelah cleaning |
| country | string | - | kunci komposit | Tidak ada | Nama negara (15 kategori, termasuk UK dan USA) |
| country_full | string | - | atribut referensi | Tidak ada | Nama panjang negara hasil integrasi label |
| year | integer | tahun | kunci komposit | Tidak ada | Tahun observasi, 2000-2023 |
| decade | integer | dekade | turunan | Tidak ada | Dekade tahun (2000, 2010, 2020) untuk agregasi deskriptif |
| region | string | - | atribut referensi | Tidak ada | Benua/region negara dari tabel referensi |
| income_group | string | - | atribut referensi | Tidak ada | Kelompok pendapatan negara (konteks, bukan variabel iklim) |
| is_asean | boolean | - | turunan | Tidak ada | Penanda negara ASEAN (hanya Indonesia pada dataset ini) |
| is_comparator | boolean | - | turunan | Tidak ada | Penanda negara pembanding: Indonesia, India, China, USA |
| is_observed | boolean | - | penanda kualitas | Tidak ada | True jika kombinasi negara-tahun ada di data mentah |
| n_records | integer | baris | penanda kualitas | 0 untuk negara-tahun yang tidak tersedia | Jumlah rekaman mentah yang diagregasi pada negara-tahun |
| missing_reason | string | - | penanda kualitas | String kosong bila teramati | Alasan nilai panel kosong |
| avg_temperature_c | float | °C | target eksploratif | 20 negara-tahun (5,56%) | Suhu rata-rata tahunan negara (rata-rata rekaman mentah) |
| co2_emissions_tons_per_capita | float | ton CO2/kapita/tahun | prediktor utama | 20 negara-tahun (5,56%) | Emisi CO2 per kapita (rata-rata rekaman mentah) |
| sea_level_rise_mm | float | mm | fitur | 20 negara-tahun (5,56%) | Kenaikan permukaan laut |
| rainfall_mm | float | mm/tahun | fitur | 20 negara-tahun (5,56%) | Curah hujan tahunan |
| population | float | jiwa | fitur/konteks | 20 negara-tahun (5,56%) | Populasi negara |
| renewable_energy_pct | float | % | fitur | 20 negara-tahun (5,56%) | Pangsa energi terbarukan |
| extreme_weather_events | float | kejadian/tahun | fitur | 20 negara-tahun (5,56%) | Jumlah kejadian cuaca ekstrem |
| forest_area_pct | float | % | fitur | 20 negara-tahun (5,56%) | Persentase luas hutan |
| avg_temperature_c_median | float | °C | turunan | 20 negara-tahun (5,56%) | Median suhu pada rekaman mentah per negara-tahun (sensitivitas) |
| co2_emissions_tons_per_capita_median | float | ton CO2/kapita/tahun | turunan | 20 negara-tahun (5,56%) | Median CO2 per kapita per negara-tahun (sensitivitas) |
| temp_baseline_2000_2004 | float | °C | turunan | Tidak ada (fallback rata-rata periode) | Rata-rata suhu negara 2000-2004 sebagai baseline anomali |
| temp_anomaly_c | float | °C | turunan | Mengikuti missing suhu | Selisih suhu terhadap baseline 2000-2004 |
| co2_2000 | float | ton CO2/kapita | turunan | Japan 2000 (tidak tersedia) | Nilai CO2 per kapita tahun 2000 per negara |
| temp_2000 | float | °C | turunan | Japan 2000 (tidak tersedia) | Nilai suhu tahun 2000 per negara |
| co2_change_from_2000 | float | ton CO2/kapita | turunan | Mengikuti missing CO2/2000 | Perubahan CO2 per kapita terhadap tahun 2000 |
| temp_change_from_2000 | float | °C | turunan | Mengikuti missing suhu/2000 | Perubahan suhu terhadap tahun 2000 |
| co2_index_2000 | float | indeks (2000=100) | turunan | Mengikuti missing CO2/2000 | Indeks CO2 per kapita dengan tahun 2000 sebagai basis |
