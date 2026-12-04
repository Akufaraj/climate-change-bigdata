# Kamus Data — Tugas 2

**Dataset:** Climate Change Dataset - Dataset of Temperature, Emissions, and Environmental Trends (2000-2024)
**Grain data mentah:** satu baris = satu rekaman; kunci `(country, year)` tidak unik.
**Grain data olahan:** satu baris = satu kombinasi `(country, year)` pada panel 15 negara x 24 tahun.
**Kunci:** `country` + `year`.
**Target eksploratif:** `avg_temperature_c`.
**Missing:** data mentah 0 sel kosong; panel memiliki 20 negara-tahun tidak teramati (5,56%).

| nama_kolom | nama_asli | tipe | satuan | deskripsi | peran | grain | missing |
| --- | --- | --- | --- | --- | --- | --- | --- |
| record_id | - | integer | - | Nomor unik rekaman baris-level setelah cleaning | identifikator | 1 baris = 1 rekaman mentah; kunci (country, year) tidak unik | Tidak ada |
| country | Country | string | - | Nama negara (15 kategori, termasuk UK dan USA) | kunci komposit | keduanya | Tidak ada |
| country_full | - | string | - | Nama panjang negara hasil integrasi label | atribut referensi | 1 baris = 1 negara-tahun (panel lengkap) | Tidak ada |
| year | Year | integer | tahun | Tahun observasi, 2000-2023 | kunci komposit | keduanya | Tidak ada |
| decade | - | integer | dekade | Dekade tahun (2000, 2010, 2020) untuk agregasi deskriptif | turunan | 1 baris = 1 negara-tahun (panel lengkap) | Tidak ada |
| region | - | string | - | Benua/region negara dari tabel referensi | atribut referensi | 1 baris = 1 negara-tahun (panel lengkap) | Tidak ada |
| income_group | - | string | - | Kelompok pendapatan negara (konteks, bukan variabel iklim) | atribut referensi | 1 baris = 1 negara-tahun (panel lengkap) | Tidak ada |
| is_asean | - | boolean | - | Penanda negara ASEAN (hanya Indonesia pada dataset ini) | turunan | 1 baris = 1 negara-tahun (panel lengkap) | Tidak ada |
| is_comparator | - | boolean | - | Penanda negara pembanding: Indonesia, India, China, USA | turunan | 1 baris = 1 negara-tahun (panel lengkap) | Tidak ada |
| is_observed | - | boolean | - | True jika kombinasi negara-tahun ada di data mentah | penanda kualitas | 1 baris = 1 negara-tahun (panel lengkap) | Tidak ada |
| n_records | - | integer | baris | Jumlah rekaman mentah yang diagregasi pada negara-tahun | penanda kualitas | 1 baris = 1 negara-tahun (panel lengkap) | 0 untuk negara-tahun yang tidak tersedia |
| missing_reason | - | string | - | Alasan nilai panel kosong | penanda kualitas | 1 baris = 1 negara-tahun (panel lengkap) | String kosong bila teramati |
| avg_temperature_c | Avg Temperature (°C) | float | °C | Suhu rata-rata tahunan negara (rata-rata rekaman mentah) | target eksploratif | 1 baris = 1 negara-tahun (panel lengkap) | 20 negara-tahun (5,56%) |
| co2_emissions_tons_per_capita | CO2 Emissions (Tons/Capita) | float | ton CO2/kapita/tahun | Emisi CO2 per kapita (rata-rata rekaman mentah) | prediktor utama | 1 baris = 1 negara-tahun (panel lengkap) | 20 negara-tahun (5,56%) |
| sea_level_rise_mm | Sea Level Rise (mm) | float | mm | Kenaikan permukaan laut | fitur | 1 baris = 1 negara-tahun (panel lengkap) | 20 negara-tahun (5,56%) |
| rainfall_mm | Rainfall (mm) | float | mm/tahun | Curah hujan tahunan | fitur | 1 baris = 1 negara-tahun (panel lengkap) | 20 negara-tahun (5,56%) |
| population | Population | float | jiwa | Populasi negara | fitur/konteks | 1 baris = 1 negara-tahun (panel lengkap) | 20 negara-tahun (5,56%) |
| renewable_energy_pct | Renewable Energy (%) | float | % | Pangsa energi terbarukan | fitur | 1 baris = 1 negara-tahun (panel lengkap) | 20 negara-tahun (5,56%) |
| extreme_weather_events | Extreme Weather Events | float | kejadian/tahun | Jumlah kejadian cuaca ekstrem | fitur | 1 baris = 1 negara-tahun (panel lengkap) | 20 negara-tahun (5,56%) |
| forest_area_pct | Forest Area (%) | float | % | Persentase luas hutan | fitur | 1 baris = 1 negara-tahun (panel lengkap) | 20 negara-tahun (5,56%) |
| avg_temperature_c_median | - | float | °C | Median suhu pada rekaman mentah per negara-tahun (sensitivitas) | turunan | 1 baris = 1 negara-tahun (panel lengkap) | 20 negara-tahun (5,56%) |
| co2_emissions_tons_per_capita_median | - | float | ton CO2/kapita/tahun | Median CO2 per kapita per negara-tahun (sensitivitas) | turunan | 1 baris = 1 negara-tahun (panel lengkap) | 20 negara-tahun (5,56%) |
| temp_baseline_2000_2004 | - | float | °C | Rata-rata suhu negara 2000-2004 sebagai baseline anomali | turunan | 1 baris = 1 negara-tahun (panel lengkap) | Tidak ada (fallback rata-rata periode) |
| temp_anomaly_c | - | float | °C | Selisih suhu terhadap baseline 2000-2004 | turunan | 1 baris = 1 negara-tahun (panel lengkap) | Mengikuti missing suhu |
| co2_2000 | - | float | ton CO2/kapita | Nilai CO2 per kapita tahun 2000 per negara | turunan | 1 baris = 1 negara-tahun (panel lengkap) | Japan 2000 (tidak tersedia) |
| temp_2000 | - | float | °C | Nilai suhu tahun 2000 per negara | turunan | 1 baris = 1 negara-tahun (panel lengkap) | Japan 2000 (tidak tersedia) |
| co2_change_from_2000 | - | float | ton CO2/kapita | Perubahan CO2 per kapita terhadap tahun 2000 | turunan | 1 baris = 1 negara-tahun (panel lengkap) | Mengikuti missing CO2/2000 |
| temp_change_from_2000 | - | float | °C | Perubahan suhu terhadap tahun 2000 | turunan | 1 baris = 1 negara-tahun (panel lengkap) | Mengikuti missing suhu/2000 |
| co2_index_2000 | - | float | indeks (2000=100) | Indeks CO2 per kapita dengan tahun 2000 sebagai basis | turunan | 1 baris = 1 negara-tahun (panel lengkap) | Mengikuti missing CO2/2000 |

## Catatan Satuan dan Kategori

- `country`: 15 kategori: Argentina, Australia, Brazil, Canada, China, France, Germany, India, Indonesia, Japan, Mexico, Russia, South Africa, UK, USA.
- `region`: Afrika, Amerika Selatan, Amerika Utara, Asia, Eropa, Eurasia, Oseania.
- `income_group`: High, Lower-middle, Upper-middle.
- `avg_temperature_c` dalam derajat Celsius; `co2_emissions_tons_per_capita`
  dalam ton CO2 per kapita per tahun; `sea_level_rise_mm` dalam milimeter;
  `rainfall_mm` dalam milimeter per tahun; `population` dalam jiwa;
  `renewable_energy_pct` dan `forest_area_pct` dalam persen;
  `extreme_weather_events` dalam jumlah kejadian per tahun.
