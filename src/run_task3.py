# -*- coding: utf-8 -*-
"""Menjalankan seluruh pipeline Tugas 3 dari data Tugas 2 sampai laporan PDF.

Urutan tahap:
    1. feature engineering dan pembentukan dataset modeling,
    2. baseline, model Ridge, tuning, evaluasi, dan analisis stabilitas,
    3. visualisasi hasil,
    4. laporan PDF dan draf artikel.

Jalankan dari root repositori:
    python -m src.run_task3

Pipeline ini tidak mengubah data mentah maupun hasil preprocessing Tugas 2.
"""
from __future__ import annotations

import time

from src import task3_features, task3_figures, task3_models, task3_report


def run() -> None:
    stages = [
        ("feature engineering", task3_features.main),
        ("model dan evaluasi", task3_models.main),
        ("visualisasi", task3_figures.main),
        ("laporan dan artikel", task3_report.main),
    ]
    started = time.perf_counter()
    for index, (name, function) in enumerate(stages, start=1):
        print(f"\n=== Tahap {index}/{len(stages)}: {name} ===")
        stage_started = time.perf_counter()
        function()
        elapsed = time.perf_counter() - stage_started
        print(f"=== Selesai: {name} ({elapsed:.1f} detik) ===")
    total = time.perf_counter() - started
    print(f"\nPipeline Tugas 3 selesai dalam {total:.1f} detik.")


def main() -> None:
    run()


if __name__ == "__main__":
    main()
