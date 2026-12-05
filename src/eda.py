# -*- coding: utf-8 -*-
"""Exploratory Data Analysis (EDA) Tugas 2.

Menghasilkan tabel statistik, visualisasi, dan narasi EDA yang menjawab
empat pertanyaan analitik Tugas 1:

1. Tren emisi CO2 per kapita Indonesia 2000-2023.
2. Tren suhu rata-rata Indonesia pada periode yang sama.
3. Kekuatan korelasi statistik CO2 dan suhu Indonesia.
4. Posisi Indonesia dibanding India, China, dan USA.
"""
from __future__ import annotations

import json
import math

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import Normalize
from scipy import stats

from src import config
from src.utils import md_table, save_json

# ---------------------------------------------------------------------------
# Gaya visual
# ---------------------------------------------------------------------------
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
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

LABELS = {
    "avg_temperature_c": "Suhu rata-rata",
    "co2_emissions_tons_per_capita": "Emisi CO2 per kapita",
    "sea_level_rise_mm": "Kenaikan muka laut",
    "rainfall_mm": "Curah hujan",
    "population": "Populasi",
    "renewable_energy_pct": "Energi terbarukan",
    "extreme_weather_events": "Cuaca ekstrem",
    "forest_area_pct": "Luas hutan",
}

UNITS = {
    "avg_temperature_c": "°C",
    "co2_emissions_tons_per_capita": "ton CO2/kapita/tahun",
    "sea_level_rise_mm": "mm",
    "rainfall_mm": "mm/tahun",
    "population": "juta jiwa",
    "renewable_energy_pct": "%",
    "extreme_weather_events": "kejadian/tahun",
    "forest_area_pct": "%",
}

# Satuan slope agar tidak terjadi pengulangan "/tahun".
SLOPE_UNITS = {
    "avg_temperature_c": "°C/tahun",
    "co2_emissions_tons_per_capita": "ton CO2/kapita/tahun",
}

# Faktor skala khusus visualisasi (populasi dalam juta).
PLOT_SCALE = {"population": 1e-6}


def load_panel() -> pd.DataFrame:
    panel = pd.read_csv(config.PANEL_FILE, encoding="utf-8-sig")
    panel["is_observed"] = panel["is_observed"].astype(bool)
    return panel


def p_text(p: float) -> str:
    if p is None or (isinstance(p, float) and math.isnan(p)):
        return "-"
    return "< 0,001" if p < 0.001 else f"{p:.3f}".replace(".", ",")


def r_text(value: float, digits: int = 3) -> str:
    return f"{value:.{digits}f}".replace(".", ",")


def descriptive(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for column in config.NUMERIC_COLS:
        series = df[column].astype(float).dropna()
        if len(series) == 0:
            continue
        rows.append(
            {
                "variabel": column,
                "n": len(series),
                "mean": series.mean(),
                "std": series.std(),
                "min": series.min(),
                "q1": series.quantile(0.25),
                "median": series.median(),
                "q3": series.quantile(0.75),
                "max": series.max(),
                "skew": series.skew(),
                "kurtosis": series.kurtosis(),
            }
        )
    return pd.DataFrame(rows)


def correlation_tests(ind: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    x = ind["co2_emissions_tons_per_capita"].astype(float)
    y = ind["avg_temperature_c"].astype(float)
    mask = x.notna() & y.notna()
    x, y = x[mask], y[mask]
    n = len(x)

    r, p = stats.pearsonr(x, y)
    rho, p_rho = stats.spearmanr(x, y)
    reg = stats.linregress(x, y)

    if n > 3:
        z = np.arctanh(r)
        se = 1 / math.sqrt(n - 3)
        ci_low = float(np.tanh(z - 1.96 * se))
        ci_high = float(np.tanh(z + 1.96 * se))
    else:
        ci_low = ci_high = float("nan")

    rows = [
        {
            "uji": "Pearson (CO2 vs suhu)",
            "statistik": r,
            "p_value": p,
            "n": n,
            "keterangan": "Korelasi linear",
        },
        {
            "uji": "Spearman (CO2 vs suhu)",
            "statistik": rho,
            "p_value": p_rho,
            "n": n,
            "keterangan": "Korelasi peringkat, robust terhadap outlier",
        },
        {
            "uji": "Regresi linear (slope)",
            "statistik": reg.slope,
            "p_value": reg.pvalue,
            "n": n,
            "keterangan": "Perubahan suhu (°C) per 1 ton CO2/kapita",
        },
        {
            "uji": "Regresi linear (R²)",
            "statistik": reg.rvalue**2,
            "p_value": reg.pvalue,
            "n": n,
            "keterangan": "Proporsi variasi suhu yang dijelaskan CO2",
        },
    ]
    table = pd.DataFrame(rows)
    details = {
        "n": int(n),
        "r": float(r),
        "p": float(p),
        "r2": float(reg.rvalue**2),
        "slope": float(reg.slope),
        "intercept": float(reg.intercept),
        "ci_low": ci_low,
        "ci_high": ci_high,
        "spearman_rho": float(rho),
        "spearman_p": float(p_rho),
    }
    return table, details


def trend_tests(ind: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for column in ["co2_emissions_tons_per_capita", "avg_temperature_c"]:
        subset = ind[["year", column]].dropna()
        x = subset["year"].astype(float)
        y = subset[column].astype(float)
        reg = stats.linregress(x, y)
        rho, p_rho = stats.spearmanr(x, y)
        first = subset.iloc[0]
        last = subset.iloc[-1]
        change = last[column] - first[column]
        pct = change / first[column] * 100 if first[column] else np.nan
        rows.append(
            {
                "variabel": column,
                "n": len(subset),
                "slope_per_tahun": reg.slope,
                "intercept": reg.intercept,
                "r": reg.rvalue,
                "r2": reg.rvalue**2,
                "p_value": reg.pvalue,
                "spearman_rho": rho,
                "spearman_p": p_rho,
                "tahun_awal": int(first["year"]),
                "nilai_awal": first[column],
                "tahun_akhir": int(last["year"]),
                "nilai_akhir": last[column],
                "perubahan": change,
                "perubahan_pct": pct,
            }
        )
    return pd.DataFrame(rows)


def country_comparison(panel: pd.DataFrame) -> pd.DataFrame:
    observed = panel[panel["is_observed"]].copy()
    rows = []
    for country, group in observed.groupby("country"):
        group = group.sort_values("year")

        def value_at(year, column):
            match = group.loc[group["year"] == year, column]
            return float(match.iloc[0]) if len(match) else np.nan

        co2_2000 = value_at(2000, "co2_emissions_tons_per_capita")
        co2_2023 = value_at(2023, "co2_emissions_tons_per_capita")
        temp_2000 = value_at(2000, "avg_temperature_c")
        temp_2023 = value_at(2023, "avg_temperature_c")
        rows.append(
            {
                "negara": country,
                "region": group["region"].iloc[0],
                "n_observed": len(group),
                "mean_co2": group["co2_emissions_tons_per_capita"].mean(),
                "mean_temp": group["avg_temperature_c"].mean(),
                "co2_2000": co2_2000,
                "co2_2023": co2_2023,
                "co2_change": co2_2023 - co2_2000,
                "co2_pct_change": (co2_2023 - co2_2000) / co2_2000 * 100,
                "temp_2000": temp_2000,
                "temp_2023": temp_2023,
                "temp_change": temp_2023 - temp_2000,
            }
        )
    result = pd.DataFrame(rows)
    result["rank_co2_mean"] = result["mean_co2"].rank(
        ascending=False, method="min"
    ).astype(int)
    result["rank_temp_mean"] = result["mean_temp"].rank(
        ascending=False, method="min"
    ).astype(int)
    return result.sort_values("mean_co2", ascending=False, ignore_index=True)


def save_figure(fig, filename: str) -> str:
    path = config.FIG_DIR / filename
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"[eda] gambar: {path.relative_to(config.ROOT)}")
    return filename


def annotate_missing(ax, missing_years, y_text):
    for year in missing_years:
        ax.axvline(year, color=GRAY, linestyle=":", linewidth=1.2, alpha=0.8)
        ax.text(
            year,
            y_text,
            " tidak ada data",
            rotation=90,
            va="top",
            ha="right",
            fontsize=8,
            color=GRAY,
        )


def plot_trend(
    ind_full: pd.DataFrame,
    ind_obs: pd.DataFrame,
    column: str,
    title: str,
    filename: str,
    color: str,
    baseline: float | None = None,
):
    fig, ax = plt.subplots(figsize=(10, 5.6))
    ax.plot(
        ind_obs["year"],
        ind_obs[column],
        marker="o",
        markersize=5,
        linewidth=2,
        color=color,
        label="Nilai tahunan (agregasi mean)",
    )

    subset = ind_obs[["year", column]].dropna()
    reg = stats.linregress(subset["year"].astype(float), subset[column].astype(float))
    x_line = np.linspace(subset["year"].min(), subset["year"].max(), 100)
    ax.plot(
        x_line,
        reg.intercept + reg.slope * x_line,
        linestyle="--",
        linewidth=1.6,
        color=GRAY,
        label=f"Tren linear ({reg.slope:+.3f} {SLOPE_UNITS[column]})",
    )

    if baseline is not None:
        ax.axhline(
            baseline,
            color=PURPLE,
            linestyle="-.",
            linewidth=1.2,
            alpha=0.8,
            label=f"Baseline 2000-2004 ({baseline:.2f} {UNITS[column]})",
        )

    missing_years = ind_full.loc[~ind_full["is_observed"], "year"].tolist()
    y_min, y_max = ax.get_ylim()
    annotate_missing(ax, missing_years, y_max - (y_max - y_min) * 0.02)

    ax.set_title(title)
    ax.set_xlabel("Tahun")
    ax.set_ylabel(f"{LABELS[column]} ({UNITS[column]})")
    ax.set_xticks(range(2000, 2024, 2))
    ax.legend(loc="best", fontsize=8)
    ax.text(
        0.01,
        0.01,
        f"Slope = {reg.slope:+.3f} {SLOPE_UNITS[column]}; "
        f"p = {p_text(reg.pvalue)}; R² = {reg.rvalue**2:.3f}",
        transform=ax.transAxes,
        fontsize=8,
        color=GRAY,
        va="bottom",
    )
    return save_figure(fig, filename)


def plot_scatter(ind_obs: pd.DataFrame) -> str:
    x = ind_obs["co2_emissions_tons_per_capita"].astype(float)
    y = ind_obs["avg_temperature_c"].astype(float)
    years = ind_obs["year"].astype(int)
    mask = x.notna() & y.notna()
    x, y, years = x[mask], y[mask], years[mask]

    r, p = stats.pearsonr(x, y)
    reg = stats.linregress(x, y)

    fig, ax = plt.subplots(figsize=(8.4, 6))
    scatter = ax.scatter(
        x,
        y,
        c=years,
        cmap="viridis",
        s=70,
        edgecolor="white",
        linewidth=0.8,
        zorder=3,
    )
    x_line = np.linspace(x.min(), x.max(), 100)
    ax.plot(
        x_line,
        reg.intercept + reg.slope * x_line,
        color=RED,
        linewidth=2,
        label="Regresi linear",
        zorder=2,
    )
    for year in [2000, 2010, 2023]:
        match = ind_obs.loc[ind_obs["year"] == year]
        if len(match):
            ax.annotate(
                str(year),
                (match["co2_emissions_tons_per_capita"].iloc[0],
                 match["avg_temperature_c"].iloc[0]),
                textcoords="offset points",
                xytext=(6, 6),
                fontsize=8,
                color=GRAY,
            )
    cbar = fig.colorbar(scatter, ax=ax, pad=0.02)
    cbar.set_label("Tahun")
    ax.set_title("Hubungan Emisi CO2 per Kapita dan Suhu Rata-rata Indonesia")
    ax.set_xlabel("Emisi CO2 per kapita (ton/kapita/tahun)")
    ax.set_ylabel("Suhu rata-rata (°C)")
    ax.legend(loc="best")
    ax.text(
        0.02,
        0.98,
        (
            f"n = {len(x)} tahun\n"
            f"r = {r_text(r)}; R² = {r_text(reg.rvalue**2)}\n"
            f"p = {p_text(p)}\n"
            f"Slope = {reg.slope:+.3f} °C per ton CO2"
        ),
        transform=ax.transAxes,
        va="top",
        fontsize=9,
        bbox=dict(boxstyle="round,pad=0.4", facecolor="white", edgecolor="#cccccc"),
    )
    return save_figure(fig, "fig_03_scatter_co2_suhu_indonesia.png")


def plot_comparison(panel: pd.DataFrame, column: str, title: str, filename: str):
    data = panel[
        panel["country"].isin(config.COMPARATOR_COUNTRIES) & panel["is_observed"]
    ]
    colors = {
        "Indonesia": RED,
        "India": ORANGE,
        "China": BLUE,
        "USA": GREEN,
    }
    fig, ax = plt.subplots(figsize=(10, 5.8))
    for country in config.COMPARATOR_COUNTRIES:
        group = data[data["country"] == country].sort_values("year")
        ax.plot(
            group["year"],
            group[column],
            marker="o",
            markersize=4,
            linewidth=2,
            color=colors[country],
            label=country,
        )
    ax.set_title(title)
    ax.set_xlabel("Tahun")
    ax.set_ylabel(f"{LABELS[column]} ({UNITS[column]})")
    ax.set_xticks(range(2000, 2024, 2))
    ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.14))
    ax.text(
        0.01,
        0.01,
        "Nilai agregasi mean per negara-tahun; data indikatif, bukan data resmi.",
        transform=ax.transAxes,
        fontsize=8,
        color=GRAY,
        va="bottom",
    )
    return save_figure(fig, filename)


def plot_distributions(panel: pd.DataFrame) -> str:
    observed = panel[panel["is_observed"]]
    fig, axes = plt.subplots(2, 4, figsize=(14, 7.2))
    for ax, column in zip(axes.flat, config.NUMERIC_COLS):
        scale = PLOT_SCALE.get(column, 1.0)
        series = observed[column].astype(float).dropna() * scale
        ax.hist(series, bins=20, color=BLUE, alpha=0.75, edgecolor="white")
        ax.axvline(
            series.mean(),
            color=RED,
            linestyle="--",
            linewidth=1.4,
            label="Mean",
        )
        ax.axvline(
            series.median(),
            color=GREEN,
            linestyle=":",
            linewidth=1.4,
            label="Median",
        )
        ax.set_title(f"{LABELS[column]}\n({UNITS[column]})", fontsize=10)
        ax.text(
            0.98,
            0.95,
            f"skew = {series.skew():.2f}",
            transform=ax.transAxes,
            ha="right",
            va="top",
            fontsize=8,
            color=GRAY,
        )
        ax.tick_params(axis="both", labelsize=8)
    handles, labels = axes.flat[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=2, fontsize=9)
    fig.suptitle(
        "Distribusi Variabel Numerik pada Panel Negara-Tahun (n = 340 observasi)",
        fontsize=13,
        fontweight="bold",
    )
    fig.tight_layout(rect=(0, 0.05, 1, 0.95))
    return save_figure(fig, "fig_06_distribusi_variabel.png")


def plot_correlation_heatmap(ind_obs: pd.DataFrame) -> str:
    corr = ind_obs[config.NUMERIC_COLS].astype(float).corr(method="pearson")
    labels = [LABELS[c] for c in corr.columns]
    fig, ax = plt.subplots(figsize=(9, 7.5))
    image = ax.imshow(corr.values, cmap="coolwarm", vmin=-1, vmax=1)
    ax.set_xticks(range(len(labels)))
    ax.set_yticks(range(len(labels)))
    ax.set_xticklabels(labels, rotation=45, ha="right", fontsize=9)
    ax.set_yticklabels(labels, fontsize=9)
    ax.set_title("Matriks Korelasi Pearson — Indonesia (22 Tahun Teramati)")
    for i in range(len(labels)):
        for j in range(len(labels)):
            value = corr.values[i, j]
            color = "white" if abs(value) > 0.6 else "black"
            ax.text(j, i, f"{value:.2f}", ha="center", va="center", color=color, fontsize=8)
    cbar = fig.colorbar(image, ax=ax, fraction=0.046, pad=0.04)
    cbar.set_label("Koefisien korelasi (r)")
    ax.grid(False)
    return save_figure(fig, "fig_07_heatmap_korelasi.png")


def plot_boxplots(panel: pd.DataFrame) -> str:
    observed = panel[panel["is_observed"]]
    fig, axes = plt.subplots(2, 4, figsize=(14, 7.2))
    for ax, column in zip(axes.flat, config.NUMERIC_COLS):
        scale = PLOT_SCALE.get(column, 1.0)
        series = observed[column].astype(float).dropna() * scale
        bp = ax.boxplot(
            series,
            orientation="vertical",
            patch_artist=True,
            widths=0.5,
            medianprops=dict(color=RED, linewidth=2),
            boxprops=dict(facecolor="#dbe5f1", edgecolor=BLUE),
            whiskerprops=dict(color=BLUE),
            capprops=dict(color=BLUE),
            flierprops=dict(
                marker="o", markersize=4, markerfacecolor=ORANGE, markeredgecolor=ORANGE
            ),
        )
        ax.set_title(f"{LABELS[column]}\n({UNITS[column]})", fontsize=10)
        ax.set_xticks([])
        ax.tick_params(axis="y", labelsize=8)
    fig.suptitle(
        "Boxplot Variabel Numerik — Deteksi Outlier Visual (n = 340)",
        fontsize=13,
        fontweight="bold",
    )
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    return save_figure(fig, "fig_08_boxplot_variabel.png")


def plot_completeness(panel: pd.DataFrame) -> str:
    pivot = panel.pivot(index="country", columns="year", values="n_records").fillna(0)
    pivot = pivot.sort_index()
    fig, ax = plt.subplots(figsize=(12, 6.2))
    image = ax.imshow(pivot.values, aspect="auto", cmap="YlOrRd", vmin=0, vmax=pivot.values.max())
    ax.set_xticks(range(0, len(pivot.columns), 2))
    ax.set_xticklabels(pivot.columns[::2], rotation=0, fontsize=8)
    ax.set_yticks(range(len(pivot.index)))
    ax.set_yticklabels(pivot.index, fontsize=9)
    ax.set_title("Kelengkapan Panel: Jumlah Rekaman Mentah per Negara-Tahun")
    ax.set_xlabel("Tahun")
    ax.set_ylabel("Negara")
    for i in range(pivot.shape[0]):
        for j in range(pivot.shape[1]):
            if pivot.values[i, j] == 0:
                ax.text(j, i, "×", ha="center", va="center", fontsize=7, color=GRAY)
    cbar = fig.colorbar(image, ax=ax, fraction=0.03, pad=0.02)
    cbar.set_label("Jumlah rekaman")
    ax.grid(False)
    return save_figure(fig, "fig_09_kelengkapan_panel.png")


def plot_observed_years(panel: pd.DataFrame) -> str:
    counts = (
        panel.groupby("country")["is_observed"].sum().sort_values(ascending=True)
    )
    colors = [RED if country == "Indonesia" else BLUE for country in counts.index]
    fig, ax = plt.subplots(figsize=(8.6, 6.4))
    bars = ax.barh(counts.index, counts.values, color=colors, alpha=0.9)
    ax.axvline(24, color=GRAY, linestyle="--", linewidth=1.2, label="Panel ideal (24 tahun)")
    for bar, value in zip(bars, counts.values):
        ax.text(value + 0.2, bar.get_y() + bar.get_height() / 2, str(int(value)),
                va="center", fontsize=8)
    ax.set_xlim(0, 26)
    ax.set_title("Jumlah Tahun Teramati per Negara (dari 24 Tahun)")
    ax.set_xlabel("Jumlah tahun dengan data")
    ax.set_ylabel("Negara")
    ax.legend(loc="lower right")
    return save_figure(fig, "fig_10_tahun_teramati.png")


def main() -> dict:
    config.ensure_dirs()
    panel = load_panel()
    ind_full = panel[panel["country"] == "Indonesia"].copy()
    ind_obs = ind_full[ind_full["is_observed"]].copy()

    desc_all = descriptive(panel[panel["is_observed"]])
    desc_ind = descriptive(ind_obs)
    corr_table, corr = correlation_tests(ind_obs)
    trends = trend_tests(ind_obs)
    comparison = country_comparison(panel)

    indonesia_table = ind_full[
        [
            "year",
            "is_observed",
            "n_records",
            "co2_emissions_tons_per_capita",
            "avg_temperature_c",
            "temp_anomaly_c",
            "co2_index_2000",
            "sea_level_rise_mm",
            "rainfall_mm",
            "population",
            "renewable_energy_pct",
            "extreme_weather_events",
            "forest_area_pct",
        ]
    ].copy()

    comparator_panel = panel[
        panel["country"].isin(config.COMPARATOR_COUNTRIES)
    ][
        [
            "year",
            "country",
            "is_observed",
            "co2_emissions_tons_per_capita",
            "avg_temperature_c",
        ]
    ].copy()

    co2_wide = comparator_panel.pivot(
        index="year", columns="country", values="co2_emissions_tons_per_capita"
    )
    temp_wide = comparator_panel.pivot(
        index="year", columns="country", values="avg_temperature_c"
    )

    # Simpan tabel
    config.save_csv(desc_all, config.TABLE_DIR / "tb_descriptive_processed.csv")
    config.save_csv(desc_ind, config.TABLE_DIR / "tb_descriptive_indonesia.csv")
    config.save_csv(corr_table, config.TABLE_DIR / "tb_correlation_tests.csv")
    config.save_csv(trends, config.TABLE_DIR / "tb_trend_tests.csv")
    config.save_csv(comparison, config.TABLE_DIR / "tb_country_comparison.csv")
    config.save_csv(indonesia_table, config.TABLE_DIR / "tb_indonesia_yearly_eda.csv")
    config.save_csv(comparator_panel, config.TABLE_DIR / "tb_comparator_panel.csv")
    config.save_csv(co2_wide.reset_index(), config.TABLE_DIR / "tb_comparator_co2_wide.csv")
    config.save_csv(temp_wide.reset_index(), config.TABLE_DIR / "tb_comparator_temp_wide.csv")

    # Korelasi matrix
    corr_matrix = ind_obs[config.NUMERIC_COLS].astype(float).corr(method="pearson")
    corr_matrix.to_csv(
        config.TABLE_DIR / "tb_correlation_matrix_indonesia.csv",
        encoding="utf-8-sig",
        lineterminator="\n",
    )

    # Gambar
    co2_trend = trends.loc[
        trends["variabel"] == "co2_emissions_tons_per_capita"
    ].iloc[0]
    temp_trend = trends.loc[trends["variabel"] == "avg_temperature_c"].iloc[0]
    baseline = float(ind_full["temp_baseline_2000_2004"].dropna().iloc[0])

    plot_trend(
        ind_full,
        ind_obs,
        "co2_emissions_tons_per_capita",
        "Tren Emisi CO2 per Kapita Indonesia, 2000-2023",
        "fig_01_tren_co2_indonesia.png",
        BLUE,
    )
    plot_trend(
        ind_full,
        ind_obs,
        "avg_temperature_c",
        "Tren Suhu Rata-rata Indonesia, 2000-2023",
        "fig_02_tren_suhu_indonesia.png",
        RED,
        baseline=baseline,
    )
    plot_scatter(ind_obs)
    plot_comparison(
        panel,
        "co2_emissions_tons_per_capita",
        "Perbandingan Emisi CO2 per Kapita: Indonesia vs India, China, USA",
        "fig_04_perbandingan_co2_negara.png",
    )
    plot_comparison(
        panel,
        "avg_temperature_c",
        "Perbandingan Suhu Rata-rata: Indonesia vs India, China, USA",
        "fig_05_perbandingan_suhu_negara.png",
    )
    plot_distributions(panel)
    plot_correlation_heatmap(ind_obs)
    plot_boxplots(panel)
    plot_completeness(panel)
    plot_observed_years(panel)

    # Angka kunci untuk narasi dan laporan PDF
    ind_first = ind_obs.iloc[0]
    ind_last = ind_obs.iloc[-1]
    ind_mean_co2 = ind_obs["co2_emissions_tons_per_capita"].mean()
    ind_mean_temp = ind_obs["avg_temperature_c"].mean()
    ind_rank_co2 = int(
        comparison.loc[comparison["negara"] == "Indonesia", "rank_co2_mean"].iloc[0]
    )
    ind_rank_temp = int(
        comparison.loc[comparison["negara"] == "Indonesia", "rank_temp_mean"].iloc[0]
    )
    comp = comparison.set_index("negara")
    missing_years = ind_full.loc[~ind_full["is_observed"], "year"].tolist()

    summary = {
        "n_countries": int(panel["country"].nunique()),
        "n_years": int(panel["year"].nunique()),
        "panel_rows": int(len(panel)),
        "observed_rows": int(panel["is_observed"].sum()),
        "missing_rows": int((~panel["is_observed"]).sum()),
        "indonesia": {
            "n_observed": int(len(ind_obs)),
            "missing_years": [int(y) for y in missing_years],
            "mean_co2": float(ind_mean_co2),
            "mean_temp": float(ind_mean_temp),
            "co2_first": float(ind_first["co2_emissions_tons_per_capita"]),
            "co2_last": float(ind_last["co2_emissions_tons_per_capita"]),
            "co2_change": float(
                ind_last["co2_emissions_tons_per_capita"]
                - ind_first["co2_emissions_tons_per_capita"]
            ),
            "co2_pct_change": float(
                (
                    ind_last["co2_emissions_tons_per_capita"]
                    - ind_first["co2_emissions_tons_per_capita"]
                )
                / ind_first["co2_emissions_tons_per_capita"]
                * 100
            ),
            "temp_first": float(ind_first["avg_temperature_c"]),
            "temp_last": float(ind_last["avg_temperature_c"]),
            "temp_change": float(
                ind_last["avg_temperature_c"] - ind_first["avg_temperature_c"]
            ),
            "rank_co2_mean": ind_rank_co2,
            "rank_temp_mean": ind_rank_temp,
        },
        "correlation": corr,
        "trend_co2": {
            "slope": float(co2_trend["slope_per_tahun"]),
            "p": float(co2_trend["p_value"]),
            "r2": float(co2_trend["r2"]),
            "spearman_rho": float(co2_trend["spearman_rho"]),
            "spearman_p": float(co2_trend["spearman_p"]),
        },
        "trend_temp": {
            "slope": float(temp_trend["slope_per_tahun"]),
            "p": float(temp_trend["p_value"]),
            "r2": float(temp_trend["r2"]),
            "spearman_rho": float(temp_trend["spearman_rho"]),
            "spearman_p": float(temp_trend["spearman_p"]),
        },
        "comparison": {
            country: {
                "mean_co2": float(comp.loc[country, "mean_co2"]),
                "mean_temp": float(comp.loc[country, "mean_temp"]),
                "co2_2000": float(comp.loc[country, "co2_2000"]),
                "co2_2023": float(comp.loc[country, "co2_2023"]),
                "co2_pct_change": float(comp.loc[country, "co2_pct_change"]),
                "temp_change": float(comp.loc[country, "temp_change"]),
                "rank_co2_mean": int(comp.loc[country, "rank_co2_mean"]),
            }
            for country in config.COMPARATOR_COUNTRIES
        },
        "figures": [
            "fig_01_tren_co2_indonesia.png",
            "fig_02_tren_suhu_indonesia.png",
            "fig_03_scatter_co2_suhu_indonesia.png",
            "fig_04_perbandingan_co2_negara.png",
            "fig_05_perbandingan_suhu_negara.png",
            "fig_06_distribusi_variabel.png",
            "fig_07_heatmap_korelasi.png",
            "fig_08_boxplot_variabel.png",
            "fig_09_kelengkapan_panel.png",
            "fig_10_tahun_teramati.png",
        ],
    }
    save_json(summary, config.TABLE_DIR / "eda_summary.json")

    # Narasi EDA
    comp_rows = comparison[
        [
            "negara",
            "region",
            "mean_co2",
            "mean_temp",
            "co2_2000",
            "co2_2023",
            "co2_pct_change",
            "temp_change",
            "rank_co2_mean",
        ]
    ].copy()
    comp_rows["mean_co2"] = comp_rows["mean_co2"].round(2)
    comp_rows["mean_temp"] = comp_rows["mean_temp"].round(2)
    comp_rows["co2_pct_change"] = comp_rows["co2_pct_change"].round(2)
    comp_rows["temp_change"] = comp_rows["temp_change"].round(2)

    ind_table_md = indonesia_table.copy()
    for column in indonesia_table.columns:
        if column not in {"year", "is_observed", "n_records"}:
            ind_table_md[column] = ind_table_md[column].astype(float).round(3)
    ind_table_md["is_observed"] = ind_table_md["is_observed"].map(
        {True: "Ya", False: "Tidak"}
    )

    text = f"""# Laporan EDA — Tugas 2

**Dataset:** {config.DATASET_TITLE}
**Level analisis:** negara-tahun (panel {summary['n_countries']} negara x {summary['n_years']} tahun)
**Observasi teramati:** {summary['observed_rows']} dari {summary['panel_rows']} baris panel
**Missing:** {summary['missing_rows']} negara-tahun (Indonesia: {', '.join(str(y) for y in missing_years)})

## 1. Pertanyaan Analitik

1. Bagaimana tren emisi CO2 per kapita Indonesia 2000-2023?
2. Bagaimana tren suhu rata-rata Indonesia pada periode yang sama?
3. Seberapa kuat korelasi statistik antara emisi CO2 dan suhu rata-rata Indonesia?
4. Bagaimana posisi tren Indonesia dibanding India, China, dan USA?

## 2. Metode

- **Agregasi:** nilai numerik dirata-rata per negara-tahun (mean); median
  disimpan untuk sensitivitas.
- **Tren:** regresi linear sederhana nilai terhadap tahun, dilengkapi
  korelasi peringkat Spearman.
- **Korelasi:** Pearson, Spearman, dan regresi linear CO2 vs suhu.
- **Perbandingan:** statistik deskriptif per negara dan tahun pembanding.
- **Signifikansi:** alpha 0,05; p-value dilaporkan apa adanya.
- **Visualisasi:** dibuat oleh `src/eda.py` dan disimpan di `figures/`.

## 3. Statistik Deskriptif

### 3.1 Seluruh panel teramati (n = {summary['observed_rows']})

{md_table(desc_all)}

### 3.2 Indonesia (n = {summary['indonesia']['n_observed']})

{md_table(desc_ind)}

## 4. Pertanyaan 1 — Tren Emisi CO2 Indonesia

![Tren CO2 Indonesia](../figures/fig_01_tren_co2_indonesia.png)

- Rata-rata emisi CO2 per kapita Indonesia: **{ind_mean_co2:.2f} ton/kapita/tahun**.
- Nilai awal {int(ind_first['year'])}: **{ind_first['co2_emissions_tons_per_capita']:.2f}**;
  nilai akhir {int(ind_last['year'])}: **{ind_last['co2_emissions_tons_per_capita']:.2f}**.
- Perubahan absolut: **{summary['indonesia']['co2_change']:+.2f} ton/kapita**
  ({summary['indonesia']['co2_pct_change']:+.1f}%).
- Slope tren: **{co2_trend['slope_per_tahun']:+.3f} ton/kapita/tahun**
  (p = {p_text(co2_trend['p_value'])}; R² = {co2_trend['r2']:.3f}).
- Korelasi peringkat tahun vs CO2: rho = {r_text(co2_trend['spearman_rho'])},
  p = {p_text(co2_trend['spearman_p'])}.

**Interpretasi.** Arah slope {('positif' if co2_trend['slope_per_tahun'] > 0 else 'negatif')}
tetapi {('tidak signifikan secara statistik' if co2_trend['p_value'] >= 0.05 else 'signifikan secara statistik')}
pada alpha 0,05. Fluktuasi tahunan jauh lebih besar daripada tren jangka panjang.
Garis putus-putus pada 2013 dan 2017 menandai tahun yang tidak tersedia di
dataset sumber; nilai tidak diinterpolasi.

## 5. Pertanyaan 2 — Tren Suhu Indonesia

![Tren suhu Indonesia](../figures/fig_02_tren_suhu_indonesia.png)

- Rata-rata suhu Indonesia: **{ind_mean_temp:.2f} °C**.
- Nilai awal {int(ind_first['year'])}: **{ind_first['avg_temperature_c']:.2f} °C**;
  nilai akhir {int(ind_last['year'])}: **{ind_last['avg_temperature_c']:.2f} °C**.
- Perubahan: **{summary['indonesia']['temp_change']:+.2f} °C**.
- Slope tren: **{temp_trend['slope_per_tahun']:+.3f} °C/tahun**
  (p = {p_text(temp_trend['p_value'])}; R² = {temp_trend['r2']:.3f}).
- Korelasi peringkat tahun vs suhu: rho = {r_text(temp_trend['spearman_rho'])},
  p = {p_text(temp_trend['spearman_p'])}.

**Interpretasi.** Tren suhu {('positif' if temp_trend['slope_per_tahun'] > 0 else 'negatif')}
dan {('tidak signifikan' if temp_trend['p_value'] >= 0.05 else 'signifikan')}
secara statistik. Variasi antartahun sangat besar, sehingga garis tren tidak
menggambarkan kenaikan suhu yang mulus. Nilai suhu Indonesia juga tidak
konsisten dengan iklim tropis (lihat laporan kualitas data), sehingga tren ini
**tidak boleh ditafsirkan sebagai perubahan iklim Indonesia yang sebenarnya**.

## 6. Pertanyaan 3 — Korelasi CO2 dan Suhu Indonesia

![Scatter CO2 vs suhu](../figures/fig_03_scatter_co2_suhu_indonesia.png)

{md_table(corr_table)}

**Hasil utama.**

- Pearson r = **{r_text(corr['r'])}** (p = {p_text(corr['p'])}; n = {corr['n']}).
- R² = **{corr['r2']:.3f}**, artinya CO2 hanya menjelaskan sekitar
  **{corr['r2'] * 100:.1f}%** variasi suhu.
- Interval kepercayaan 95% untuk r: **[{r_text(corr['ci_low'])}, {r_text(corr['ci_high'])}]**.
- Slope regresi: **{corr['slope']:+.3f} °C per 1 ton CO2/kapita**.
- Spearman rho = **{r_text(corr['spearman_rho'])}** (p = {p_text(corr['spearman_p'])}).

**Interpretasi.** Korelasi **lemah dan tidak signifikan** pada alpha 0,05.
Interval kepercayaan mencakup nilai nol, sehingga arah hubungan pun tidak dapat
disimpulkan dengan yakin. Hasil ini konsisten dengan catatan Tugas 1 bahwa
korelasi dataset ini mendekati nol. Analisis sensitivitas menunjukkan hasil
berubah menurut grain: r = -0,091 pada baris mentah, 0,176 pada agregasi mean,
dan 0,064 pada agregasi median. Ketidakstabilan ini menegaskan bahwa dataset
tidak mendukung klaim hubungan yang kuat.

![Heatmap korelasi](../figures/fig_07_heatmap_korelasi.png)

Heatmap memperlihatkan bahwa korelasi suhu dengan variabel lain umumnya lemah;
beberapa pasangan variabel lain memiliki korelasi moderat yang kemungkinan
besar merupakan artefak data acak, bukan hubungan substantif.

## 7. Pertanyaan 4 — Perbandingan dengan India, China, dan USA

![Perbandingan CO2](../figures/fig_04_perbandingan_co2_negara.png)

![Perbandingan suhu](../figures/fig_05_perbandingan_suhu_negara.png)

{md_table(comp_rows)}

**Interpretasi.**

- Rata-rata CO2 Indonesia **{comp.loc['Indonesia', 'mean_co2']:.2f} ton/kapita**,
  peringkat **{ind_rank_co2} dari 15** negara berdasarkan rata-rata CO2.
- China: **{comp.loc['China', 'mean_co2']:.2f}**; USA: **{comp.loc['USA', 'mean_co2']:.2f}**;
  India: **{comp.loc['India', 'mean_co2']:.2f}** ton/kapita.
- Perubahan CO2 2000-2023: Indonesia **{comp.loc['Indonesia', 'co2_pct_change']:+.1f}%**,
  India **{comp.loc['India', 'co2_pct_change']:+.1f}%**,
  China **{comp.loc['China', 'co2_pct_change']:+.1f}%**,
  USA **{comp.loc['USA', 'co2_pct_change']:+.1f}%**.
- Rata-rata suhu Indonesia **{comp.loc['Indonesia', 'mean_temp']:.2f} °C**,
  peringkat **{ind_rank_temp} dari 15**.

Pola perbandingan ini **tidak dapat dipakai untuk menyimpulkan posisi riil
Indonesia di dunia** karena dataset hanya memuat 15 negara dan nilainya
indikatif/sintetis. Perbandingan tetap berguna sebagai latihan membaca tren
dan sebagai pembanding internal dataset.

## 8. Distribusi dan Outlier

![Distribusi variabel](../figures/fig_06_distribusi_variabel.png)

![Boxplot variabel](../figures/fig_08_boxplot_variabel.png)

Distribusi seluruh variabel cukup lebar dan hampir simetris. Boxplot tidak
menampilkan outlier statistik yang mencolok, konsisten dengan profiling
(IQR = 0, |z| > 3 = 0). Namun, rentang nilai suhu dan fluktuasi populasi tetap
tidak wajar secara domain. Outlier statistik yang tidak terdeteksi **bukan**
bukti data berkualitas baik.

## 9. Kelengkapan Panel

![Kelengkapan panel](../figures/fig_09_kelengkapan_panel.png)

![Tahun teramati](../figures/fig_10_tahun_teramati.png)

Panel memiliki {summary['missing_rows']} sel negara-tahun kosong (5,56%).
Indonesia kehilangan 2013 dan 2017. Negara dengan kelengkapan terendah adalah
Australia dan Japan (masing-masing 21 tahun teramati); negara terlengkap
mencapai 24 tahun. Missing tidak diimputasi pada data analitis.

## 10. Kesimpulan EDA

1. **Tren CO2 Indonesia** dalam dataset ini {('naik' if co2_trend['slope_per_tahun'] > 0 else 'turun')}
   secara marginal ({co2_trend['slope_per_tahun']:+.3f} ton/kapita/tahun) tetapi
   **tidak signifikan** (p = {p_text(co2_trend['p_value'])}).
2. **Tren suhu Indonesia** {('naik' if temp_trend['slope_per_tahun'] > 0 else 'turun')}
   sangat kecil ({temp_trend['slope_per_tahun']:+.3f} °C/tahun) dan
   **tidak signifikan** (p = {p_text(temp_trend['p_value'])}).
3. **Korelasi CO2-suhu** lemah (r = {r_text(corr['r'])}) dan tidak signifikan
   (p = {p_text(corr['p'])}); R² hanya {corr['r2']:.3f}.
4. **Posisi Indonesia** berada di peringkat {ind_rank_co2} dari 15 negara
   berdasarkan rata-rata CO2, tetapi perbandingan ini hanya berlaku internal
   dataset.
5. **Keterbatasan utama:** dataset kemungkinan sintetis, grain mentah tidak
   unik, 20 negara-tahun hilang, dan nilai beberapa variabel tidak masuk akal
   secara domain. Hasil EDA adalah latihan metodologis, bukan bukti empiris
   tentang iklim Indonesia.

## 11. Artefak

- Tabel: `tables/tb_descriptive_processed.csv`, `tables/tb_descriptive_indonesia.csv`,
  `tables/tb_correlation_tests.csv`, `tables/tb_trend_tests.csv`,
  `tables/tb_country_comparison.csv`, `tables/tb_indonesia_yearly_eda.csv`.
- Gambar: `figures/fig_01` s.d. `figures/fig_10`.
- Ringkasan mesin: `tables/eda_summary.json`.
"""
    (config.DOCS_DIR / "eda_report.md").write_text(text, encoding="utf-8")
    print(f"[eda] laporan EDA: {(config.DOCS_DIR / 'eda_report.md').relative_to(config.ROOT)}")
    print(
        f"[eda] Indonesia: r={corr['r']:.3f} (p={corr['p']:.3f}), "
        f"slope CO2={co2_trend['slope_per_tahun']:+.3f}, "
        f"slope suhu={temp_trend['slope_per_tahun']:+.3f}"
    )
    return summary


if __name__ == "__main__":
    main()
