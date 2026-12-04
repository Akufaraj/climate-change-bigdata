# Draf Bagian Artikel: Data dan Persiapan Data

## 8.1 Sumber dan Akuisisi Data

Penelitian ini menggunakan dataset sekunder *Climate Change Dataset — Dataset of Temperature, Emissions, and Environmental Trends (2000–2024)* yang dipublikasikan oleh Bhadra Mohit melalui platform Kaggle. Dataset berisi 1.000 baris dan 10 kolom, mencakup 15 negara dengan rentang tahun 2000–2023. Meskipun judul dataset mencantumkan tahun 2024, seluruh observasi yang tersedia berakhir pada 2023. Dataset dilisensikan dengan *Community Data License Agreement* dan digunakan semata-mata untuk keperluan akademik.

Akuisisi dilakukan pada 4 Desember 2026 dengan mode unduhan berkas penuh, tanpa filter, tanpa sampling, dan tanpa perubahan isi. Berkas mentah disimpan di `data/raw/climate_change_dataset.csv` dan tidak diedit secara manual. Karena API Kaggle memerlukan autentikasi, berkas diambil dari mirror publik yang memuat dataset dengan karakteristik identik; integritas berkas diverifikasi melalui checksum SHA-256 `32e1c4fb71964d68add91c1c5cfe855f0c6b275f8573c87c9e124d0d00a10cf2`. Seluruh parameter akuisisi, tanggal akses, ukuran berkas, dan checksum dicatat pada `data/raw/acquisition_metadata.json` serta `docs/acquisition_log.md`.

Dari perspektif etika, dataset tidak memuat informasi pribadi karena seluruh baris merupakan agregat negara-tahun. Keterbatasan representativitas tetap perlu dinyatakan: hanya 15 negara yang tercakup, bukan populasi global, dan tidak ada informasi metodologi pengukuran yang memadai. Oleh karena itu, dataset tidak boleh diklaim sebagai data resmi BMKG, NOAA, atau lembaga meteorologi lainnya.

## 8.2 Karakteristik Data dan Kamus Data

Unit analisis penelitian adalah **negara-tahun**. Pada data mentah, satu baris merepresentasikan satu rekaman, tetapi kunci `(country, year)` tidak unik karena satu negara-tahun dapat memiliki beberapa baris. Setelah agregasi, data olahan memiliki grain satu baris per kombinasi negara-tahun. Kunci komposit terdiri atas `country` dan `year`, sedangkan target eksploratif adalah `avg_temperature_c` (suhu rata-rata tahunan dalam derajat Celsius).

Sepuluh variabel asli mencakup tahun, negara, suhu rata-rata, emisi CO2 per kapita, kenaikan muka laut, curah hujan, populasi, pangsa energi terbarukan, jumlah kejadian cuaca ekstrem, dan persentase luas hutan. Delapan variabel bersifat numerik, sedangkan tahun dan negara berperan sebagai kunci. Kamus data lengkap tersedia pada `docs/data_dictionary.md` dan `tables/data_dictionary.csv`; ringkasan variabel utama disajikan pada Tabel 1.

**Tabel 1. Ringkasan kamus data.**

| Variabel | Tipe | Satuan | Peran | Missing pada panel |
|---|---|---|---|---|
| `country` | string | – | Kunci komposit | 0 |
| `year` | integer | tahun | Kunci komposit | 0 |
| `avg_temperature_c` | float | °C | Target eksploratif | 20 (5,56%) |
| `co2_emissions_tons_per_capita` | float | ton CO2/kapita/tahun | Prediktor utama | 20 (5,56%) |
| `sea_level_rise_mm` | float | mm | Fitur | 20 (5,56%) |
| `rainfall_mm` | float | mm/tahun | Fitur | 20 (5,56%) |
| `population` | float | jiwa | Fitur/konteks | 20 (5,56%) |
| `renewable_energy_pct` | float | % | Fitur | 20 (5,56%) |
| `extreme_weather_events` | float | kejadian/tahun | Fitur | 20 (5,56%) |
| `forest_area_pct` | float | % | Fitur | 20 (5,56%) |

Dataset mentah tidak memiliki sel kosong, tetapi pada level panel terdapat 20 kombinasi negara-tahun yang tidak tersedia (5,56%). Indonesia tidak memiliki data untuk tahun 2013 dan 2017. Missing ini dipertahankan sebagai baris kosong dengan penanda `is_observed = False`, bukan diimputasi, agar transparansi analisis terjaga.

## 8.3 Kualitas Data

### 8.3.1 Kelengkapan dan Duplikasi

Pemeriksaan menunjukkan tidak ada duplikat baris persis dan tidak ada sel kosong pada data mentah. Namun, terdapat masalah **grain** yang lebih mendasar: dari 360 kombinasi negara-tahun yang diharapkan (15 negara × 24 tahun), hanya 340 yang muncul. Sebanyak 660 baris berbagi kunci negara-tahun dengan baris lain, dengan jumlah rekaman per kunci berkisar 1–8 (rata-rata 2,94). Karena baris-baris tersebut bukan duplikat persis dan tidak ada informasi urutan atau bobot pengukuran, data diagregasi ke level negara-tahun menggunakan rata-rata; median disimpan sebagai pembanding sensitivitas.

Variabilitas di dalam satu kunci sangat besar. Rata-rata simpangan baku suhu di dalam satu negara-tahun mencapai 7,78 °C, hampir sebanding dengan simpangan baku seluruh dataset. Hal ini menunjukkan bahwa baris dengan kunci yang sama bukan pengukuran berulang yang konsisten, melainkan kemungkinan besar sampel acak. Temuan ini menjadi indikasi awal bahwa dataset bersifat sintetis atau disimulasikan untuk latihan.

### 8.3.2 Outlier dan Inkonsistensi

Dengan aturan 1,5 × IQR maupun ambang |z| > 3, tidak ditemukan outlier statistik. Seluruh nilai juga berada di dalam rentang validasi yang wajar secara numerik. Meskipun demikian, tidak adanya outlier statistik tidak berarti data bersih. Beberapa inkonsistensi domain ditemukan:

1. Populasi berfluktuasi tidak wajar, misalnya Mexico pada 2021 berubah hingga 2.373,3% dari tahun sebelumnya, lalu kembali turun. Perubahan populasi tahunan di dunia nyata biasanya hanya beberapa persen.
2. Suhu Indonesia sebagai negara tropis berkisar 12,7–29,1 °C, dengan nilai minimum yang tidak konsisten dengan iklim tropis. Sebaliknya, suhu USA mencapai 34,9 °C.
3. Baris dalam satu negara-tahun bervariasi hampir sebesar seluruh dataset, sehingga tidak dapat diperlakukan sebagai pengukuran berulang.
4. Label negara tidak sepenuhnya baku: `UK` dan `USA` memakai singkatan, sedangkan negara lain memakai nama penuh.

Nilai-nilai tersebut tidak dihapus karena tidak ada dasar domain yang kuat untuk menghapusnya dan karena penghapusan hanya akan menyembunyikan masalah. Nilai tetap disimpan, diberi catatan, dan dibahas sebagai keterbatasan.

### 8.3.3 Distribusi dan Skema

Distribusi seluruh variabel numerik cukup lebar dan hampir simetris, dengan kemiringan (skewness) mendekati nol. Variabel populasi memiliki skala jutaan hingga miliaran sehingga perlu dibaca terpisah. Dari sisi skema, dataset hanya tersedia sebagai satu snapshot sehingga tidak ada perubahan skema historis yang dapat dideteksi. Nama kolom asli memuat spasi, tanda kurung, dan satuan, sehingga dinormalisasi menjadi `snake_case` pada tahap cleaning. Tidak ada kolom yang hilang atau bertambah dibandingkan Data Card Tugas 1.

## 8.4 Cleaning, Integrasi, dan Transformasi

Pipeline cleaning dijalankan melalui `src/clean_transform.py` dan mencakup tujuh langkah utama. Pertama, nama kolom dinormalisasi menjadi `snake_case` dan tipe data di-cast. Kedua, label negara di-trim dan rentang nilai divalidasi; nilai di luar rentang wajar akan ditandai, bukan dihapus. Ketiga, duplikat baris persis dihapus (tidak ada yang ditemukan). Keempat, data diagregasi ke level negara-tahun menggunakan mean, dengan median disimpan untuk analisis sensitivitas. Kelima, panel lengkap 15 negara × 24 tahun dibentuk dan observasi yang hilang ditandai. Keenam, tabel referensi negara diintegrasikan untuk menambahkan nama panjang, region, kelompok pendapatan, penanda ASEAN, dan penanda negara pembanding. Ketujuh, variabel turunan dihitung, meliputi `decade`, `temp_anomaly_c`, `co2_change_from_2000`, `temp_change_from_2000`, dan `co2_index_2000`.

Hasil akhirnya adalah empat berkas di `data/processed/`: data baris-level yang sudah distandarkan (1.000 baris), panel negara-tahun (360 baris), subset Indonesia (24 baris), dan tabel referensi negara (15 baris). Tidak ada imputasi pada data analitis. Interpolasi hanya boleh digunakan untuk visualisasi dan harus diberi catatan.

Analisis sensitivitas menunjukkan bahwa korelasi Indonesia berubah menurut grain: r = −0,091 pada baris mentah, r = 0,176 pada agregasi mean, dan r = 0,064 pada agregasi median. Ketidakstabilan ini menegaskan bahwa hasil korelasi tidak boleh disimpulkan secara sepihak dari satu pilihan agregasi.

## 8.5 Hasil Exploratory Data Analysis

### 8.5.1 Tren Emisi CO2 Indonesia

Rata-rata emisi CO2 per kapita Indonesia dalam dataset adalah 10,97 ton/kapita/tahun. Nilai pada 2000 sebesar 13,94 dan pada 2023 sebesar 12,90, sehingga terjadi penurunan absolut 1,04 ton/kapita (−7,5%). Namun, slope regresi linear terhadap tahun adalah +0,030 ton/kapita/tahun dengan p = 0,753 dan R² = 0,005. Arah slope dan selisih awal–akhir dapat berbeda karena fluktuasi tahunan yang besar; keduanya tidak menunjukkan tren yang signifikan secara statistik. Korelasi peringkat tahun vs CO2 juga sangat lemah (rho = 0,067; p = 0,766).

### 8.5.2 Tren Suhu Indonesia

Rata-rata suhu Indonesia adalah 18,84 °C. Nilai 2000 sebesar 23,59 °C dan 2023 sebesar 28,15 °C, dengan perubahan +4,56 °C. Slope regresi adalah +0,203 °C/tahun, tetapi p = 0,170 dan R² = 0,092, sehingga tidak signifikan pada alpha 0,05. Variasi antartahun sangat besar dan nilai suhu tidak konsisten dengan iklim tropis, sehingga tren ini tidak boleh ditafsirkan sebagai perubahan iklim Indonesia yang sebenarnya.

### 8.5.3 Korelasi CO2 dan Suhu

Korelasi Pearson antara emisi CO2 per kapita dan suhu rata-rata Indonesia adalah r = 0,176 (p = 0,434; n = 22), dengan R² = 0,031. Artinya, CO2 hanya menjelaskan sekitar 3,1% variasi suhu. Interval kepercayaan 95% untuk r adalah [−0,266; 0,556] dan mencakup nol. Korelasi Spearman juga lemah (rho = 0,141; p = 0,532). Dengan demikian, tidak ada bukti statistik yang cukup untuk menyimpulkan hubungan linear antara CO2 dan suhu pada dataset ini.

### 8.5.4 Perbandingan dengan Negara Lain

Berdasarkan rata-rata CO2 per kapita, Indonesia berada di peringkat 6 dari 15 negara (10,97 ton/kapita), di bawah UK (12,50), USA (11,78), Brazil (11,68), France (11,39), dan China (11,31), tetapi di atas India (10,75). Perubahan CO2 2000–2023 adalah −7,5% untuk Indonesia, +44,1% untuk India, +34,8% untuk China, dan −13,8% untuk USA. Rata-rata suhu Indonesia berada di peringkat 13 dari 15 (18,84 °C). Pola ini hanya berlaku internal dataset dan tidak dapat digeneralisasi ke kondisi riil dunia karena keterbatasan cakupan dan indikasi data sintetis.

### 8.5.5 Kelengkapan Panel

Panel memiliki 340 observasi teramati dari 360 sel (94,44%). Indonesia kehilangan tahun 2013 dan 2017. Negara dengan kelengkapan terendah adalah Australia dan Japan, masing-masing 21 tahun teramati. Missing tidak diimputasi pada data analitis dan ditampilkan secara eksplisit pada visualisasi.

## 8.6 Keterbatasan dan Revisi Tugas 1

Hasil Tugas 2 mengoreksi beberapa klaim pada Tugas 1. Pertama, periode data yang benar adalah 2000–2023, bukan 2000–2024. Kedua, dataset memiliki 1.000 baris, bukan sekadar “15 negara × 24 tahun”, karena terdapat banyak baris ganda per negara-tahun. Ketiga, terdapat 20 kombinasi negara-tahun yang hilang, termasuk Indonesia 2013 dan 2017. Keempat, korelasi CO2–suhu Indonesia sangat lemah dan tidak signifikan, sehingga tidak dapat diklaim sebagai hubungan yang kuat. Kelima, indikasi data sintetis semakin kuat setelah ditemukan variabilitas dalam kunci yang hampir sebesar variabilitas seluruh dataset, fluktuasi populasi yang tidak wajar, dan suhu tropis yang tidak konsisten.

Keterbatasan utama penelitian ini adalah sebagai berikut. Dataset kemungkinan bersifat sintetis dan tidak merepresentasikan iklim Indonesia yang sesungguhnya. Cakupan hanya 15 negara sehingga tidak representatif secara global. Grain mentah tidak unik dan agregasi mean berpotensi menghilangkan informasi. Terdapat 20 negara-tahun yang hilang. Penelitian ini juga tidak melakukan uji kausalitas, hanya asosiasi. Oleh karena itu, seluruh hasil EDA harus dibaca sebagai latihan metodologis dan bukan sebagai bukti empiris tentang perubahan iklim.

## 8.7 Kesimpulan Bagian Data

Dataset telah diakuisisi, disimpan tanpa perubahan, diprofilkan, dibersihkan, diintegrasikan, dan dianalisis secara eksploratif melalui pipeline yang dapat dijalankan ulang. Kualitas data menunjukkan masalah grain, missing pada level panel, dan inkonsistensi domain yang signifikan. EDA tidak menemukan tren CO2 maupun suhu yang signifikan, serta tidak menemukan korelasi yang cukup kuat antara CO2 dan suhu Indonesia. Temuan ini konsisten dengan dugaan bahwa dataset bersifat sintetis. Kontribusi utama bagian ini bukanlah klaim tentang iklim, melainkan penyediaan alur kerja akuisisi–profiling–cleaning–EDA yang transparan, terdokumentasi, dan dapat direproduksi.

## 8.8 Daftar Rujukan Bagian Data

Mohit, B. *Climate Change Dataset — Dataset of Temperature, Emissions, and Environmental Trends (2000–2024)* [Data set]. Kaggle. https://www.kaggle.com/datasets/bhadramohit/climatechange-dataset

Erta, R. A. I., Rushayati, S. B., & Kartono, A. P. (2014). *Hubungan Luas Ruang Terbuka Hijau dan Potensi Emisi CO₂ dengan Suhu Udara di DKI Jakarta*. Institut Pertanian Bogor.

Trilogi Journal of Information Systems and Applications. (2025). *Machine Learning untuk Prediksi Emisi Karbon Indonesia Menggunakan Linear Regression*.
