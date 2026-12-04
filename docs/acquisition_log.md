# Catatan Akuisisi Data — Tugas 2

| Atribut | Keterangan |
|---|---|
| **Judul dataset** | Climate Change Dataset - Dataset of Temperature, Emissions, and Environmental Trends (2000-2024) |
| **Penerbit** | Bhadra Mohit (Kaggle) |
| **URL sumber** | https://www.kaggle.com/datasets/bhadramohit/climatechange-dataset |
| **URL mirror yang dipakai** | https://raw.githubusercontent.com/rp-nyu/climatechange-final-ds4a/main/climate_change_dataset.csv |
| **Lisensi** | Community Data License Agreement |
| **Versi** | 1.0 |
| **Tanggal akses** | 2026-12-04 |
| **Waktu akses (UTC)** | 2026-12-04T15:05:57+00:00 |
| **Nama berkas** | `climate_change_dataset.csv` |
| **Ukuran berkas** | 53,208 byte |
| **SHA-256** | `32e1c4fb71964d68add91c1c5cfe855f0c6b275f8573c87c9e124d0d00a10cf2` |
| **Jumlah baris** | 1,000 |
| **Jumlah kolom** | 10 |
| **Negara** | 15 |
| **Rentang tahun** | 2000–2023 |
| **Duplikat baris persis** | 0 |
| **Kombinasi negara-tahun unik** | 340 dari 360 yang diharapkan |

## Parameter Akuisisi

- Mode: **unduhan berkas penuh (tanpa filter, tanpa sampling)**
- Berkas: `climate_change_dataset.csv`
- Metode HTTP: **GET**
- Catatan: Kaggle API memerlukan autentikasi (HTTP 403 tanpa kredensial); berkas diambil dari mirror publik yang memuat dataset dengan karakteristik identik. Checksum dicatat agar berkas dapat diverifikasi.

## Prinsip Integritas Data

1. Berkas mentah disimpan **apa adanya** di `data/raw/` dan tidak diedit manual.
2. Seluruh perubahan dilakukan oleh kode di `src/` sehingga dapat dijalankan ulang.
3. Checksum SHA-256 di atas dapat dipakai untuk memverifikasi bahwa berkas mentah
   tidak berubah.
4. Dataset hanya digunakan untuk latihan akademik; karakteristiknya perlu dibaca
   bersama catatan kualitas data karena indikasi data sintetis.
