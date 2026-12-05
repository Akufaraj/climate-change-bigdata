# Penilaian Risiko, Privasi, Keamanan, dan Fairness — Tugas 3

**Proyek:** Prediksi anomali suhu tahun berikutnya dengan regresi ridge
**Kelompok:** Kelompok 8 — Pengantar Big Data
**Versi eksperimen:** `t3-1.0`
**Versi data:** `panel-tugas2-1.0`
**Tanggal:** 5 Desember 2026

> **Peringatan utama.** Dataset diindikasikan sintetis dan hasil model tidak
> memiliki keterampilan prediktif out-of-sample. Dokumen ini menilai risiko
> penggunaan hasil, bukan mengklaim model layak dioperasikan. Tidak ada klaim
> kausal dan tidak ada klaim empiris tentang iklim.

## 1. Ringkasan Eksekutif

Risiko terbesar proyek ini bukan kesalahan prediksi operasional, karena model
tidak dioperasikan, melainkan **interpretasi berlebihan** terhadap output
akademik. Model Ridge menyusut mendekati rata-rata (rasio simpangan baku
prediksi/target 0,106) dan R² test negatif (−0,052). Jika angka ini dikutip
tanpa konteks, pembaca dapat menyimpulkan adanya sinyal iklim yang sebenarnya
tidak ada.

| Aspek | Tingkat risiko residual | Alasan singkat |
|---|---|---|
| Privasi individu | Rendah | Data agregat negara-tahun, tanpa atribut pribadi |
| Keamanan/integritas berkas | Sedang | Tanpa kontrol akses, tanda tangan, atau audit log |
| Bias dan fairness | Sedang | Cakupan 15 negara, error tidak merata, n segmen kecil |
| Penyalahgunaan interpretasi | Sedang–tinggi | Risiko utama; model mudah dikutip sebagai bukti iklim |
| Kausalitas | Tinggi bila disalahartikan | Tidak ada desain identifikasi kausal |
| Kualitas data | Tinggi | Indikasi sintetis dan inkonsistensi domain |

**Kesimpulan:** residual risk keseluruhan **sedang**, dengan syarat seluruh
peringatan dipertahankan dan model tidak dipakai untuk keputusan nyata.

## 2. Konteks Penggunaan

### 2.1 Penggunaan yang dimaksud

- Latihan metodologis mata kuliah Pengantar Big Data.
- Demonstrasi alur feature engineering, baseline, evaluasi berbasis waktu,
  error analysis, dan penilaian risiko.
- Bahan pembelajaran tentang batas klaim prediktif dan kausal.

### 2.2 Penggunaan yang dilarang

1. Peringatan dini iklim atau rekomendasi kebijakan.
2. Alokasi anggaran, bantuan, atau sumber daya lintas negara/kelompok.
3. Perankingan negara berdasarkan prediksi atau koefisien model.
4. Klaim kausal bahwa luas hutan, CO2, atau variabel lain “menyebabkan”
   perubahan suhu.
5. Ekstrapolasi ke 2024–2030 tanpa data dan validasi baru.
6. Menyajikan dataset sintetis sebagai data resmi BMKG, NOAA, atau World Bank.
7. Klaim kondisi iklim lokal yang tidak terwakili oleh 15 negara.

## 3. Privasi

| Pertanyaan | Jawaban |
|---|---|
| Apakah ada data pribadi? | Tidak. Unit data adalah negara-tahun. |
| Apakah ada lokasi presisi? | Tidak. Hanya level negara. |
| Apakah ada atribut sensitif? | Tidak ada data individu, kesehatan, atau keuangan. |
| Risiko re-identifikasi individu | Sangat rendah. |
| Risiko pengenalan negara | Sedang; nilai tidak wajar dapat membuat satu negara mudah dikenali. |

**Penilaian:** risiko privasi **rendah**. Mitigasi yang sudah ada: hanya
agregat yang dilaporkan, tidak ada data mentah tingkat individu, dan tidak ada
API publik. Meski demikian, pelaporan tetap menghindari menyebut data sebagai
“kondisi nyata” suatu negara.

## 4. Keamanan dan Integritas Data

| Risiko | Wujud | Mitigasi | Residual |
|---|---|---|---|
| Berkas tertukar/berubah | Dataset mentah dan panel dapat dimodifikasi tanpa jejak | SHA-256 di `tables/t3_data_version.json`; pemisahan `data/raw` dan `data/processed` | Rendah–sedang |
| Tidak ada kontrol akses | Repositori publik; siapa pun dapat menyalin/mengubah fork | Version control dan review; tidak ada kredensial di repositori | Rendah |
| Tidak ada tanda tangan digital | Integritas bergantung pada checksum, bukan tanda tangan | Checksum dan commit history | Sedang |
| Tidak ada audit log akses | Tidak ada catatan siapa membaca/mengubah | Di luar cakupan tugas | Sedang |
| Data drift | Tidak ada pemantauan distribusi | Tidak dioperasikan; tidak relevan saat ini | Rendah |
| Injeksi input | Tidak ada layanan/API | Tidak ada permukaan serang | Rendah |

**Penilaian:** risiko keamanan **rendah–sedang**. Yang perlu diperbaiki bila
proyek dilanjutkan: kontrol akses tulis, review perubahan data, dan pemisahan
kredensial.

## 5. Bias dan Fairness

### 5.1 Sumber bias

| Jenis | Wujud dalam proyek | Dampak |
|---|---|---|
| Coverage | Hanya 15 negara; Indonesia satu-satunya ASEAN; tidak ada negara berpendapatan rendah | Tidak representatif global |
| Selection | Data dari mirror Kaggle; tidak ada protokol sampling | Proses pemilihan negara/tahun tidak diketahui |
| Measurement | Tidak ada dokumentasi sumber, satuan, atau metode pengukuran | Nilai tidak dapat diverifikasi |
| Aggregation | Mean dari baris dengan kunci ganda | Informasi hilang; mean tidak stabil |
| Missingness | 20 negara-tahun hilang; Indonesia 2013 dan 2017 | Panel tidak seimbang |
| Temporal | Hanya 2000–2023 | Tidak dapat mengevaluasi perubahan rezim |
| Model | Prediksi menyusut ke rata-rata; error besar pada anomali ekstrem | Negara dengan anomali besar paling dirugikan |
| Synthetic | Indikasi kuat data sintetis/acak | Tidak ada makna empiris |

### 5.2 Fairness kuantitatif (test Ridge)

| Segmen | n | MAE (°C) | Bias (°C) |
|---|---:|---:|---:|
| Pendapatan High | 20 | 4,27 | +0,75 |
| Pendapatan Upper-middle | 18 | 4,48 | +0,78 |
| Pendapatan Lower-middle | 6 | 4,47 | +3,69 |
| Region Amerika Utara | 9 | 5,21 | +4,33 |
| Region Afrika | 3 | 6,29 | −6,29 |
| Region Eurasia | 3 | 6,83 | +1,50 |
| Region Eropa | 8 | 4,69 | +0,62 |
| Region Asia | 12 | 3,63 | +0,80 |
| Region Amerika Selatan | 6 | 2,07 | +1,98 |
| Region Oseania | 3 | 4,42 | +0,02 |

MAE antarkelompok pendapatan relatif seimbang, tetapi **bias** kelompok
Lower-middle (+3,69 °C) jauh lebih besar daripada High (+0,75 °C). Artinya pada
periode test model lebih banyak meremehkan anomali negara lower-middle. Dengan
n = 6 dan tanpa pemodelan level negara, ini adalah **indikasi awal
ketidakseimbangan error**, bukan bukti diskriminasi statistik.

Error per negara juga sangat timpang: Mexico 7,60 °C, Russia 6,83 °C, UK
6,57 °C, sedangkan Argentina 1,35 °C dan Germany 1,65 °C (n = 2–3 per negara).
Perbedaan ini terutama mencerminkan besarnya anomali aktual pada tahun test,
bukan kualitas model per negara.

**Penilaian:** risiko fairness **sedang**. Model yang hampir konstan akan paling
merugikan negara dengan anomali ekstrem. Karena itu model tidak boleh dipakai
untuk alokasi sumber daya atau perankingan.

## 6. Pihak Terdampak

| Pihak | Dampak potensial |
|---|---|
| Populasi 15 negara dalam dataset | Representasi tidak akurat bila hasil diklaim sebagai kondisi nyata |
| Pembuat kebijakan | Dapat salah membaca output sebagai dasar alokasi |
| Peneliti yang mengutip | Risiko mengutip angka tanpa konteks sintetis |
| Mahasiswa | Dapat meniru pipeline tanpa memahami batas klaim |
| Negara tidak terwakili (berpendapatan rendah, pulau kecil) | Tidak terwakili; kebijakan berbasis model ini akan bias |
| Masyarakat lokal | Tidak terlibat; tidak ada data lokal |

Karena model tidak dioperasikan, dampak paling mungkin adalah **kesalahpahaman**,
bukan kerugian langsung.

## 7. Matriks Risiko

Skala kemungkinan/dampak: Rendah–Sedang–Tinggi.

| Risiko | Kemungkinan | Dampak | Mitigasi | Residual |
|---|---|---|---|---|
| Interpretasi kausal | Tinggi | Tinggi | Peringatan eksplisit; larangan klaim kausal | Sedang |
| Data sintetis dianggap riil | Tinggi | Tinggi | Label sintetis di sampul, ringkasan, kesimpulan | Sedang |
| Perankingan negara | Sedang | Sedang | Tidak menampilkan ranking sebagai rekomendasi | Sedang |
| Kebocoran data | Rendah | Tinggi | Split waktu, scaler dalam pipeline, validation terpisah | Rendah |
| Integritas berkas | Sedang | Sedang | SHA-256, version control, review | Rendah–sedang |
| Bias coverage | Tinggi | Sedang | Dinyatakan sebagai keterbatasan | Sedang |
| Fairness alokasi | Rendah | Tinggi | Model tidak dipakai untuk alokasi | Rendah |
| Penyalahgunaan eksternal | Sedang | Tinggi | Disclaimer, tidak ada API publik, lisensi | Sedang |
| Overfitting | Rendah | Sedang | Regularisasi, validation, rolling CV | Rendah |
| Ekstrapolasi temporal | Sedang | Tinggi | Batas periode 2000–2023 dinyatakan | Sedang |

## 8. Mitigasi yang Sudah Diterapkan

1. **Peringatan sintetis** pada sampul laporan dan ringkasan eksekutif.
2. **Pemisahan tegas** klaim prediktif dan kausal di seluruh laporan.
3. **Split berbasis waktu** dan pemisahan validation/test untuk mencegah
   kebocoran.
4. **Alpha hanya dari validation**; test dievaluasi sekali.
5. **Cluster bootstrap** per negara untuk ketidakpastian.
6. **Pelaporan error per segmen** agar ketimpangan tidak tersembunyi.
7. **Checksum SHA-256** dan versi data di `tables/t3_data_version.json`.
8. **Tidak ada API atau layanan publik** yang mengekspos model.
9. **Rekomendasi eksplisit** agar model tidak dipakai untuk kebijakan.

## 9. Residual Risk dan Rekomendasi

Residual risk keseluruhan: **sedang**.

Rekomendasi bila proyek dilanjutkan:

1. Ganti data dengan sumber resmi (BMKG, NOAA, World Bank) dan dokumentasikan
   protokol sampling.
2. Tambahkan validasi eksternal dan uji sensitivitas terhadap definisi target.
3. Desain identifikasi kausal terpisah bila tujuan berubah dari prediksi ke
   atribusi.
4. Tambahkan model card ringkas (tujuan, data, metrik, batas, larangan pakai).
5. Terapkan kontrol akses dan review perubahan data.
6. Perluas cakupan negara, terutama negara berpendapatan rendah dan negara
   pulau kecil.
7. Evaluasi fairness dengan ukuran sampel yang memadai sebelum membuat klaim.

## 10. Pernyataan Penutup

Model pada proyek ini **tidak layak** dipakai untuk kebijakan, peringatan dini,
perankingan negara, atau klaim kausal. Nilai proyek terletak pada transparansi
evaluasi dan kesediaan melaporkan hasil nol apa adanya. Setiap penggunaan di
masa depan wajib menyertakan konteks sintetis, batas periode, dan larangan
interpretasi kausal.
