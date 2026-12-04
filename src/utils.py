# -*- coding: utf-8 -*-
"""Utilitas kecil yang dipakai lintas skrip pipeline."""
from __future__ import annotations

import json
import math
from pathlib import Path

import pandas as pd


def is_missing(value) -> bool:
    if value is None:
        return True
    if isinstance(value, float) and math.isnan(value):
        return True
    try:
        return bool(pd.isna(value))
    except (TypeError, ValueError):
        return False


def fmt_num(value, digits: int = 4) -> str:
    """Format angka untuk tabel Markdown/PDF."""
    if is_missing(value):
        return "-"
    if isinstance(value, bool):
        return "Ya" if value else "Tidak"
    if isinstance(value, (int,)) and not isinstance(value, bool):
        return f"{value:,}"
    if isinstance(value, float):
        if value == 0:
            return "0"
        if abs(value) >= 1000:
            return f"{value:,.2f}"
        if abs(value) < 0.001:
            return f"{value:.2e}"
        text = f"{value:.{digits}f}".rstrip("0").rstrip(".")
        return text if text not in ("", "-0") else "0"
    return str(value)


def md_table(df: pd.DataFrame, digits: int = 4) -> str:
    """Ubah DataFrame menjadi tabel Markdown tanpa dependensi tabulate."""
    if df is None or len(df) == 0:
        return "_(tidak ada data)_"
    columns = [str(c) for c in df.columns]
    year_columns = {
        c for c in df.columns if str(c).strip().lower() in {"tahun", "year"}
    }
    lines = [
        "| " + " | ".join(columns) + " |",
        "| " + " | ".join(["---"] * len(columns)) + " |",
    ]
    for _, row in df.iterrows():
        cells = []
        for column, value in zip(df.columns, row):
            if column in year_columns and not is_missing(value):
                text = str(int(value))
            else:
                text = fmt_num(value, digits=digits)
            cells.append(text.replace("|", "\\|"))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def save_json(data: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False, default=str),
        encoding="utf-8",
    )
