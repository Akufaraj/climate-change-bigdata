# -*- coding: utf-8 -*-
"""Akuisisi data mentah Tugas 2.

Skrip ini mengunduh berkas dataset, menyimpannya tanpa perubahan ke
``data/raw/``, lalu mencatat versi, tanggal akses, parameter, ukuran,
dan checksum SHA-256 ke ``data/raw/acquisition_metadata.json``.

Jalankan dari root repositori:
    python -m src.acquire_data [--force]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import urllib.request
from datetime import datetime, timezone

import pandas as pd

from src import config


def sha256_file(path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download(url: str, destination) -> None:
    """Unduh berkas via HTTPS dan simpan byte apa adanya."""
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0 Safari/537.36"
            )
        },
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        if response.status != 200:
            raise RuntimeError(f"Unduhan gagal: HTTP {response.status}")
        with open(destination, "wb") as handle:
            shutil.copyfileobj(response, handle)


def build_metadata(path) -> dict:
    df = pd.read_csv(path, encoding="utf-8-sig")
    metadata = {
        "dataset_title": config.DATASET_TITLE,
        "publisher": config.DATASET_PUBLISHER,
        "source_url": config.DATASET_URL,
        "mirror_url": config.MIRROR_URL,
        "license": config.DATASET_LICENSE,
        "version": config.DATASET_VERSION,
        "access_date": config.ACCESS_DATE,
        "accessed_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "retrieval_parameters": {
            "mode": "unduhan berkas penuh (tanpa filter, tanpa sampling)",
            "file": config.RAW_FILENAME,
            "http_method": "GET",
            "note": (
                "Kaggle API memerlukan autentikasi (HTTP 403 tanpa kredensial); "
                "berkas diambil dari mirror publik yang memuat dataset dengan "
                "karakteristik identik. Checksum dicatat agar berkas dapat diverifikasi."
            ),
        },
        "file": {
            "name": config.RAW_FILE.name,
            "path": str(config.RAW_FILE.relative_to(config.ROOT)),
            "size_bytes": path.stat().st_size,
            "sha256": sha256_file(path),
        },
        "profile": {
            "rows": int(df.shape[0]),
            "columns": int(df.shape[1]),
            "column_names": list(df.columns),
            "countries": int(df["Country"].nunique()),
            "year_min": int(df["Year"].min()),
            "year_max": int(df["Year"].max()),
            "exact_duplicate_rows": int(df.duplicated().sum()),
            "unique_country_year": int(df.groupby(["Country", "Year"]).ngroups),
            "expected_country_year": int(
                df["Country"].nunique() * df["Year"].nunique()
            ),
        },
    }
    return metadata


def write_markdown(metadata: dict) -> None:
    profile = metadata["profile"]
    file_info = metadata["file"]
    text = f"""# Catatan Akuisisi Data — Tugas 2

| Atribut | Keterangan |
|---|---|
| **Judul dataset** | {metadata['dataset_title']} |
| **Penerbit** | {metadata['publisher']} |
| **URL sumber** | {metadata['source_url']} |
| **URL mirror yang dipakai** | {metadata['mirror_url']} |
| **Lisensi** | {metadata['license']} |
| **Versi** | {metadata['version']} |
| **Tanggal akses** | {metadata['access_date']} |
| **Waktu akses (UTC)** | {metadata['accessed_at_utc']} |
| **Nama berkas** | `{file_info['name']}` |
| **Ukuran berkas** | {file_info['size_bytes']:,} byte |
| **SHA-256** | `{file_info['sha256']}` |
| **Jumlah baris** | {profile['rows']:,} |
| **Jumlah kolom** | {profile['columns']} |
| **Negara** | {profile['countries']} |
| **Rentang tahun** | {profile['year_min']}–{profile['year_max']} |
| **Duplikat baris persis** | {profile['exact_duplicate_rows']} |
| **Kombinasi negara-tahun unik** | {profile['unique_country_year']} dari {profile['expected_country_year']} yang diharapkan |

## Parameter Akuisisi

- Mode: **{metadata['retrieval_parameters']['mode']}**
- Berkas: `{metadata['retrieval_parameters']['file']}`
- Metode HTTP: **{metadata['retrieval_parameters']['http_method']}**
- Catatan: {metadata['retrieval_parameters']['note']}

## Prinsip Integritas Data

1. Berkas mentah disimpan **apa adanya** di `data/raw/` dan tidak diedit manual.
2. Seluruh perubahan dilakukan oleh kode di `src/` sehingga dapat dijalankan ulang.
3. Checksum SHA-256 di atas dapat dipakai untuk memverifikasi bahwa berkas mentah
   tidak berubah.
4. Dataset hanya digunakan untuk latihan akademik; karakteristiknya perlu dibaca
   bersama catatan kualitas data karena indikasi data sintetis.
"""
    path = config.DOCS_DIR / "acquisition_log.md"
    path.write_text(text, encoding="utf-8")
    print(f"[acquire] catatan akuisisi ditulis: {path.relative_to(config.ROOT)}")


def main(force: bool = False) -> dict:
    config.ensure_dirs()

    if config.RAW_FILE.exists() and not force:
        print(
            f"[acquire] berkas mentah sudah ada, unduhan dilewati: "
            f"{config.RAW_FILE.relative_to(config.ROOT)}"
        )
    else:
        print(f"[acquire] mengunduh dataset dari mirror publik ...")
        download(config.MIRROR_URL, config.RAW_FILE)
        print(
            f"[acquire] tersimpan: {config.RAW_FILE.relative_to(config.ROOT)} "
            f"({config.RAW_FILE.stat().st_size:,} byte)"
        )

    metadata = build_metadata(config.RAW_FILE)
    config.ACQUISITION_JSON.write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    write_markdown(metadata)

    print(f"[acquire] SHA-256: {metadata['file']['sha256']}")
    print(
        f"[acquire] profil: {metadata['profile']['rows']:,} baris x "
        f"{metadata['profile']['columns']} kolom, "
        f"{metadata['profile']['countries']} negara, "
        f"{metadata['profile']['year_min']}-{metadata['profile']['year_max']}"
    )
    return metadata


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Akuisisi data Tugas 2")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Unduh ulang walaupun berkas mentah sudah ada",
    )
    args = parser.parse_args()
    main(force=args.force)
