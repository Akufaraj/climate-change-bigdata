# -*- coding: utf-8 -*-
"""Menjalankan seluruh pipeline Tugas 2 dari awal sampai laporan PDF.

Urutan tahap:
    1. akuisisi data mentah (unduh bila belum ada),
    2. profiling kualitas data,
    3. cleaning, integrasi, dan transformasi,
    4. exploratory data analysis,
    5. pembangunan laporan PDF.

Jalankan dari root repositori:
    python -m src.run_pipeline

Gunakan ``--force-download`` untuk mengunduh ulang berkas mentah.
Berkas mentah tidak pernah ditimpa oleh tahap lain.
"""
from __future__ import annotations

import argparse
import time

from src import acquire_data, build_report, clean_transform, eda, profile_data


def run(force_download: bool = False) -> None:
    stages = [
        ("akuisisi", lambda: acquire_data.main(force=force_download)),
        ("profiling", profile_data.main),
        ("cleaning", clean_transform.main),
        ("eda", eda.main),
        ("laporan", build_report.main),
    ]
    started = time.perf_counter()
    for index, (name, function) in enumerate(stages, start=1):
        print(f"\n=== Tahap {index}/{len(stages)}: {name} ===")
        stage_started = time.perf_counter()
        function()
        elapsed = time.perf_counter() - stage_started
        print(f"=== Selesai: {name} ({elapsed:.1f} detik) ===")
    total = time.perf_counter() - started
    print(f"\nPipeline selesai dalam {total:.1f} detik.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Pipeline Tugas 2 Pengantar Big Data")
    parser.add_argument(
        "--force-download",
        action="store_true",
        help="Unduh ulang berkas mentah walaupun sudah tersedia",
    )
    args = parser.parse_args()
    run(force_download=args.force_download)


if __name__ == "__main__":
    main()
