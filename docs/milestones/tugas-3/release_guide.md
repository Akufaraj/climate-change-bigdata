# Panduan Rilis dan Tag `tugas-3`

Dokumen ini menjelaskan cara menerbitkan Tugas 3 sebagai tag/release GitHub
**tanpa menghilangkan riwayat atau hasil Tugas 2**.

> **Penting.** Arsip ZIP yang menjadi sumber proyek ini **tidak memuat folder
> `.git`**. Karena itu riwayat Git asli tidak dapat direkonstruksi dari ZIP, dan
> riwayat palsu tidak boleh dibuat. Jalankan langkah di bawah pada **clone
> repositori asli** (<https://github.com/Akufaraj/climate-change-bigdata>) yang
> sudah berisi riwayat Tugas 1–2. Bila clone belum ada, clone ulang lalu salin
> perubahan dari folder kerja ini.

## 1. Prasyarat

- Git terpasang dan sudah terautentikasi ke GitHub.
- Clone repositori asli tersedia.
- Perubahan Tugas 3 sudah disalin ke clone tersebut.
- `task-3-lms.pdf` **tidak** disalin ke repositori (lihat `.gitignore`).

## 2. Verifikasi sebelum commit

Jalankan dari root clone:

```bash
git status
git log --oneline -5
```

Pastikan:

1. Tag `tugas-2` masih ada: `git tag -l "tugas-*"`.
2. Tidak ada perubahan tak terduga pada data mentah atau hasil Tugas 2:
   `git status -- data/raw data/processed/climate_change_country_year.csv`.
3. Berkas instruksi LMS tidak ikut: `git status --ignored | grep -i lms`.
4. Pipeline berjalan dari kondisi bersih:

```bash
python -m src.run_task3
```

5. Dua PDF laporan ada dan dapat dibuka:
   - `docs/milestones/tugas-3/Tugas3_2410631250011_Faraj Mu'afa Dhamir_Kelompok8.pdf`
   - `docs/milestones/tugas-3/Tugas3_2410631250042_Apriansyah Maulana_Kelompok8.pdf`

## 3. Stage dan commit

```bash
git add README.md requirements.txt src/task3_*.py src/run_task3.py
git add data/processed/task3_modeling_dataset.csv
git add tables/t3_*.csv tables/t3_summary.json tables/t3_data_version.json
git add figures/t3_fig_*.png
git add docs/draft_artikel_metode_hasil.md
git add docs/milestones/tugas-3/
git status
```

Periksa `git status` sekali lagi, lalu:

```bash
git commit -m "Tugas 3: regresi ridge, evaluasi berbasis waktu, dan penilaian risiko"
```

Commit ini **menambahkan** artefak Tugas 3; commit Tugas 2 tetap utuh di
riwayat.

## 4. Buat tag anotasi

```bash
git tag -a tugas-3 -m "Tugas 3 - Analisis lanjutan, evaluasi, dan penilaian risiko"
git tag -l "tugas-*"
git show tugas-3 --stat
```

Tag `tugas-2` tidak berubah. Jangan memakai `git tag -f` pada tag lama.

## 5. Push commit dan tag

```bash
git push origin main
git push origin tugas-3
```

Bila branch utama bernama `master`, ganti `main` sesuai branch aktual:

```bash
git branch --show-current
```

## 6. Buat release GitHub

1. Buka <https://github.com/Akufaraj/climate-change-bigdata/releases/new>.
2. Pilih tag **`tugas-3`**.
3. Judul: `Tugas 3 — Analisis Lanjutan, Evaluasi, dan Penilaian Risiko`.
4. Deskripsi singkat (contoh):

```text
Metode: regresi ridge untuk prediksi anomali suhu t+1.
Split berbasis waktu: train 2001–2017, validation 2018–2020, test 2021–2023.
Hasil test: MAE 4,386 °C; RMSE 5,891 °C; R² −0,052.
Kesimpulan: tidak ada bukti keterampilan prediktif out-of-sample.
Dataset diindikasikan sintetis; hasil bukan klaim empiris atau kausal.
```

5. Publikasikan release.
6. Salin URL release dan tempelkan ke README serta laporan bila diperlukan.

## 7. Verifikasi setelah rilis

```bash
git fetch --tags
git tag -l "tugas-*"
git ls-remote --tags origin
```

Periksa di browser:

- <https://github.com/Akufaraj/climate-change-bigdata/releases/tag/tugas-2>
  masih dapat diakses.
- <https://github.com/Akufaraj/climate-change-bigdata/releases/tag/tugas-3>
  menampilkan artefak Tugas 3.
- <https://github.com/Akufaraj/climate-change-bigdata/tree/tugas-2> masih utuh.

## 8. Kesalahan umum

| Masalah | Penyebab | Solusi |
|---|---|---|
| Tag `tugas-3` sudah ada | Tag dibuat sebelumnya | `git tag -d tugas-3` lalu buat ulang **hanya** jika tag belum di-push; jika sudah di-push, gunakan `git push origin :refs/tags/tugas-3` dengan hati-hati |
| `task-3-lms.pdf` ikut ter-stage | Berkas disalin ke repo | `git restore --staged task-3-lms.pdf`; pastikan masuk `.gitignore` |
| Riwayat Tugas 2 hilang | Clone baru tanpa riwayat, lalu `--force` | Jangan `push --force`; pulihkan dari clone asli |
| PDF tidak ada di tag | Folder `docs/milestones/tugas-3/` tidak di-stage | `git add docs/milestones/tugas-3/` lalu commit ulang sebelum tag |
| Data Tugas 2 berubah | Pipeline Tugas 3 menimpa berkas | Kembalikan dari git: `git checkout -- data/processed/climate_change_country_year.csv` |

## 9. Checklist pengumpulan LMS

- [ ] Dua PDF laporan ada dan berisi identitas masing-masing anggota.
- [ ] URL release `tugas-3` sudah dibuat dan dapat diakses.
- [ ] URL yang sama dicantumkan setiap anggota pada unggahan LMS.
- [ ] `task-3-lms.pdf` tidak ada di repositori atau ZIP.
- [ ] Data mentah dan hasil Tugas 2 tidak berubah.
- [ ] README menjelaskan cara menjalankan Tugas 3 dan lokasi hasil.
- [ ] Tabel kontribusi Tugas 3 sudah dikonfirmasi kedua anggota.
