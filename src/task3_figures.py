# -*- coding: utf-8 -*-
"""Visualisasi hasil eksperimen Tugas 3.

Semua gambar disimpan di ``figures/`` dengan prefiks ``t3_`` agar tidak
menimpa visualisasi Tugas 2. Angka yang ditampilkan berasal dari tabel hasil
``t3_*`` dan ``t3_summary.json``.

Jalankan dari root repositori:
    python -m src.task3_figures
"""
from __future__ import annotations

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src import config, task3_config as t3

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.titlesize": 11.5,
        "axes.titleweight": "bold",
        "axes.labelsize": 9.5,
        "axes.grid": True,
        "grid.alpha": 0.25,
        "grid.linestyle": "-",
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "legend.frameon": False,
    }
)

BLUE = "#1f4e79"
RED = "#c00000"
GREEN = "#2e7d32"
ORANGE = "#ed7d31"
PURPLE = "#7030a0"
GRAY = "#7f7f7f"

MODEL_COLORS = {
    "mean": GRAY,
    "persistence": ORANGE,
    "country_mean": GREEN,
    "ols": PURPLE,
    "ridge": BLUE,
}

MODEL_LABELS = {
    "mean": "Rata-rata training",
    "persistence": "Persistence",
    "country_mean": "Rata-rata negara",
    "ols": "OLS",
    "ridge": "Ridge",
}

FEATURE_LABELS = t3.FEATURE_LABELS


def save(fig, name: str) -> None:
    path = config.FIG_DIR / name
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("Gambar disimpan:", path)


def load() -> dict:
    summary = json.loads(t3.SUMMARY_JSON.read_text(encoding="utf-8"))
    return {
        "data": pd.read_csv(t3.MODELING_FILE, encoding="utf-8-sig"),
        "metrics": pd.read_csv(
            config.TABLE_DIR / "t3_metrics.csv", encoding="utf-8-sig"
        ),
        "predictions": pd.read_csv(
            config.TABLE_DIR / "t3_predictions_test.csv", encoding="utf-8-sig"
        ),
        "rolling": pd.read_csv(
            config.TABLE_DIR / "t3_rolling_cv.csv", encoding="utf-8-sig"
        ),
        "alpha": pd.read_csv(
            config.TABLE_DIR / "t3_alpha_sensitivity.csv", encoding="utf-8-sig"
        ),
        "coefficients": pd.read_csv(
            config.TABLE_DIR / "t3_coefficients.csv", encoding="utf-8-sig"
        ),
        "stability": pd.read_csv(
            config.TABLE_DIR / "t3_coefficient_stability.csv", encoding="utf-8-sig"
        ),
        "res_country": pd.read_csv(
            config.TABLE_DIR / "t3_residual_by_country.csv", encoding="utf-8-sig"
        ),
        "res_income": pd.read_csv(
            config.TABLE_DIR / "t3_residual_by_income.csv", encoding="utf-8-sig"
        ),
        "res_region": pd.read_csv(
            config.TABLE_DIR / "t3_residual_by_region.csv", encoding="utf-8-sig"
        ),
        "lag": pd.read_csv(
            config.TABLE_DIR / "t3_lag_autocorrelation.csv", encoding="utf-8-sig"
        ),
        "summary": summary,
    }


def fig_target_distribution(data: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.2), gridspec_kw={"width_ratios": [1.5, 1]})
    order = ["train", "validation", "test"]
    colors = {"train": GRAY, "validation": ORANGE, "test": RED}
    for split in order:
        subset = data[data["split"] == split][t3.TARGET_COLUMN]
        axes[0].hist(
            subset,
            bins=18,
            alpha=0.55 if split != "test" else 0.75,
            color=colors[split],
            label=f"{split} (n={len(subset)})",
            edgecolor="white",
            linewidth=0.5,
        )
    axes[0].axvline(0, color="black", linewidth=1, linestyle=":")
    axes[0].set_xlabel("Anomali suhu tahun berikutnya (°C)")
    axes[0].set_ylabel("Frekuensi")
    axes[0].set_title("Distribusi target menurut split")
    axes[0].legend()

    box_data = [data.loc[data["split"] == split, t3.TARGET_COLUMN] for split in order]
    box = axes[1].boxplot(
        box_data,
        tick_labels=["Train", "Validation", "Test"],
        patch_artist=True,
        widths=0.55,
    )
    for patch, split in zip(box["boxes"], order):
        patch.set_facecolor(colors[split])
        patch.set_alpha(0.55)
    axes[1].axhline(0, color="black", linewidth=1, linestyle=":")
    axes[1].set_ylabel("Anomali suhu (°C)")
    axes[1].set_title("Sebaran target per split")
    fig.suptitle(
        "Target eksperimen: anomali suhu t+1 (negara-tahun)",
        fontsize=12.5,
        fontweight="bold",
        y=1.02,
    )
    fig.tight_layout()
    save(fig, "t3_fig_01_distribusi_target.png")


def fig_lag_scatter(data: pd.DataFrame, lag: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(8.0, 5.6))
    colors = {"train": GRAY, "validation": ORANGE, "test": RED}
    for split in ["train", "validation", "test"]:
        subset = data[data["split"] == split]
        ax.scatter(
            subset["temp_anomaly_c"],
            subset[t3.TARGET_COLUMN],
            s=22,
            alpha=0.6,
            color=colors[split],
            label=split,
            edgecolors="none",
        )
    x = data["temp_anomaly_c"].to_numpy()
    y = data[t3.TARGET_COLUMN].to_numpy()
    slope, intercept = np.polyfit(x, y, 1)
    x_line = np.linspace(x.min(), x.max(), 100)
    ax.plot(x_line, intercept + slope * x_line, color=BLUE, linewidth=2, label="Garis OLS")
    pooled = lag[lag["country"] == "POOLED"].iloc[0]
    ax.text(
        0.02,
        0.96,
        f"r lag-1 = {pooled['lag1_r']:.3f} (p = {pooled['p_value']:.3f})",
        transform=ax.transAxes,
        va="top",
        fontsize=9.5,
        bbox=dict(facecolor="white", edgecolor="#cccccc", alpha=0.9),
    )
    ax.set_xlabel("Anomali suhu tahun t (°C)")
    ax.set_ylabel("Anomali suhu tahun t+1 (°C)")
    ax.set_title("Tidak ada persistensi temporal yang kuat")
    ax.legend(ncol=2, loc="lower right")
    fig.tight_layout()
    save(fig, "t3_fig_02_lag_scatter.png")


def fig_alpha(alpha: pd.DataFrame, summary: dict) -> None:
    fig, ax = plt.subplots(figsize=(7.6, 4.6))
    for split, color, marker in [
        ("validation", ORANGE, "o"),
        ("test", RED, "s"),
    ]:
        subset = alpha[alpha["split"] == split].sort_values("alpha")
        ax.plot(
            subset["alpha"],
            subset["rmse"],
            marker=marker,
            color=color,
            linewidth=1.8,
            label=f"{split} RMSE",
        )
    selected = float(summary["selected_alpha"])
    ax.axvline(selected, color=BLUE, linestyle="--", linewidth=1.4)
    ax.text(
        selected * 1.08,
        ax.get_ylim()[1] * 0.97,
        f"alpha terpilih = {selected:g}",
        color=BLUE,
        va="top",
        fontsize=9,
    )
    ax.set_xscale("log")
    ax.set_xlabel("Alpha Ridge (skala log)")
    ax.set_ylabel("RMSE (°C)")
    ax.set_title("Sensitivitas alpha: kurva sangat datar")
    ax.legend()
    fig.tight_layout()
    save(fig, "t3_fig_03_alpha_sensitivity.png")


def fig_predictions(predictions: pd.DataFrame, metrics: pd.DataFrame) -> None:
    models = ["mean", "persistence", "country_mean", "ridge"]
    fig, axes = plt.subplots(2, 2, figsize=(10.2, 8.0), sharex=True, sharey=True)
    limits = [
        min(predictions["actual"].min(), predictions["prediction"].min()) - 1,
        max(predictions["actual"].max(), predictions["prediction"].max()) + 1,
    ]
    for ax, model in zip(axes.ravel(), models):
        subset = predictions[predictions["model"] == model]
        ax.scatter(
            subset["actual"],
            subset["prediction"],
            s=28,
            alpha=0.75,
            color=MODEL_COLORS[model],
            edgecolors="none",
        )
        ax.plot(limits, limits, color="black", linewidth=1, linestyle="--", label="Prediksi sempurna")
        row = metrics[(metrics["split"] == "test") & (metrics["model"] == model)].iloc[0]
        ax.text(
            0.03,
            0.97,
            f"MAE = {row['mae']:.2f} °C\nRMSE = {row['rmse']:.2f} °C\nR² = {row['r2']:.3f}",
            transform=ax.transAxes,
            va="top",
            fontsize=8.8,
            bbox=dict(facecolor="white", edgecolor="#cccccc", alpha=0.9),
        )
        ax.set_title(MODEL_LABELS[model])
        ax.set_xlim(limits)
        ax.set_ylim(limits)
    for ax in axes[-1]:
        ax.set_xlabel("Aktual (°C)")
    for ax in axes[:, 0]:
        ax.set_ylabel("Prediksi (°C)")
    fig.suptitle(
        "Prediksi vs aktual pada test (2021–2023)",
        fontsize=12.5,
        fontweight="bold",
        y=1.01,
    )
    fig.tight_layout()
    save(fig, "t3_fig_04_prediksi_vs_aktual.png")


def fig_residuals(predictions: pd.DataFrame) -> None:
    ridge = predictions[predictions["model"] == "ridge"].copy()
    fig, axes = plt.subplots(1, 2, figsize=(11.0, 4.4))
    axes[0].scatter(
        ridge["prediction"],
        ridge["error"],
        s=32,
        alpha=0.7,
        color=BLUE,
        edgecolors="none",
    )
    axes[0].axhline(0, color=RED, linewidth=1.2, linestyle="--")
    axes[0].set_xlabel("Prediksi anomali suhu (°C)")
    axes[0].set_ylabel("Residual (aktual - prediksi, °C)")
    axes[0].set_title("Residual vs prediksi")

    axes[1].hist(
        ridge["error"],
        bins=14,
        color=BLUE,
        alpha=0.7,
        edgecolor="white",
    )
    axes[1].axvline(0, color=RED, linewidth=1.2, linestyle="--")
    axes[1].axvline(
        ridge["error"].mean(),
        color=ORANGE,
        linewidth=1.2,
        linestyle=":",
        label=f"bias = {ridge['error'].mean():.2f}",
    )
    axes[1].set_xlabel("Residual (°C)")
    axes[1].set_ylabel("Frekuensi")
    axes[1].set_title("Distribusi residual")
    axes[1].legend()
    fig.suptitle(
        "Error analysis model Ridge pada test",
        fontsize=12.5,
        fontweight="bold",
        y=1.02,
    )
    fig.tight_layout()
    save(fig, "t3_fig_05_residual.png")


def fig_country_errors(predictions: pd.DataFrame, res_country: pd.DataFrame) -> None:
    mean_mae = (
        predictions[predictions["model"] == "mean"]
        .groupby("country")["abs_error"]
        .mean()
        .rename("mae_mean")
    )
    table = res_country.merge(mean_mae, left_on="country", right_index=True)
    table = table.sort_values("mae", ascending=True)
    y = np.arange(len(table))
    fig, ax = plt.subplots(figsize=(9.0, 6.4))
    height = 0.38
    ax.barh(
        y - height / 2,
        table["mae"],
        height=height,
        color=BLUE,
        alpha=0.85,
        label="Ridge",
    )
    ax.barh(
        y + height / 2,
        table["mae_mean"],
        height=height,
        color=GRAY,
        alpha=0.55,
        label="Rata-rata training",
    )
    ax.set_yticks(y)
    ax.set_yticklabels(table["country"])
    ax.set_xlabel("MAE pada test (°C)")
    ax.set_title("MAE per negara: Ridge vs baseline rata-rata")
    ax.legend(loc="lower right")
    for index, value in enumerate(table["mae"]):
        ax.text(value + 0.1, index - height / 2, f"{value:.1f}", va="center", fontsize=8)
    fig.tight_layout()
    save(fig, "t3_fig_06_error_per_negara.png")


def fig_rolling(rolling: pd.DataFrame) -> None:
    folds = sorted(rolling["fold"].unique())
    labels = []
    for fold in folds:
        row = rolling[rolling["fold"] == fold].iloc[0]
        labels.append(f"≤{int(row['train_end'])}\n→{int(row['test_start'])}-{int(row['test_end'])}")
    fig, ax = plt.subplots(figsize=(8.8, 4.8))
    for model in ["mean", "persistence", "country_mean", "ridge"]:
        subset = rolling[rolling["model"] == model].sort_values("fold")
        ax.plot(
            range(1, len(subset) + 1),
            subset["rmse"],
            marker="o",
            linewidth=1.8,
            color=MODEL_COLORS[model],
            label=MODEL_LABELS[model],
        )
    ax.set_xticks(range(1, len(folds) + 1))
    ax.set_xticklabels(labels, fontsize=8.5)
    ax.set_ylabel("RMSE (°C)")
    ax.set_title("Rolling-origin CV: RMSE per fold ekspansi")
    ax.legend(ncol=2)
    fig.tight_layout()
    save(fig, "t3_fig_07_rolling_cv.png")


def fig_coefficients(coefficients: pd.DataFrame, stability: pd.DataFrame) -> None:
    table = coefficients.merge(
        stability[["feature", "coef_min", "coef_max"]], on="feature", how="left"
    ).sort_values("abs_coef", ascending=True)
    fig, ax = plt.subplots(figsize=(9.2, 5.2))
    colors = [RED if value < 0 else BLUE for value in table["coef_standardized"]]
    y = np.arange(len(table))
    range_min = np.minimum(table["coef_min"], table["coef_standardized"])
    range_max = np.maximum(table["coef_max"], table["coef_standardized"])
    lower = table["coef_standardized"] - range_min
    upper = range_max - table["coef_standardized"]
    ax.barh(y, table["coef_standardized"], color=colors, alpha=0.8)
    ax.errorbar(
        table["coef_standardized"],
        y,
        xerr=[lower, upper],
        fmt="none",
        ecolor="black",
        elinewidth=1,
        capsize=3,
    )
    ax.set_yticks(y)
    ax.set_yticklabels([FEATURE_LABELS[name] for name in table["feature"]])
    ax.axvline(0, color="black", linewidth=1)
    ax.set_xlabel("Koefisien terstandar (model final train+validation)")
    ax.set_title("Koefisien Ridge dan rentang antar-fold")
    ax.text(
        0.02,
        0.04,
        "Batang = koefisien final; garis = rentang min–max antar-fold.\n"
        "Asosiasi prediktif, bukan efek kausal.",
        transform=ax.transAxes,
        fontsize=8,
        color=GRAY,
    )
    fig.tight_layout()
    save(fig, "t3_fig_08_koefisien.png")


def fig_segments(res_income: pd.DataFrame, res_region: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(11.4, 4.6))
    for ax, table, title, label_column in [
        (axes[0], res_income, "Kelompok pendapatan", "income_group"),
        (axes[1], res_region, "Region", "region"),
    ]:
        table = table.sort_values("mae", ascending=True)
        y = np.arange(len(table))
        ax.barh(y, table["mae"], color=GREEN, alpha=0.8)
        ax.set_yticks(y)
        ax.set_yticklabels(
            [f"{value} (n={int(n)})" for value, n in zip(table[label_column], table["n"])]
        )
        ax.set_xlabel("MAE pada test (°C)")
        ax.set_title(title)
        for index, value in enumerate(table["mae"]):
            ax.text(value + 0.1, index, f"{value:.1f}", va="center", fontsize=8)
    fig.suptitle(
        "Analisis error per segmen: jumlah observasi kecil, hati-hati menafsirkan",
        fontsize=11.5,
        fontweight="bold",
        y=1.02,
    )
    fig.tight_layout()
    save(fig, "t3_fig_09_error_segmen.png")


def main() -> None:
    t3.ensure_dirs()
    d = load()
    fig_target_distribution(d["data"])
    fig_lag_scatter(d["data"], d["lag"])
    fig_alpha(d["alpha"], d["summary"])
    fig_predictions(d["predictions"], d["metrics"])
    fig_residuals(d["predictions"])
    fig_country_errors(d["predictions"], d["res_country"])
    fig_rolling(d["rolling"])
    fig_coefficients(d["coefficients"], d["stability"])
    fig_segments(d["res_income"], d["res_region"])
    print("Seluruh visualisasi Tugas 3 selesai.")


if __name__ == "__main__":
    main()
