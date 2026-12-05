# Draf Bagian Artikel: Metode Analitik dan Hasil

> Draf ini dihasilkan dari eksperimen Tugas 3 yang benar-benar dijalankan.
> Angka diambil dari `tables/t3_summary.json`. Dataset diindikasikan sintetis;
> seluruh pernyataan bersifat metodologis, bukan klaim empiris tentang iklim.

## 3. Metode Analitik

### 3.1 Desain Penelitian

Penelitian ini menggunakan pendekatan prediktif kuantitatif dengan unit analisis
negara-tahun. Target adalah anomali suhu negara pada tahun berikutnya
(`target_temp_anomaly_next`), yaitu suhu tahun *t*+1 dikurangi rata-rata suhu
negara 2000–2004. Fitur berasal dari tahun *t* dan mencakup anomali suhu tahun
berjalan, emisi CO2 per kapita, pangsa energi terbarukan, luas hutan, curah
hujan, kenaikan muka laut, kejadian cuaca ekstrem, dan log populasi. Desain ini
menguji keterampilan prediksi satu langkah ke depan, bukan hubungan kausal.

Dataset modeling berisi 306 observasi dari 15 negara.
Sebanyak 15 baris tahun terakhir tidak memiliki *t*+1 dan 19 baris terlibat celah
tahun tidak berurutan; keduanya dikeluarkan agar horizon tetap satu tahun. Tidak
ada imputasi. Pembagian data dilakukan berdasarkan tahun target: train
2001–2017, validation
2018–2020, dan test
2021–2023.

### 3.2 Model dan Baseline

Model utama adalah regresi ridge dengan standardisasi fitur. Ridge dipilih karena
target kontinu, jumlah observasi terbatas, dan antarvariabel lingkungan saling
berkorelasi. Penalti L2 menyusutkan koefisien dan mengurangi varians. Baseline
yang dibandingkan adalah rata-rata training, persistence (anomali tahun berjalan),
rata-rata per negara, dan OLS tanpa regularisasi. Alpha diuji pada grid
0,01, 0,10, 1,00, 10,00, 100,00, 1.000,00 dan dipilih hanya dari validation.

### 3.3 Evaluasi

Metrik utama adalah MAE, RMSE, R², bias, korelasi prediksi–aktual, dan skill
terhadap baseline rata-rata. Ketidakpastian diestimasi dengan cluster bootstrap
per negara (1000 replikasi). Perbandingan model memakai uji Wilcoxon
berpasangan pada error absolut. Stabilitas diperiksa dengan rolling-origin CV
empat fold dan koefisien antar-fold. Seluruh proses memakai seed 42
dan versi data panel-tugas2-1.0.

## 4. Hasil dan Pembahasan

### 4.1 Hasil Utama

Alpha terpilih adalah 100. Pada test, Ridge mencapai MAE
4,39 °C, RMSE 5,89 °C, dan R²
-0,052. Baseline rata-rata mencapai MAE 4,42 °C,
RMSE 5,87 °C, dan R² -0,044. Skill Ridge
terhadap baseline rata-rata adalah -0,008, sehingga
model tidak memberikan perbaikan yang berarti.

Rasio simpangan baku prediksi terhadap target hanya
0,106. Model hampir konstan dan mengandalkan
rata-rata. Baseline persistence lebih buruk (MAE 6,12 °C;
R² -0,668), konsisten dengan autokorelasi lag-1 pooled
yang lemah (r = 0,079; p = 0,166).
Tidak ada negara dengan autokorelasi lag-1 signifikan pada alpha 0,05.

### 4.2 Error Analysis

Error Ridge terkonsentrasi pada negara dengan anomali aktual besar. MAE tertinggi
terjadi pada Mexico (7,60 °C), Russia
(6,83 °C), dan UK (6,57 °C);
terendah pada Argentina (1,35 °C). Dengan 2–3
observasi per negara, ranking ini tidak stabil dan tidak boleh ditafsirkan sebagai
kualitas model per negara.

Bias test Ridge adalah +1,16 °C,
artinya model cenderung meremehkan anomali positif pada periode test. Pada segmen
pendapatan, MAE relatif seimbang (High 4,27; Upper-middle 4,48; Lower-middle
4,47 °C), tetapi bias Lower-middle +3,69 °C lebih besar daripada High +0,75 °C.
Dengan n = 6 untuk Lower-middle, ini adalah indikasi awal ketidakseimbangan error,
bukan bukti diskriminasi.

### 4.3 Stabilitas

Rolling-origin CV menunjukkan peringkat model berubah antar-fold. Ridge memiliki
RMSE rata-rata 6,31 ± 0,95 °C, baseline rata-rata 6,18 ± 0,85 °C, country mean
6,03 ± 0,80 °C, dan persistence 7,74 ± 1,47 °C. Ridge tidak konsisten unggul.
Koefisien luas hutan dan CO2 konsisten negatif di empat fold, tetapi besarannya
berubah dan model tetap tidak memiliki keterampilan prediktif. Koefisien tersebut
adalah asosiasi, bukan efek kausal.

### 4.4 Perbandingan dengan Teori

Hasil ini sejalan dengan teori regularisasi (Hoerl & Kennard, 1970): ketika sinyal
lemah, penalti L2 menyusutkan koefisien dan prediksi mendekati rata-rata. Hasil
juga konsisten dengan pembedaan menjelaskan versus memprediksi (Shmueli, 2010);
korelasi EDA r = 0,176 tidak otomatis menjadi keterampilan out-of-sample. Karena
autokorelasi lemah, persistence tidak tepat (Hyndman & Athanasopoulos, 2021).
Split berbasis waktu dan pemisahan validation/test mengikuti rekomendasi evaluasi
data temporal (Roberts et al., 2017) dan kontrol kebocoran (Kaufman et al., 2012).

### 4.5 Implikasi dan Keterbatasan

Tidak ada bukti bahwa indikator lingkungan pada dataset ini dapat memprediksi
anomali suhu tahun berikutnya. Model tidak layak dipakai untuk kebijakan,
peringatan dini, atau perankingan negara. Dataset diindikasikan sintetis, hanya
mencakup 15 negara, dan tidak memiliki desain kausal. Penelitian lanjutan
memerlukan data resmi, validasi eksternal, horizon yang lebih panjang, dan desain
identifikasi kausal yang terpisah.

## 5. Kesimpulan Bagian Metode dan Hasil

Regresi ridge dengan split berbasis waktu tidak mengungguli baseline rata-rata.
R² test negatif dan simpangan baku prediksi hanya sekitar 10,6% dari target.
Kesimpulan yang dapat dipertanggungjawabkan adalah bahwa dataset ini tidak
mengandung sinyal prediktif yang cukup untuk pemodelan suhu tahun berikutnya.
Kontribusi utama bukanlah prediksi iklim, melainkan benchmark evaluasi yang jujur,
kontrol kebocoran, dan penilaian risiko yang transparan.
