# Evaluasi Empiris Regresi Ridge dan Keterbatasan Data Sintetis dalam Prediksi Anomali Suhu Tahun Berikutnya pada Panel Iklim 15 Negara (2000–2023)

**Faraj Mu'afa Dhamir** (NIM: 2410631250011)¹, **Apriansyah Maulana** (NIM: 2410631250042)¹

¹ Program Studi Sistem Informasi, Fakultas Ilmu Komputer (FASILKOM), Universitas Singaperbangsa Karawang  
Kelompok 8 — Mata Kuliah Pengantar Big Data (Dosen Pengampu: Nono Heryana, S.Kom., M.Kom.)

---

## Abstrak

Penelitian ini mengintegrasikan tahapan akuisisi, audit kualitas data, analisis data eksploratif (EDA), pemodelan prediktif berbasis waktu, serta penilaian risiko dan reproduksibilitas pada *Climate Change Dataset (2000–2024)* untuk menguji apakah indikator lingkungan tahun *t* dapat memprediksi anomali suhu negara pada tahun *t*+1. Data mentah terdiri atas 1.000 baris dan 10 kolom yang mencakup 15 negara pada periode riil 2000–2023 (bukan hingga 2024 sebagaimana judul dataset sumber), dengan kunci komposit `(country, year)` tidak unik (340 dari 360 kombinasi tersedia; 660 baris berbagi kunci ganda) serta indikasi kuat data sintetis seperti fluktuasi populasi ekstrem hingga 2.373,35% dan variabilitas suhu dalam satu negara-tahun sebesar 7,78 °C. Pada tingkat agregat negara-tahun, EDA tidak menemukan tren signifikan pada emisi CO₂ Indonesia (slope +0,030 ton/kapita/tahun; *p* = 0,753) maupun suhu Indonesia (+0,203 °C/tahun; *p* = 0,170), serta korelasi linear yang lemah dan sensitif terhadap grain agregasi (*r* = 0,176 pada mean; *p* = 0,434; *r* = −0,091 pada baris mentah; *r* = 0,064 pada median). Untuk pemodelan prediktif pada 306 observasi berurutan dengan pembagian berbasis waktu (train 2001–2017, *n* = 221; validation 2018–2020, *n* = 41; test 2021–2023, *n* = 44), regresi Ridge dengan `StandardScaler` (*alpha* terpilih = 100 dari validation) memperoleh MAE 4,386 °C (95% CI: 3,481–5,369), RMSE 5,891 °C (95% CI: 4,767–6,919), dan *R*² = −0,052 (95% CI: −0,349–0,027) pada himpunan test, gagal mengungguli baseline rata-rata training (MAE 4,420 °C; RMSE 5,867 °C; *R*² = −0,044; skill −0,008; uji Wilcoxon *p* = 0,656). Simpangan baku prediksi Ridge hanya 10,6% dari simpangan baku target aktual dan autokorelasi lag-1 *pooled* tidak signifikan (*r* = 0,079; *p* = 0,166). Temuan ini menunjukkan tidak adanya bukti keterampilan prediktif *out-of-sample* pada dataset yang diuji; oleh karena itu, kontribusi penelitian ini bersifat metodologis sebagai tolok ukur evaluasi jujur, pencegahan kebocoran data, dan pelaporan hasil nol yang dapat direproduksi secara penuh.

**Kata kunci:** regresi ridge, prediksi anomali suhu, data panel iklim, evaluasi berbasis waktu, kebocoran data, data sintetis, reproduksibilitas.

---

> **Peringatan Interpretasi.** Seluruh analisis dalam artikel ini menunjukkan bahwa dataset sumber diindikasikan kuat bersifat sintetis/simulasi. Temuan penelitian merupakan latihan metodologis yang sahih secara komputasional, **bukan** bukti empiris mengenai kondisi iklim nyata di Indonesia maupun 14 negara lainnya, dan **tidak boleh** ditafsirkan sebagai hubungan sebab-akibat atau dasar kebijakan.

---

## 1. Pendahuluan

Perubahan iklim dan keterkaitan antara emisi gas rumah kaca—khususnya karbon dioksida (CO₂)—dengan kenaikan suhu rata-rata permukaan bumi merupakan persoalan multidisiplin yang membutuhkan ketelitian analitik tinggi (IPCC, 2021). Dalam praktik pembelajaran sains data dan *big data*, ketersediaan dataset publik bertema iklim sering dimanfaatkan untuk melatih alur kerja analitik mulai dari akuisisi hingga pemodelan prediktif. Namun, penggunaan dataset publik tanpa audit kualitas data yang ketat berisiko menghasilkan kesimpulan semu apabila struktur unit observasi (*grain*), nilai hilang, maupun keaslian sumber data tidak diperiksa terlebih dahulu.

Penelitian ini merupakan integrasi utuh dari empat tahapan proyek kelompok (*final project*): (1) perumusan masalah dan *data card* awal, (2) akuisisi data, audit kualitas, *cleaning*, integrasi, transformasi, dan analisis data eksploratif (EDA), (3) *feature engineering*, pemodelan regresi Ridge berbasis waktu, analisis galat, uji stabilitas, dan penilaian risiko, serta (4) konsolidasi reproduksibilitas dan pelaporan ilmiah. Berbeda dari sekadar penggabungan laporan terpisah, seluruh angka, tabel, gambar, dan klaim pada naskah ini disinkronkan melalui satu alur kode deterministik (*seed* 42) dan merevisi temuan awal pada tahap perumusan masalah—yaitu bahwa rentang data aktual berakhir pada tahun 2023 (bukan 2024), data mentah memiliki 1.000 baris dengan kunci ganda (bukan 360 baris unik), terdapat 20 kombinasi negara-tahun yang hilang, dan korelasi CO₂–suhu di Indonesia sangat lemah.

Penelitian ini menjawab dua kelompok pertanyaan. Pada sisi eksploratif (Tugas 2), penelitian menguji: (Q1) bagaimana tren emisi CO₂ per kapita Indonesia pada 2000–2023; (Q2) bagaimana tren suhu rata-rata Indonesia pada periode yang sama; (Q3) seberapa kuat hubungan statistik antara emisi CO₂ per kapita dan suhu rata-rata Indonesia; serta (Q4) bagaimana posisi tren Indonesia dibandingkan negara pembanding India, China, dan USA dalam cakupan 15 negara. Pada sisi prediktif (Tugas 3), penelitian menguji apakah kombinasi indikator lingkungan pada tahun *t* dapat memprediksi anomali suhu negara pada tahun *t*+1 secara *out-of-sample* menggunakan regresi Ridge dengan pembagian data berbasis waktu yang bebas kebocoran (*leakage-free*).

Kontribusi utama artikel ini bukanlah klaim prediktif positif, melainkan demonstrasi menyeluruh mengenai bagaimana *pipeline* analitik yang jujur mendeteksi ketiadaan sinyal prediktif pada data yang diduga sintetis, melaporkan metrik negatif secara transparan tanpa *p-hacking* atau seleksi metrik pasca-uji, serta menjamin reproduksibilitas penuh dari lingkungan kosong.

---

## 2. Tinjauan Pustaka

### 2.1 Regresi Terregularisasi pada Panel Berukuran Terbatas

Dalam pemodelan regresi dengan jumlah observasi terbatas dan prediktor yang berpotensi saling berkorelasi (seperti indikator emisi, luas hutan, energi terbarukan, curah hujan, dan kenaikan muka laut), estimator *Ordinary Least Squares* (OLS) cenderung memiliki varians parameter yang besar. Hoerl dan Kennard (1970) memperkenalkan regresi Ridge dengan menambahkan penalti *L*₂ terhadap kuadrat koefisien sehingga menstabilkan invers matriks kovarians melalui pertukaran bias–varians (*bias–variance tradeoff*). Ketika rasio sinyal terhadap derau (*signal-to-noise ratio*) rendah, penalti *L*₂ secara alamiah menyusutkan koefisien mendekati nol dan mengarahkan prediksi mendekati rata-rata data latih.

### 2.2 Menjelaskan versus Memprediksi dan Evaluasi Temporal

Shmueli (2010) menegaskan perbedaan mendasar antara pemodelan eksplanatori (menguji asosiasi atau hipotesis kausal *in-sample*) dan pemodelan prediktif (meminimalkan galat prediksi *out-of-sample* pada data baru). Korelasi deskriptif atau signifikansi *in-sample* tidak otomatis menjamin keterampilan prediktif di masa depan, sehingga evaluasi wajib dilakukan pada himpunan uji terpisah yang meniru skenario peramalan nyata.

Untuk data yang memiliki struktur temporal dan spasial, Roberts et al. (2017) menunjukkan bahwa validasi silang acak (*random cross-validation*) mengabaikan dependensi waktu dan berpotensi menimbulkan optimisme semu. Pendekatan yang sesuai adalah pemblokiran berbasis waktu (*time-based split*) dan validasi *rolling-origin* dengan jendela latih ekspansi. Selain itu, Kaufman et al. (2012) menekankan pentingnya kontrol kebocoran data (*data leakage*), yakni memastikan transformasi skala fitur (seperti `StandardScaler`), penyetelan hyperparameter, dan konstruksi target masa depan tidak pernah menggunakan informasi dari himpunan validasi atau uji. Dalam kerangka peramalan deret waktu, Hyndman dan Athanasopoulos (2021) merekomendasikan pembandingan model terhadap tolok ukur naif yang jelas—seperti rata-rata historis (*mean baseline*) dan *persistence* (nilai periode sebelumnya)—sebelum menyimpulkan keberhasilan model.

### 2.3 Konteks Kajian Iklim, Fairness, dan Manajemen Risiko

Secara ilmiah, hubungan antara akumulasi emisi gas rumah kaca dan peningkatan suhu global telah didokumentasikan secara luas pada skala fisis jangka panjang (IPCC, 2021). Di tingkat kajian lokal Indonesia, Erta et al. (2014) meneliti hubungan luas ruang terbuka hijau serta potensi emisi CO₂ antropogenik terhadap suhu udara perkotaan di DKI Jakarta menggunakan pendekatan regresi. Namun, pada dataset sekunder publik yang tidak menyertakan dokumentasi pengukuran resmi, perbandingan lintas studi harus dilakukan secara hati-hati karena kualitas dan keaslian data menentukan sahih tidaknya inferensi.

Di luar akurasi rata-rata, literatur etika pembelajaran mesin menuntut pelaporan risiko ketidakmerataan galat antar-subpopulasi (*fairness*), privasi data, serta larangan penggunaan model di luar domain validnya (Barocas et al., 2023; NIST, 2023). Dalam proyek analitik data publik, ketidakseimbangan ukuran sampel antarwilayah atau kelompok pendapatan perlu dilaporkan secara eksplisit sebagai batasan interpretasi, bukan disembunyikan.

---

## 3. Metode Penelitian

### 3.1 Sumber Data, Akuisisi, dan Karakteristik Panel

Penelitian ini menggunakan dataset sekunder *Climate Change Dataset — Dataset of Temperature, Emissions, and Environmental Trends (2000–2024)* yang diterbitkan oleh Bhadra Mohit di platform Kaggle dengan lisensi *Community Data License Agreement*. Berkas mentah berukuran 1.000 baris × 10 kolom, mencakup 15 negara dan rentang tahun aktual **2000–2023** (meskipun judul dataset mencantumkan 2024, tidak terdapat satu pun baris untuk tahun 2024). Akuisisi dilakukan pada 4 Desember 2026 dalam mode unduhan berkas penuh tanpa penyaringan melalui `src/acquire_data.py`. Karena API Kaggle mengembalikan HTTP 403 tanpa kredensial, skrip mengunduh berkas identik dari *mirror* publik dan memverifikasi integritas biner menggunakan checksum SHA-256 `32e1c4fb71964d68add91c1c5cfe855f0c6b275f8573c87c9e124d0d00a10cf2` (tersimpan di `data/raw/acquisition_metadata.json` dan `docs/acquisition_log.md`). Berkas mentah tidak pernah disunting secara manual.

Unit analisis pada penelitian ini adalah **negara-tahun**. Kamus data asli yang telah dinormalisasi menjadi `snake_case` diringkas pada Tabel 1.

**Tabel 1.** Ringkasan kamus variabel asli (sumber: `tables/data_dictionary.csv`, 10 variabel asal pada `climate_change_dataset.csv`).

| Variabel (`snake_case`) | Tipe | Satuan | Peran | Missing pada Panel (dari 360) |
|---|---|---|---|---|
| `country` | string | – | Kunci komposit | 0 (0%) |
| `year` | integer | tahun | Kunci komposit | 0 (0%) |
| `avg_temperature_c` | float | °C | Target eksploratif & basis target *t*+1 | 20 (5,56%) |
| `co2_emissions_tons_per_capita` | float | ton CO₂/kapita/tahun | Prediktor utama | 20 (5,56%) |
| `sea_level_rise_mm` | float | mm | Fitur lingkungan | 20 (5,56%) |
| `rainfall_mm` | float | mm/tahun | Fitur lingkungan | 20 (5,56%) |
| `population` | float | jiwa | Fitur/konteks (ditransformasi log) | 20 (5,56%) |
| `renewable_energy_pct` | float | % | Fitur lingkungan | 20 (5,56%) |
| `extreme_weather_events` | float | kejadian/tahun | Fitur lingkungan | 20 (5,56%) |
| `forest_area_pct` | float | % | Fitur lingkungan | 20 (5,56%) |

### 3.2 Audit Kualitas Data, Cleaning, Integrasi, dan Transformasi

Audit oleh `src/profile_data.py` menemukan tidak ada sel kosong (0%), tidak ada duplikat baris persis (0 baris), dan tidak ada *outlier* statistik berbasis aturan 1,5 × IQR maupun |*z*| > 3 (Tabel 2). Meskipun demikian, ditemukan empat persoalan struktural dan domain yang kritis:

1. **Masalah *grain* kunci ganda:** Dari 360 kombinasi negara-tahun yang diharapkan (15 negara × 24 tahun), hanya **340** yang muncul. Sebanyak 922 baris berada pada kunci ganda dan 660 baris merupakan kelebihan rekaman per kunci (1–8 rekaman per kunci, rata-rata 2,94).
2. **Kombinasi panel hilang:** Terdapat 20 kombinasi negara-tahun yang tidak tersedia (5,56%), termasuk Indonesia pada tahun **2013** dan **2017**.
3. **Variabilitas dalam kunci dan inkonsistensi domain:** Simpangan baku suhu rata-rata di dalam satu kunci negara-tahun mencapai **7,78 °C**, hampir menyamai simpangan baku seluruh dataset (5,97 °C pada panel agregat). Populasi berfluktuasi secara tidak wajar secara demografis (misalnya Mexico pada 2021 berubah **2.373,35%** dibanding tahun sebelumnya lalu turun kembali), dan suhu Indonesia tercatat serendah 12,7 °C yang tidak konsisten dengan iklim tropis. Temuan ini menjadi bukti kuat bahwa dataset bersifat **sintetis/simulasi**.
4. **Label tidak seragam:** `UK` dan `USA` menggunakan singkatan, sedangkan 13 negara lainnya menggunakan nama lengkap.

**Tabel 2.** Ringkasan hasil audit kualitas data mentah (sumber: `tables/tb_data_quality_summary.csv`).

| Metrik Kualitas Data | Nilai Teramati |
|---|---|
| Jumlah baris / kolom mentah | 1.000 baris × 10 kolom |
| Sel kosong & duplikat baris persis | 0 (0%) & 0 baris |
| Kombinasi `(country, year)` unik | 340 dari 360 yang diharapkan |
| Kombinasi negara-tahun hilang | 20 (5,56%, termasuk Indonesia 2013 & 2017) |
| Kelebihan baris pada kunci ganda | 660 baris (1–8 rekaman/kunci; mean 2,94) |
| Outlier statistik (1,5×IQR dan \|*z*\| > 3) | 0 dan 0 |
| Nilai di luar rentang validasi numerik | 0 |
| Label negara tidak baku | `UK`, `USA` |

Pada tahap `src/clean_transform.py`, data mentah dinormalisasi menjadi `climate_change_records_clean.csv` (1.000 baris), diagregasi ke tingkat negara-tahun menggunakan **mean** (dengan **median** disimpan untuk uji sensitivitas karena tidak tersedia bobot atau urutan pengukuran), dan diperluas menjadi panel lengkap 360 baris (`climate_change_country_year.csv`, 28 kolom) tanpa imputasi pada data analitis (`is_observed = False` untuk 20 baris kosong). Selanjutnya dilakukan integrasi *left join* dengan tabel referensi negara (`country_reference.csv`) untuk menambahkan atribut konteks (`country_full`, `region`, `income_group`, `is_asean`, `is_comparator`), serta derivasi variabel analitis termasuk `temp_anomaly_c` (selisih suhu tahunan terhadap rata-rata suhu masing-masing negara pada periode dasar 2000–2004). Seluruh berkas sisa dari topik Tugas 1 yang tidak relevan (`ispu_jakarta_clean.csv`) telah dibersihkan pada tahap integrasi akhir.

### 3.3 Desain Analisis Eksploratif (EDA)

Modul `src/eda.py` mengevaluasi statistik deskriptif panel (*n* = 340) dan subset Indonesia (*n* = 22), tren temporal emisi CO₂ dan suhu Indonesia menggunakan regresi linear sederhana (OLS terhadap tahun) dan korelasi peringkat Spearman, korelasi Pearson dan Spearman antara CO₂ dan suhu Indonesia beserta interval kepercayaan 95% (transformasi Fisher-*z*), perbandingan peringkat antar-15 negara dan empat negara pembanding (`Indonesia`, `India`, `China`, `USA`), serta uji sensitivitas korelasi terhadap *grain* agregasi (baris mentah vs mean vs median). Tingkat signifikansi ditetapkan pada α = 0,05.

### 3.4 Desain Pemodelan Prediktif dan Kontrol Kebocoran Data

Modul `src/task3_features.py` membangun dataset pemodelan (`data/processed/task3_modeling_dataset.csv`) dari 340 baris panel teramati. Target prediktif adalah **`target_temp_anomaly_next`**, yakni `temp_anomaly_c` negara yang sama pada tahun *t*+1. Penggunaan anomali (alih-alih suhu absolut) dipilih agar model tidak sekadar memanfaatkan perbedaan level suhu antarnegara yang bersifat trivial. Untuk mempertahankan horizon tepat 1 tahun tanpa imputasi, sebanyak 15 baris tahun terakhir per negara dan 19 baris yang berbatasan dengan celah tahun hilang dikeluarkan, menyisakan **306 observasi** berurutan dari 15 negara (tahun target 2001–2023).

Delapan fitur pada tahun *t* yang digunakan adalah `temp_anomaly_c`, `co2_emissions_tons_per_capita`, `renewable_energy_pct`, `forest_area_pct`, `rainfall_mm`, `sea_level_rise_mm`, `extreme_weather_events`, dan `log_population` (ln(max(population, 1))). Pembagian data dilakukan secara kronologis berdasarkan `target_year` tanpa tumpang tindih (Tabel 3).

**Tabel 3.** Ringkasan pembagian data berbasis waktu (sumber: `tables/t3_split_summary.csv`).

| Split | Rentang Tahun Target | *n* | Proporsi (%) | Jumlah Negara | Mean Target (°C) | SD Target (°C) |
|---|---|---:|---:|---:|---:|---:|
| Train | 2001–2017 | 221 | 72,22 | 15 | −0,2665 | 6,1436 |
| Validation | 2018–2020 | 41 | 13,40 | 15 | 0,4008 | 6,7820 |
| Test | 2021–2023 | 44 | 14,38 | 15 | 1,0378 | 5,8092 |

Model utama (`src/task3_models.py`) adalah `make_pipeline(StandardScaler(), Ridge(alpha))` dengan kisi penalti *alpha* ∈ {0,01; 0,10; 1,00; 10,00; 100,00; 1.000,00}. Pemilihan *alpha* dilakukan eksklusif berdasarkan RMSE terkecil pada himpunan *validation*, lalu model final di-*refit* pada gabungan *train + validation* (*n* = 262) sebelum dievaluasi tepat satu kali pada himpunan *test*. Empat pembanding diuji dengan skema yang sama: (1) **Mean** (rata-rata target data latih), (2) **Persistence** (anomali tahun *t* sebagai prediksi *t*+1), (3) **Country mean** (rata-rata target historis per negara dengan *fallback* rata-rata global), dan (4) **OLS** tanpa regularisasi.

Lima kontrol kebocoran data diterapkan secara ketat: target *t*+1 hanya memakai fitur tahun *t*, pasangan tahun tidak berurutan dibuang, `StandardScaler` di-*fit* di dalam *pipeline* hanya pada data latih, *alpha* dipilih hanya dari *validation*, dan *test* tidak pernah digunakan dalam seleksi fitur atau *tuning*. Evaluasi mencakup MAE, RMSE, *R*², bias (rata-rata *actual* − *prediction*), korelasi prediksi–aktual, dan *skill score* terhadap baseline rata-rata (1 − MSE_model / MSE_mean). Ketidakpastian diestimasi melalui *cluster bootstrap* per negara (1.000 replikasi; *seed* = 42), perbandingan model berpasangan diuji dengan uji peringkat bertanda Wilcoxon pada galat absolut (α = 0,05), dan stabilitas temporal dievaluasi menggunakan *rolling-origin CV* empat *fold* ekspansi (`≤2011→2012–2014`, `≤2014→2015–2017`, `≤2017→2018–2020`, `≤2020→2021–2023`) dengan parameter `DEFAULT_ALPHA = 10,0` sesuai `src/task3_config.py`.

---

## 4. Hasil

### 4.1 Hasil EDA dan Uji Sensitivitas Grain

Pada panel teramati (*n* = 340), rata-rata suhu tahunan seluruh negara adalah 19,86 °C (SD = 5,97 °C) dan rata-rata emisi CO₂ adalah 10,49 ton/kapita/tahun (SD = 4,04 ton/kapita). Untuk Indonesia (*n* = 22 tahun teramati; hilang pada 2013 dan 2017), rata-rata emisi CO₂ adalah 10,97 ton/kapita (peringkat ke-6 dari 15 negara) dan rata-rata suhu adalah 18,84 °C (peringkat ke-13 dari 15 negara).

Uji tren linear (`tables/tb_trend_tests.csv`) menunjukkan tidak ada tren yang signifikan secara statistik di Indonesia pada α = 0,05. Emisi CO₂ Indonesia berubah dari 13,94 (tahun 2000) menjadi 12,90 ton/kapita (tahun 2023) atau −7,5%, namun *slope* regresi bernilai positif tidak signifikan (+0,030 ton/kapita/tahun; *p* = 0,753; *R*² = 0,005; Spearman ρ = 0,067, *p* = 0,766) akibat fluktuasi antartahun yang lebar (Gambar 1). Demikian pula, suhu Indonesia berubah dari 23,59 °C (2000) menjadi 28,15 °C (2023) dengan *slope* +0,203 °C/tahun, namun tidak signifikan (*p* = 0,170; *R*² = 0,092; Spearman ρ = 0,237, *p* = 0,288). Pada negara pembanding, perubahan CO₂ 2000–2023 tercatat +44,1% untuk India, +34,8% untuk China, dan −13,8% untuk USA (`tables/eda_summary.json`).

![Tren emisi CO2 per kapita Indonesia (2000–2023)](../figures/fig_01_tren_co2_indonesia.png)  
**Gambar 1.** Tren emisi CO₂ per kapita Indonesia (2000–2023); garis putus-putus menandai tahun hilang 2013 dan 2017 tanpa interpolasi analitis (`figures/fig_01_tren_co2_indonesia.png`).

Hubungan linear antara emisi CO₂ per kapita dan suhu rata-rata Indonesia (Gambar 2) juga sangat lemah dan tidak signifikan: Pearson *r* = 0,176 (*p* = 0,434; *n* = 22; *R*² = 0,031; 95% CI [−0,266; 0,556]) dan Spearman ρ = 0,141 (*p* = 0,532). Lebih penting lagi, Tabel 4 menunjukkan bahwa korelasi tersebut tidak stabil terhadap pilihan *grain* agregasi: arah korelasi bahkan berbalik negatif pada tingkat baris mentah (*r* = −0,091) dibanding agregasi *mean* (*r* = 0,176) maupun *median* (*r* = 0,064). Kelengkapan panel seluruh 15 negara disajikan pada Gambar 3 (total 340/360 teramati = 94,44%; kelengkapan terendah pada Australia dan Japan masing-masing 21 tahun).

**Tabel 4.** Sensitivitas korelasi CO₂–suhu Indonesia terhadap tingkat agregasi (sumber: `tables/tb_aggregation_sensitivity.csv`).

| Level Agregasi | *n* | Pearson *r* | *p*-value |
|---|---:|---:|---:|
| Baris mentah Indonesia | 75 | −0,0907 | 0,4390 |
| Agregasi mean negara-tahun | 22 | 0,1757 | 0,4342 |
| Agregasi median negara-tahun | 22 | 0,0642 | 0,7764 |

![Scatter CO2 vs suhu rata-rata Indonesia](../figures/fig_03_scatter_co2_suhu_indonesia.png)  
**Gambar 2.** Diagram sebar emisi CO₂ per kapita terhadap suhu rata-rata Indonesia (*r* = 0,176; *p* = 0,434; *n* = 22) (`figures/fig_03_scatter_co2_suhu_indonesia.png`).

![Kelengkapan panel negara-tahun](../figures/fig_09_kelengkapan_panel.png)  
**Gambar 3.** Peta kelengkapan panel 15 negara × 24 tahun (340 sel teramati, 20 sel hilang) (`figures/fig_09_kelengkapan_panel.png`).

### 4.2 Pemilihan Hyperparameter dan Kinerja Model Out-of-Sample

Penyetelan *alpha* pada himpunan *validation* (*n* = 41) menghasilkan kurva performa yang hampir datar (Tabel 5 dan Gambar 4). Rentang RMSE antar-nilai *alpha* hanya sekitar 0,02 °C (6,7156 °C pada *alpha* = 100 hingga 6,7353 °C pada *alpha* = 0,01), namun seluruhnya tetap menghasilkan *R*² negatif. Nilai **alpha = 100,0** dipilih karena memiliki RMSE *validation* terkecil (6,7156 °C; *R*² = −0,0050).

**Tabel 5.** Sensitivitas *alpha* regresi Ridge pada himpunan *validation* (sumber: `tables/t3_alpha_sensitivity.csv`).

| Alpha | MAE (°C) | RMSE (°C) | *R*² | SD Prediksi (°C) | Peringkat RMSE | Terpilih |
|---:|---:|---:|---:|---:|---:|:---:|
| 0,01 | 5,1687 | 6,7353 | −0,0109 | 0,8873 | 6 | Tidak |
| 0,10 | 5,1687 | 6,7352 | −0,0109 | 0,8869 | 5 | Tidak |
| 1,00 | 5,1690 | 6,7348 | −0,0108 | 0,8829 | 4 | Tidak |
| 10,00 | 5,1716 | 6,7313 | −0,0097 | 0,8444 | 3 | Tidak |
| **100,00** | **5,2073** | **6,7156** | **−0,0050** | **0,5944** | **1** | **Ya** |
| 1.000,00 | 5,2917 | 6,7204 | −0,0065 | 0,1577 | 2 | Tidak |

![Sensitivitas alpha Ridge pada validation](../figures/t3_fig_03_alpha_sensitivity.png)  
**Gambar 4.** Kurva sensitivitas RMSE terhadap *alpha* pada himpunan *validation* (`figures/t3_fig_03_alpha_sensitivity.png`).

Pada evaluasi tunggal himpunan *test* (2021–2023, *n* = 44), regresi Ridge dengan *alpha* = 100 menghasilkan MAE **4,3861 °C** (95% CI *cluster bootstrap*: 3,4809–5,3686), RMSE **5,8908 °C** (95% CI: 4,7665–6,9191), *R*² **−0,0522** (95% CI: −0,3492–0,0274), bias **+1,1632 °C**, dan *skill score* terhadap baseline rata-rata sebesar **−0,0082** (Tabel 6). Dengan kata lain, Ridge tidak mengungguli baseline rata-rata training (MAE 4,4198 °C; RMSE 5,8668 °C; *R*² −0,0437).

Simpangan baku prediksi Ridge pada *test* hanya **0,6177 °C**, sedangkan simpangan baku target aktual adalah **5,8092 °C** (rasio **0,106**), dengan korelasi prediksi–aktual mendekati nol (*r* = 0,0007). Gambar 5 memperlihatkan bahwa sebaran prediksi Ridge mengumpul rapat di sekitar nol sementara nilai aktual tersebar antara −11 °C hingga +14 °C. Baseline *persistence* berkinerja paling buruk (MAE 6,1206 °C; RMSE 7,4177 °C; *R*² = −0,6684), sejalan dengan lemahnya autokorelasi lag-1 antar-tahun berurutan (Gambar 6): autokorelasi *pooled* sebesar *r* = 0,079 (*p* = 0,166; *n* = 306) dan **0 dari 15 negara** memiliki autokorelasi lag-1 yang signifikan pada α = 0,05 (`tables/t3_lag_autocorrelation.csv`).

**Tabel 6.** Perbandingan metrik model utama dan baseline pada himpunan *validation* (*n* = 41) dan *test* (*n* = 44) (sumber: `tables/t3_metrics.csv` dan `tables/t3_bootstrap_ci.csv`).

| Split | Model | MAE (°C) | RMSE (°C) | *R*² | Bias (°C) | SD Prediksi (°C) | Skill vs Mean |
|---|---|---:|---:|---:|---:|---:|---:|
| Validation | Mean (rata-rata latih) | 5,3273 | 6,7319 | −0,0099 | 0,6673 | 0,0000 | 0,0000 |
| Validation | Persistence | 7,2600 | 9,1286 | −0,8570 | −1,1395 | 5,7863 | −0,8388 |
| Validation | Country mean | 5,1117 | 6,8617 | −0,0492 | 0,9161 | 2,3505 | −0,0389 |
| Validation | OLS | 5,1687 | 6,7353 | −0,0109 | 0,6481 | 0,8874 | −0,0010 |
| Validation | Ridge (*alpha*=100) | 5,2073 | 6,7156 | −0,0050 | 0,6610 | 0,5944 | 0,0049 |
| Test | Mean (rata-rata latih) | 4,4198 | 5,8668 | −0,0437 | 1,1999 | 0,0000 | 0,0000 |
| Test | Persistence | 6,1206 | 7,4177 | −0,6684 | 1,4270 | 6,4337 | −0,5986 |
| Test | Country mean | 4,1122 | 5,4645 | 0,0946 | 1,2885 | 2,1649 | 0,1325 |
| Test | OLS | 4,4163 | 5,9089 | −0,0587 | 1,1618 | 0,8486 | −0,0144 |
| Test | **Ridge (*alpha*=100)** | **4,3861** | **5,8908** | **−0,0522** | **1,1632** | **0,6177** | **−0,0082** |

Uji peringkat bertanda Wilcoxon berpasangan pada galat absolut *test* (Tabel 7) mengonfirmasi bahwa Ridge tidak berbeda signifikan dari baseline rata-rata (*p* = 0,656), *country mean* (*p* = 0,351), maupun OLS (*p* = 0,421). Ridge hanya lebih baik secara signifikan dibandingkan baseline *persistence* (*p* = 0,032).

**Tabel 7.** Uji Wilcoxon berpasangan pada galat absolut himpunan *test* (*n* = 44) (sumber: `tables/t3_paired_tests.csv`).

| Perbandingan | Median \|Error\| Ridge | Median \|Error\| Pembanding | Median Selisih | *p*-value | Interpretasi (α = 0,05) |
|---|---:|---:|---:|---:|---|
| Ridge vs Mean | 2,8194 | 2,8913 | −0,0345 | 0,6563 | Tidak berbeda signifikan |
| Ridge vs Persistence | 2,8194 | 5,4083 | −0,6858 | 0,0322 | Ridge lebih baik secara signifikan |
| Ridge vs Country mean | 2,8194 | 2,9393 | +0,2707 | 0,3510 | Tidak berbeda signifikan |
| Ridge vs OLS | 2,8194 | 2,7650 | −0,0127 | 0,4211 | Tidak berbeda signifikan |

![Prediksi vs aktual pada himpunan test](../figures/t3_fig_04_prediksi_vs_aktual.png)  
**Gambar 5.** Perbandingan nilai prediksi terhadap nilai aktual pada himpunan *test* (*n* = 44); prediksi Ridge mengumpul di dekat nol (`figures/t3_fig_04_prediksi_vs_aktual.png`).

![Scatter autokorelasi lag-1 anomali suhu](../figures/t3_fig_02_lag_scatter.png)  
**Gambar 6.** Hubungan anomali suhu tahun *t* terhadap tahun *t*+1 (*pooled r* = 0,079; *p* = 0,166; *n* = 306) (`figures/t3_fig_02_lag_scatter.png`).

### 4.3 Analisis Error, Segmen, dan Stabilitas Rolling-Origin

Karena prediksi Ridge hampir konstan di sekitar rata-rata latih, galat terbesar terkonsentrasi pada observasi negara dengan anomali suhu aktual ekstrem pada 2021–2023 (Gambar 7; `tables/t3_residual_by_country.csv`). Tiga negara dengan MAE tertinggi adalah Mexico (7,601 °C; *n* = 3; bias +7,546 °C), Russia (6,827 °C; *n* = 3), dan UK (6,574 °C; *n* = 3), sedangkan MAE terendah tercatat pada Argentina (1,351 °C; *n* = 3) dan Germany (1,653 °C; *n* = 2). Indonesia menempati peringkat ke-5 tertinggi dengan MAE 5,532 °C dan bias +4,255 °C (*n* = 3).

Berdasarkan segmen kelompok pendapatan (Tabel 8 dan Gambar 8), MAE relatif seimbang (High 4,271 °C; Upper-middle 4,484 °C; Lower-middle 4,474 °C), namun **bias** pada kelompok *Lower-middle* (+3,691 °C) jauh lebih besar daripada *High* (+0,749 °C) dan *Upper-middle* (+0,780 °C). Di sisi region (`tables/t3_residual_by_region.csv`), bias terbesar muncul pada Afrika (−6,290 °C; *n* = 3) dan Amerika Utara (+4,333 °C; *n* = 9). Dengan ukuran sampel subkelompok yang sangat kecil (*n* = 3–6), ketimpangan ini merupakan indikasi awal dampak penyusutan model pada kasus ekstrem, bukan bukti diskriminasi algoritmik yang konklusif.

**Tabel 8.** Ringkasan galat prediksi Ridge per kelompok pendapatan pada *test* (sumber: `tables/t3_residual_by_income.csv`).

| Kelompok Pendapatan | *n* | MAE (°C) | RMSE (°C) | Bias (°C) | Mean Aktual (°C) | Mean Prediksi (°C) |
|---|---:|---:|---:|---:|---:|---:|
| High | 20 | 4,2714 | 5,5682 | 0,7494 | 0,7857 | 0,0363 |
| Upper-middle | 18 | 4,4844 | 6,1723 | 0,7805 | 0,5545 | −0,2260 |
| Lower-middle | 6 | 4,4735 | 6,0692 | 3,6909 | 3,3281 | −0,3628 |

![MAE dan bias Ridge per negara pada test](../figures/t3_fig_06_error_per_negara.png)  
**Gambar 7.** MAE dan bias prediksi Ridge per negara pada himpunan *test* (*n* = 2–3 per negara) (`figures/t3_fig_06_error_per_negara.png`).

![Error Ridge per segmen pendapatan dan region](../figures/t3_fig_09_error_segmen.png)  
**Gambar 8.** Distribusi galat Ridge berdasarkan kelompok pendapatan dan region pada himpunan *test* (`figures/t3_fig_09_error_segmen.png`).

Evaluasi stabilitas dengan *rolling-origin CV* 4 *fold* (`tables/t3_rolling_cv.csv`, menggunakan `DEFAULT_ALPHA = 10,0`) menunjukkan tidak ada satu pun model yang konsisten unggul (Tabel 9 dan Gambar 9). Rata-rata RMSE Ridge (6,306 ± 0,954 °C) dan *R*² (−0,074) masih sedikit lebih buruk daripada baseline rata-rata (RMSE 6,178 ± 0,852 °C; *R*² −0,031). Sementara itu, pada stabilitas koefisien standar (Tabel 10), `forest_area_pct` (rata-rata −0,792 antar-*fold*; −0,494 pada model final) dan `co2_emissions_tons_per_capita` (rata-rata −0,425 antar-*fold*; −0,250 pada model final) memiliki tanda negatif yang konsisten, tetapi kontribusi prediktif keseluruhannya tetap tidak bermakna dan tidak boleh dibaca sebagai efek kausal.

**Tabel 9.** Ringkasan performa 4 *fold rolling-origin CV* (sumber: `tables/t3_rolling_cv.csv`).

| Model | MAE Rata-rata ± SD (°C) | RMSE Rata-rata ± SD (°C) | *R*² Rata-rata |
|---|---:|---:|---:|
| Mean | 4,894 ± 0,796 | 6,178 ± 0,852 | −0,031 |
| Persistence | 6,118 ± 1,274 | 7,743 ± 1,466 | −0,772 |
| Country mean | 4,596 ± 0,565 | 6,028 ± 0,795 | 0,015 |
| OLS | 4,909 ± 0,781 | 6,321 ± 0,963 | −0,079 |
| Ridge (*alpha* = 10) | 4,901 ± 0,779 | 6,306 ± 0,954 | −0,074 |

**Tabel 10.** Stabilitas koefisien standar Ridge antar-4 *fold* dan nilai model final *train+validation* (sumber: `tables/t3_coefficient_stability.csv` & `tables/t3_coefficients.csv`).

| Fitur | Rata-rata Antar-Fold | SD | Min | Max | Konsistensi Tanda | Koefisien Final (*alpha*=100) |
|---|---:|---:|---:|---:|---:|---:|
| Luas hutan (`forest_area_pct`) | −0,7925 | 0,1336 | −0,9680 | −0,6592 | 100% negatif | −0,4942 |
| Emisi CO₂ (`co2_emissions_tons_per_capita`) | −0,4252 | 0,1253 | −0,6057 | −0,3382 | 100% negatif | −0,2497 |
| Anomali suhu (`temp_anomaly_c`) | 0,2443 | 0,3513 | −0,2654 | 0,5279 | 75% positif | +0,2278 |
| Energi terbarukan (`renewable_energy_pct`) | 0,1498 | 0,0836 | 0,0543 | 0,2484 | 100% positif | +0,0770 |
| Cuaca ekstrem (`extreme_weather_events`) | −0,1493 | 0,0786 | −0,2014 | −0,0344 | 100% negatif | −0,1514 |
| Kenaikan muka laut (`sea_level_rise_mm`) | 0,1357 | 0,2161 | −0,1041 | 0,3868 | 75% positif | +0,1952 |
| Curah hujan (`rainfall_mm`) | 0,1133 | 0,0700 | 0,0295 | 0,1936 | 100% positif | +0,1515 |
| Log populasi (`log_population`) | −0,1103 | 0,0804 | −0,1680 | 0,0034 | 75% negatif | −0,0168 |

![RMSE per fold rolling-origin CV](../figures/t3_fig_07_rolling_cv.png)  
**Gambar 9.** Perbandingan RMSE antar-model pada 4 *fold rolling-origin CV* (`figures/t3_fig_07_rolling_cv.png`).

---

## 5. Pembahasan

### 5.1 Konsistensi Teoritis dan Diagnosis Hasil Nol

Hasil negatif pada pemodelan prediktif sepenuhnya konsisten dengan temuan audit kualitas data dan EDA. Ketika data mentah berasal dari proses acak atau simulasi dengan variabilitas dalam-kunci 7,78 °C dan autokorelasi lag-1 hampir nol (*r* = 0,079), tidak ada struktur sinyal temporal yang dapat dipelajari. Sesuai teori regularisasi Hoerl dan Kennard (1970), ketika prediktor tidak informatif, penalti *L*₂ pada *alpha* = 100 menyusutkan koefisien sehingga prediksi Ridge hanya berosilasi sangat kecil di sekitar rata-rata latih (rasio simpangan baku prediksi/target = 0,106). Fenomena ini juga mengonfirmasi pembedaan Shmueli (2010): asosiasi deskriptif yang lemah (*r* = 0,176 pada EDA Indonesia) maupun kestabilan tanda koefisien antar-*fold* tidak dapat diterjemahkan menjadi kemampuan prediksi *out-of-sample*.

Baseline `country_mean` memang sempat mencatat *R*² = +0,095 pada *test*, namun gagal pada *validation* (*R*² = −0,049), gagal pada *fold* 2 *rolling CV* (*R*² = −0,048), serta tidak berbeda signifikan dari Ridge pada uji Wilcoxon (*p* = 0,351) dengan interval kepercayaan *bootstrap* *R*² yang melebar melintasi nol ([−0,250; 0,306]). Dengan *n* = 44 pada himpunan uji, fluktuasi tersebut tidak dapat dijadikan bukti sinyal antarnegara yang stabil.

### 5.2 Penilaian Risiko, Privasi, Fairness, dan Batasan Penggunaan

Penilaian risiko sistematis (`docs/milestones/tugas-3/risk_assessment.md`) menunjukkan bahwa risiko privasi individu tergolong **rendah** karena seluruh baris berupa agregat negara-tahun tanpa atribut pribadi. Sebaliknya, risiko residual utama terletak pada **penyalahgunaan interpretasi** (sedang–tinggi) apabila angka koefisien atau tren dikutip tanpa konteks bahwa dataset bersifat sintetis.

Dari perspektif *fairness* (Barocas et al., 2023), model yang hampir konstan secara sistematis meremehkan anomali positif besar dan menghasilkan bias lebih tinggi pada kelompok *Lower-middle* (+3,69 °C; *n* = 6) dibanding *High* (+0,75 °C; *n* = 20). Oleh karena itu, selaras dengan kerangka manajemen risiko NIST (2023), model ini **dilarang** digunakan untuk peringatan dini iklim, alokasi anggaran atau bantuan lintas negara, perankingan kinerja lingkungan negara, maupun klaim hubungan kausal.

### 5.3 Keterbatasan dan Reproduksibilitas

Keterbatasan utama penelitian meliputi: (1) dataset sumber diindikasikan sintetis dan tidak mewakili data resmi BMKG atau NOAA; (2) cakupan hanya 15 negara dengan 20 sel panel hilang; (3) ukuran sampel *test* terbatas (*n* = 44 observasi, 15 klaster negara); (4) horizon prediksi hanya satu tahun (*t*+1) dengan model linear; dan (5) *rolling-origin CV* menggunakan `DEFAULT_ALPHA = 10,0` tetap alih-alih penyetelan ulang *alpha* di setiap *fold*.

Untuk menjamin keandalan teknis, dilakukan uji reproduksibilitas penuh pada lingkungan virtual baru (`.venv`, Python 3.13.5, Windows 11) dengan versi paket ter-pin pada `requirements.txt`. Eksekusi `python -m src.run_pipeline` (11,9 detik) dan `python -m src.run_task3` (17,1 detik) berhasil menghasilkan ulang seluruh 47 berkas tabel/JSON dengan 30 berkas identik teks 100%, 15 berkas `t3_*.csv` berselisih numerik maksimal 1,776 × 10⁻¹⁴ (presisi mesin IEEE 754), perbaikan label signifikansi Wilcoxon pada `t3_paired_tests.csv`, serta checksum SHA-256 sumber data mentah dan panel yang identik *byte-for-byte* (`docs/reproducibility_report.md`). Uji reproduksibilitas independen oleh anggota non-penulis-utama kode (Apriansyah Maulana) telah disiapkan dalam daftar periksa terstruktur dan masih menunggu konfirmasi pelaksanaannya.

---

## 6. Kesimpulan

Integrasi akuisisi data, audit kualitas, EDA, dan pemodelan regresi Ridge berbasis waktu pada panel 15 negara (2000–2023) menyimpulkan bahwa tidak terdapat bukti keterampilan prediktif *out-of-sample* untuk memprediksi anomali suhu tahun *t*+1. Pada himpunan *test*, regresi Ridge (*alpha* = 100) mencatat MAE 4,386 °C, RMSE 5,891 °C, dan *R*² = −0,052, tidak mengungguli baseline rata-rata (MAE 4,420 °C; *R*² = −0,044; *p* Wilcoxon = 0,656) dengan variasi prediksi hanya 10,6% dari variasi target. Temuan ini konsisten dengan bukti kualitas data yang mengindikasikan dataset sintetis dan dengan hasil EDA yang tidak menemukan tren maupun korelasi signifikan di Indonesia. Kontribusi penelitian ini terletak pada kejujuran pelaporan hasil negatif, kontrol ketat terhadap kebocoran data, penilaian risiko yang transparan, serta *pipeline* komputasi yang teruji dapat direproduksi ulang dari lingkungan kosong. Untuk penelitian lanjutan yang bertujuan memperoleh temuan empiris iklim nyata, dataset perlu diganti dengan sumber observasi resmi seperti BMKG, NOAA, atau World Bank serta dilengkapi desain identifikasi kausal terpisah.

---

## Deklarasi

### Kontribusi Penulis
- **Faraj Mu'afa Dhamir (2410631250011):** Desain *pipeline* akuisisi, audit kualitas data, *cleaning*, EDA, *feature engineering*, implementasi model Ridge dan baseline, evaluasi berbasis waktu, visualisasi, dokumentasi reproduksibilitas, serta penyusunan naskah awal dan akhir.
- **Apriansyah Maulana (2410631250042):** Perumusan konsep penelitian dan pertanyaan analitik (Tugas 1–2); reviu metodologi, hasil pemodelan, penilaian risiko, serta verifikasi uji reproduksibilitas mandiri *(status konfirmasi Tugas 3–4 ditandai untuk divalidasi langsung oleh anggota sebelum pengumpulan final)*.

### Konflik Kepentingan
Para penulis menyatakan tidak memiliki konflik kepentingan finansial maupun non-finansial terkait penyusunan dan publikasi artikel proyek akademik ini.

### Penggunaan Kecerdasan Buatan (AI)
Alat bantu berbasis kecerdasan buatan digunakan secara terbatas sebagai asisten pemrograman dan penyuntingan teknis untuk mengaudit konsistensi kode, memperbaiki bug interpretasi uji Wilcoxon dan pemisah baris CSV, menstandarkan dokumentasi reproduksibilitas, serta merapikan struktur penyajian artikel dan materi presentasi. Seluruh eksekusi *pipeline*, angka keluaran pada `tables/`, kesimpulan ilmiah, dan tanggung jawab akademik tetap berada sepenuhnya pada para penulis.

### Pendanaan dan Etika Data
Penelitian ini dilaksanakan dalam rangka memenuhi tugas mata kuliah Pengantar Big Data tanpa pendanaan eksternal. Dataset yang dianalisis merupakan data sekunder publik tingkat agregat negara-tahun dan tidak mengandung data pribadi individu.

### Ketersediaan Data dan Kode
Seluruh kode sumber (`src/`), data mentah terverifikasi SHA-256 (`data/raw/`), dataset olahan (`data/processed/`), tabel metrik (`tables/`), visualisasi (`figures/`), laporan uji reproduksibilitas (`docs/reproducibility_report.md`), serta naskah dan PDF artikel (`article/`) tersedia secara terbuka pada repositori GitHub Kelompok 8:
- **URL Repositori GitHub:** <https://github.com/Akufaraj/climate-change-bigdata>
- **URL Tag/Release Final:** `[PLACEHOLDER_RELEASE_FINAL — lengkapi setelah push tag final: https://github.com/Akufaraj/climate-change-bigdata/releases/tag/final]`
- **Perintah Reproduksi Utama:** `python -m venv .venv` → aktivasi → `pip install -r requirements.txt` → `python -m src.run_pipeline` → `python -m src.run_task3`.

---

## Daftar Pustaka

Barocas, S., Hardt, M., & Narayanan, A. (2023). *Fairness and Machine Learning: Limitations and Opportunities*. MIT Press.

Erta, R. A. I., Rushayati, S. B., & Kartono, A. P. (2014). *Hubungan Luas Ruang Terbuka Hijau dan Potensi Emisi CO₂ Antropogenik dengan Suhu Udara di DKI Jakarta* [Skripsi]. Institut Pertanian Bogor. *(Catatan verifikasi manual: lengkapi URL repositori IPB bila diperlukan publikasi eksternal).*

Hoerl, A. E., & Kennard, R. W. (1970). Ridge regression: Biased estimation for nonorthogonal problems. *Technometrics*, 12(1), 55–67.

Hyndman, R. J., & Athanasopoulos, G. (2021). *Forecasting: Principles and Practice* (3rd ed.). OTexts. <https://otexts.com/fpp3/>

IPCC. (2021). *Climate Change 2021: The Physical Science Basis. Contribution of Working Group I to the Sixth Assessment Report of the Intergovernmental Panel on Climate Change*. Cambridge University Press.

Kaufman, S., Rosset, S., Perlich, C., & Stitelman, O. (2012). Leakage in data mining: Formulation, detection, and avoidance. *ACM Transactions on Knowledge Discovery from Data*, 6(4), 1–21.

Mohit, B. *Climate Change Dataset — Dataset of Temperature, Emissions, and Environmental Trends (2000–2024)* [Data set]. Kaggle. <https://www.kaggle.com/datasets/bhadramohit/climatechange-dataset>

NIST. (2023). *Artificial Intelligence Risk Management Framework (AI RMF 1.0)* (NIST AI 100-1). National Institute of Standards and Technology.

Roberts, D. R., Bahn, V., Ciuti, S., Boyce, M. S., Elith, J., Guillera-Arroita, G., Hauenstein, S., Lahoz-Monfort, J. J., Schröder, B., Thuiller, W., Warton, D. I., Wintle, B. A., Hartig, F., & Dormann, C. F. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. *Ecography*, 40(8), 913–929.

Shmueli, G. (2010). To explain or to predict? *Statistical Science*, 25(3), 289–310.
