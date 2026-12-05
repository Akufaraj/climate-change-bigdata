# -*- coding: utf-8 -*-
"""Baseline, model Ridge, dan evaluasi Tugas 3.

Desain evaluasi:
- Split berbasis waktu pada tahun target: train 2001-2017, validation
  2018-2020, test 2021-2023.
- Alpha Ridge dipilih hanya dari validation. Test dievaluasi sekali setelah
  model di-fit ulang pada train+validation.
- Baseline: rata-rata training, persistence (anomali tahun berjalan), dan
  rata-rata per negara.
- Ketidakpastian metrik test diestimasi dengan cluster bootstrap per negara.
- Stabilitas diperiksa dengan rolling-origin cross-validation dan koefisien
  antar-fold.

Jalankan dari root repositori:
    python -m src.task3_models
"""
from __future__ import annotations

import json
import warnings

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from src import config, task3_config as t3
from src.utils import save_json

MODEL_LABELS = {
    "mean": "Baseline rata-rata training",
    "persistence": "Baseline persistence",
    "country_mean": "Baseline rata-rata negara",
    "ols": "OLS tanpa regularisasi",
    "ridge": "Ridge (model utama)",
}


# ---------------------------------------------------------------------------
# Utilitas
# ---------------------------------------------------------------------------
def _safe_corr(actual: np.ndarray, predicted: np.ndarray) -> float:
    if len(actual) < 3:
        return float("nan")
    if np.std(actual) == 0 or np.std(predicted) == 0:
        return float("nan")
    return float(np.corrcoef(actual, predicted)[0, 1])


def metrics(actual, predicted, model: str, split: str) -> dict:
    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    error = actual - predicted
    mse = float(np.mean(error**2))
    return {
        "split": split,
        "model": model,
        "model_label": MODEL_LABELS[model],
        "n": int(len(actual)),
        "mae": float(mean_absolute_error(actual, predicted)),
        "rmse": float(np.sqrt(mse)),
        "r2": float(r2_score(actual, predicted)) if len(actual) > 1 else float("nan"),
        "bias": float(np.mean(error)),
        "corr": _safe_corr(actual, predicted),
        "target_std": float(np.std(actual, ddof=1)) if len(actual) > 1 else float("nan"),
        "prediction_std": float(np.std(predicted, ddof=1))
        if len(predicted) > 1
        else float("nan"),
        "mse": mse,
        "mae_median": float(np.median(np.abs(error))),
        "error_p90": float(np.quantile(np.abs(error), 0.90)),
        "error_max": float(np.max(np.abs(error))),
    }


def add_skill(metrics_df: pd.DataFrame) -> pd.DataFrame:
    result = metrics_df.copy()
    result["skill_vs_mean"] = np.nan
    for split in result["split"].unique():
        subset = result[result["split"] == split]
        baseline = subset.loc[subset["model"] == "mean", "mse"]
        if baseline.empty:
            continue
        baseline_mse = float(baseline.iloc[0])
        if baseline_mse > 0:
            result.loc[result["split"] == split, "skill_vs_mean"] = (
                1.0 - result.loc[result["split"] == split, "mse"] / baseline_mse
            )
    return result


def fit_predict_mean(train, target):
    value = float(train[target].mean())
    return lambda data: np.full(len(data), value), value


def fit_predict_country_mean(train, target):
    global_mean = float(train[target].mean())
    mapping = train.groupby("country")[target].mean().to_dict()
    return (
        lambda data: data["country"].map(mapping).fillna(global_mean).to_numpy(),
        mapping,
    )


def fit_predict_ols(train, features, target):
    model = LinearRegression()
    model.fit(train[features], train[target])
    return lambda data: model.predict(data[features]), model


def fit_predict_ridge(train, features, target, alpha):
    model = make_pipeline(StandardScaler(), Ridge(alpha=float(alpha)))
    model.fit(train[features], train[target])
    return lambda data: model.predict(data[features]), model


# ---------------------------------------------------------------------------
# Split
# ---------------------------------------------------------------------------
def get_splits(data: pd.DataFrame):
    train = data[data["split"] == "train"].copy()
    validation = data[data["split"] == "validation"].copy()
    test = data[data["split"] == "test"].copy()
    for name, subset in [
        ("train", train),
        ("validation", validation),
        ("test", test),
    ]:
        if subset.empty:
            raise ValueError(f"Split {name} kosong.")
        if subset[t3.TARGET_COLUMN].isna().any():
            raise ValueError(f"Target kosong pada split {name}.")
    return train, validation, test


# ---------------------------------------------------------------------------
# Baseline dan model
# ---------------------------------------------------------------------------
def evaluate_split(
    reference: pd.DataFrame,
    evaluation: pd.DataFrame,
    split_name: str,
    alpha: float,
    features: list[str],
    target: str,
) -> tuple[pd.DataFrame, dict, dict]:
    """Fit semua model pada ``reference`` dan evaluasi pada ``evaluation``."""
    predictions: dict[str, np.ndarray] = {}
    details: dict[str, dict] = {}

    mean_fn, mean_value = fit_predict_mean(reference, target)
    predictions["mean"] = mean_fn(evaluation)
    details["mean"] = {"training_mean": mean_value}

    predictions["persistence"] = evaluation["temp_anomaly_c"].to_numpy(dtype=float)
    details["persistence"] = {"rule": "prediksi = anomali suhu tahun berjalan"}

    country_fn, country_map = fit_predict_country_mean(reference, target)
    predictions["country_mean"] = country_fn(evaluation)
    details["country_mean"] = {"country_means": country_map}

    ols_fn, ols_model = fit_predict_ols(reference, features, target)
    predictions["ols"] = ols_fn(evaluation)
    details["ols"] = {
        "intercept": float(ols_model.intercept_),
        "coef": dict(zip(features, ols_model.coef_.astype(float))),
    }

    ridge_fn, ridge_model = fit_predict_ridge(
        reference, features, target, alpha=alpha
    )
    predictions["ridge"] = ridge_fn(evaluation)
    details["ridge"] = {
        "alpha": float(alpha),
        "intercept": float(ridge_model.named_steps["ridge"].intercept_),
        "coef_standardized": dict(
            zip(features, ridge_model.named_steps["ridge"].coef_.astype(float))
        ),
    }

    rows = []
    prediction_rows = []
    for model, predicted in predictions.items():
        rows.append(metrics(evaluation[target], predicted, model, split_name))
        for index, (_, row) in enumerate(evaluation.iterrows()):
            prediction_rows.append(
                {
                    "split": split_name,
                    "model": model,
                    "model_label": MODEL_LABELS[model],
                    "country": row["country"],
                    "region": row["region"],
                    "income_group": row["income_group"],
                    "year": int(row["year"]),
                    "target_year": int(row["target_year"]),
                    "actual": float(row[target]),
                    "prediction": float(predicted[index]),
                    "error": float(row[target] - predicted[index]),
                    "abs_error": float(abs(row[target] - predicted[index])),
                }
            )
    return pd.DataFrame(rows), pd.DataFrame(prediction_rows), details


def tune_alpha(
    train: pd.DataFrame,
    validation: pd.DataFrame,
    features: list[str],
    target: str,
) -> tuple[float, pd.DataFrame]:
    rows = []
    for alpha in t3.ALPHA_GRID:
        _, predicted, _ = evaluate_split(
            train, validation, "validation", alpha, features, target
        )
        ridge_pred = predicted[predicted["model"] == "ridge"]
        row = metrics(
            validation[target].to_numpy(),
            ridge_pred["prediction"].to_numpy(),
            "ridge",
            "validation",
        )
        row["alpha"] = float(alpha)
        rows.append(row)
    table = pd.DataFrame(rows)
    # RMSE utama; MAE sebagai tie-break; alpha terkecil bila masih seri.
    table = table.sort_values(["rmse", "mae", "alpha"]).reset_index(drop=True)
    best_alpha = float(table.iloc[0]["alpha"])
    table["rank_rmse"] = np.arange(1, len(table) + 1)
    table["selected"] = np.isclose(table["alpha"], best_alpha)
    table = table.sort_values("alpha").reset_index(drop=True)
    return best_alpha, table


# ---------------------------------------------------------------------------
# Bootstrap dan uji berpasangan
# ---------------------------------------------------------------------------
def cluster_bootstrap(
    predictions: pd.DataFrame,
    split_name: str,
    seed: int,
    n_boot: int,
) -> pd.DataFrame:
    subset = predictions[predictions["split"] == split_name].copy()
    countries = sorted(subset["country"].unique())
    rng = np.random.default_rng(seed)
    rows = []
    for model in subset["model"].unique():
        model_data = subset[subset["model"] == model].reset_index(drop=True)
        actual = model_data["actual"].to_numpy(dtype=float)
        predicted = model_data["prediction"].to_numpy(dtype=float)
        country_array = model_data["country"].to_numpy()
        estimates = {
            "mae": float(mean_absolute_error(actual, predicted)),
            "rmse": float(np.sqrt(mean_squared_error(actual, predicted))),
            "r2": float(r2_score(actual, predicted)),
        }
        draws = {key: [] for key in estimates}
        for _ in range(n_boot):
            chosen = rng.choice(countries, size=len(countries), replace=True)
            indices = np.concatenate(
                [np.flatnonzero(country_array == country) for country in chosen]
            )
            if len(indices) < 2:
                continue
            y_boot = actual[indices]
            p_boot = predicted[indices]
            if np.var(y_boot) == 0:
                continue
            draws["mae"].append(mean_absolute_error(y_boot, p_boot))
            draws["rmse"].append(np.sqrt(mean_squared_error(y_boot, p_boot)))
            draws["r2"].append(r2_score(y_boot, p_boot))
        for metric_name, estimate in estimates.items():
            values = np.asarray(draws[metric_name], dtype=float)
            rows.append(
                {
                    "split": split_name,
                    "model": model,
                    "metric": metric_name,
                    "estimate": estimate,
                    "ci_low": float(np.quantile(values, 0.025)),
                    "ci_high": float(np.quantile(values, 0.975)),
                    "n_bootstrap": int(len(values)),
                    "n_countries": len(countries),
                }
            )
    return pd.DataFrame(rows)


def paired_tests(predictions: pd.DataFrame, split_name: str) -> pd.DataFrame:
    subset = predictions[predictions["split"] == split_name]
    wide = subset.pivot_table(
        index=["country", "target_year"],
        columns="model",
        values="abs_error",
        aggfunc="first",
    ).reset_index()
    rows = []
    for baseline in ["mean", "persistence", "country_mean", "ols"]:
        if "ridge" not in wide or baseline not in wide:
            continue
        pair = wide[["ridge", baseline]].dropna()
        if len(pair) < 5:
            continue
        try:
            statistic, p_value = stats.wilcoxon(
                pair["ridge"], pair[baseline], alternative="two-sided"
            )
        except ValueError:
            statistic, p_value = float("nan"), 1.0
        diff = pair["ridge"] - pair[baseline]
        rows.append(
            {
                "split": split_name,
                "comparison": f"ridge_vs_{baseline}",
                "n_pairs": int(len(pair)),
                "median_abs_error_ridge": float(pair["ridge"].median()),
                "median_abs_error_baseline": float(pair[baseline].median()),
                "median_difference": float(diff.median()),
                "wilcoxon_statistic": float(statistic),
                "p_value": float(p_value),
                "interpretasi": (
                    "Ridge lebih baik secara signifikan (p < 0,05)"
                    if (p_value < 0.05 and diff.median() < 0)
                    else (
                        "Baseline lebih baik secara signifikan (p < 0,05)"
                        if (p_value < 0.05 and diff.median() > 0)
                        else "Tidak berbeda signifikan (p >= 0,05)"
                    )
                ),
            }
        )
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Rolling-origin CV
# ---------------------------------------------------------------------------
def rolling_origin(data: pd.DataFrame, features: list[str], target: str) -> tuple:
    metric_rows = []
    coef_rows = []
    for fold, (train_end, test_start, test_end) in enumerate(t3.ROLLING_FOLDS, 1):
        train = data[data["target_year"] <= train_end].copy()
        test = data[
            (data["target_year"] >= test_start) & (data["target_year"] <= test_end)
        ].copy()
        if train.empty or test.empty:
            continue
        metrics_df, predictions, details = evaluate_split(
            train,
            test,
            f"fold_{fold}",
            alpha=t3.DEFAULT_ALPHA,
            features=features,
            target=target,
        )
        for _, row in metrics_df.iterrows():
            row = row.to_dict()
            row.update(
                {
                    "fold": fold,
                    "train_end": train_end,
                    "test_start": test_start,
                    "test_end": test_end,
                    "n_train": int(len(train)),
                    "n_test": int(len(test)),
                }
            )
            metric_rows.append(row)
        coefs = details["ridge"]["coef_standardized"]
        for feature, value in coefs.items():
            coef_rows.append(
                {
                    "fold": fold,
                    "train_end": train_end,
                    "feature": feature,
                    "coef_standardized": float(value),
                }
            )
    return pd.DataFrame(metric_rows), pd.DataFrame(coef_rows)


# ---------------------------------------------------------------------------
# Error analysis
# ---------------------------------------------------------------------------
def residual_tables(predictions: pd.DataFrame) -> dict[str, pd.DataFrame]:
    test = predictions[
        (predictions["split"] == "test") & (predictions["model"] == "ridge")
    ].copy()

    def aggregate(group_column: str, label: str) -> pd.DataFrame:
        rows = []
        for value, group in test.groupby(group_column):
            rows.append(
                {
                    label: value,
                    "n": int(len(group)),
                    "mae": float(group["abs_error"].mean()),
                    "rmse": float(np.sqrt((group["error"] ** 2).mean())),
                    "bias": float(group["error"].mean()),
                    "mean_actual": float(group["actual"].mean()),
                    "mean_prediction": float(group["prediction"].mean()),
                }
            )
        return pd.DataFrame(rows).sort_values("mae", ascending=False)

    by_country = aggregate("country", "country")
    by_year = aggregate("target_year", "target_year")
    by_region = aggregate("region", "region")
    by_income = aggregate("income_group", "income_group")

    worst = test.sort_values("abs_error", ascending=False).head(10)
    worst = worst[
        [
            "country",
            "target_year",
            "actual",
            "prediction",
            "error",
            "abs_error",
        ]
    ].copy()

    return {
        "by_country": by_country,
        "by_year": by_year,
        "by_region": by_region,
        "by_income": by_income,
        "worst": worst,
    }


def lag_autocorrelation(data: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for country, group in data.groupby("country"):
        if len(group) < 5:
            continue
        r, p_value = stats.pearsonr(
            group["temp_anomaly_c"], group[t3.TARGET_COLUMN]
        )
        rows.append(
            {
                "country": country,
                "n_pairs": int(len(group)),
                "lag1_r": float(r),
                "p_value": float(p_value),
            }
        )
    pooled_r, pooled_p = stats.pearsonr(
        data["temp_anomaly_c"], data[t3.TARGET_COLUMN]
    )
    rows.append(
        {
            "country": "POOLED",
            "n_pairs": int(len(data)),
            "lag1_r": float(pooled_r),
            "p_value": float(pooled_p),
        }
    )
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> dict:
    warnings.filterwarnings("ignore", category=ConvergenceWarning)
    t3.ensure_dirs()

    data = pd.read_csv(t3.MODELING_FILE, encoding="utf-8-sig")
    features = t3.FEATURES
    target = t3.TARGET_COLUMN
    train, validation, test = get_splits(data)

    # 1. Tuning alpha hanya pada validation.
    best_alpha, alpha_table = tune_alpha(train, validation, features, target)

    # 2. Evaluasi validation (model dilatih pada train saja).
    val_metrics, val_predictions, val_details = evaluate_split(
        train, validation, "validation", best_alpha, features, target
    )

    # 3. Refit pada train+validation, lalu evaluasi test sekali.
    train_final = pd.concat([train, validation], ignore_index=True)
    test_metrics, test_predictions, test_details = evaluate_split(
        train_final, test, "test", best_alpha, features, target
    )

    # 3b. Sensitivitas alpha pada test, hanya untuk transparansi. Tidak dipakai
    # untuk memilih model.
    test_alpha_rows = []
    for alpha in t3.ALPHA_GRID:
        _, predicted_alpha, _ = evaluate_split(
            train_final, test, "test", alpha, features, target
        )
        ridge_pred = predicted_alpha[predicted_alpha["model"] == "ridge"]
        row = metrics(
            test[target].to_numpy(),
            ridge_pred["prediction"].to_numpy(),
            "ridge",
            "test",
        )
        row["alpha"] = float(alpha)
        row["rank_rmse"] = np.nan
        row["selected"] = bool(np.isclose(alpha, best_alpha))
        test_alpha_rows.append(row)
    alpha_table = pd.concat(
        [alpha_table, pd.DataFrame(test_alpha_rows)], ignore_index=True
    )
    alpha_table.to_csv(
        config.TABLE_DIR / "t3_alpha_sensitivity.csv",
        index=False,
        encoding="utf-8-sig",
    )

    metrics_df = add_skill(pd.concat([val_metrics, test_metrics], ignore_index=True))
    predictions = pd.concat([val_predictions, test_predictions], ignore_index=True)

    metrics_df.to_csv(
        config.TABLE_DIR / "t3_metrics.csv", index=False, encoding="utf-8-sig"
    )
    predictions[predictions["split"] == "validation"].to_csv(
        config.TABLE_DIR / "t3_predictions_validation.csv",
        index=False,
        encoding="utf-8-sig",
    )
    predictions[predictions["split"] == "test"].to_csv(
        config.TABLE_DIR / "t3_predictions_test.csv",
        index=False,
        encoding="utf-8-sig",
    )

    # 4. Bootstrap dan uji berpasangan pada test.
    bootstrap = cluster_bootstrap(
        predictions, "test", seed=t3.RANDOM_SEED, n_boot=t3.N_BOOTSTRAP
    )
    bootstrap.to_csv(
        config.TABLE_DIR / "t3_bootstrap_ci.csv",
        index=False,
        encoding="utf-8-sig",
    )
    paired = paired_tests(predictions, "test")
    paired.to_csv(
        config.TABLE_DIR / "t3_paired_tests.csv",
        index=False,
        encoding="utf-8-sig",
    )

    # 5. Rolling-origin CV dan stabilitas koefisien.
    rolling, coef_folds = rolling_origin(data, features, target)
    rolling.to_csv(
        config.TABLE_DIR / "t3_rolling_cv.csv", index=False, encoding="utf-8-sig"
    )
    if not coef_folds.empty:
        stability = (
            coef_folds.groupby("feature")["coef_standardized"]
            .agg(["mean", "std", "min", "max", "count"])
            .reset_index()
            .rename(
                columns={
                    "mean": "coef_mean",
                    "std": "coef_std",
                    "min": "coef_min",
                    "max": "coef_max",
                    "count": "n_folds",
                }
            )
        )
        stability["label"] = stability["feature"].map(t3.FEATURE_LABELS)
        positive_share = (
            coef_folds.assign(positive=coef_folds["coef_standardized"] > 0)
            .groupby("feature")["positive"]
            .mean()
            .rename("positive_share")
        )
        stability = stability.merge(
            positive_share, left_on="feature", right_index=True, how="left"
        )
        stability["dominant_sign_share"] = stability["positive_share"].where(
            stability["positive_share"] >= 0.5, 1 - stability["positive_share"]
        )
        stability = stability.sort_values("coef_mean", key=lambda s: s.abs(), ascending=False)
        stability.to_csv(
            config.TABLE_DIR / "t3_coefficient_stability.csv",
            index=False,
            encoding="utf-8-sig",
        )
    else:
        stability = pd.DataFrame()

    # 6. Koefisien model final (train+validation) pada skala terstandar.
    final_coef = pd.DataFrame(
        {
            "feature": features,
            "label": [t3.FEATURE_LABELS[name] for name in features],
            "coef_standardized": [
                test_details["ridge"]["coef_standardized"][name] for name in features
            ],
        }
    )
    final_coef["abs_coef"] = final_coef["coef_standardized"].abs()
    final_coef = final_coef.sort_values("abs_coef", ascending=False).reset_index(
        drop=True
    )
    final_coef["rank"] = np.arange(1, len(final_coef) + 1)
    final_coef.to_csv(
        config.TABLE_DIR / "t3_coefficients.csv",
        index=False,
        encoding="utf-8-sig",
    )

    # 7. Analisis residual dan autokorelasi lag-1.
    residuals = residual_tables(predictions)
    residuals["by_country"].to_csv(
        config.TABLE_DIR / "t3_residual_by_country.csv",
        index=False,
        encoding="utf-8-sig",
    )
    residuals["by_year"].to_csv(
        config.TABLE_DIR / "t3_residual_by_year.csv",
        index=False,
        encoding="utf-8-sig",
    )
    residuals["by_region"].to_csv(
        config.TABLE_DIR / "t3_residual_by_region.csv",
        index=False,
        encoding="utf-8-sig",
    )
    residuals["by_income"].to_csv(
        config.TABLE_DIR / "t3_residual_by_income.csv",
        index=False,
        encoding="utf-8-sig",
    )
    residuals["worst"].to_csv(
        config.TABLE_DIR / "t3_worst_errors.csv",
        index=False,
        encoding="utf-8-sig",
    )
    lag_table = lag_autocorrelation(data)
    lag_table.to_csv(
        config.TABLE_DIR / "t3_lag_autocorrelation.csv",
        index=False,
        encoding="utf-8-sig",
    )

    # 8. Ringkasan mesin.
    def metric_value(split: str, model: str, column: str) -> float:
        subset = metrics_df[
            (metrics_df["split"] == split) & (metrics_df["model"] == model)
        ]
        return float(subset.iloc[0][column])

    summary = {
        "experiment_version": t3.EXPERIMENT_VERSION,
        "data_version": t3.DATA_VERSION,
        "random_seed": t3.RANDOM_SEED,
        "target": target,
        "features": features,
        "split_sizes": {
            "train": int(len(train)),
            "validation": int(len(validation)),
            "test": int(len(test)),
        },
        "split_target_years": {
            "train": [int(train["target_year"].min()), int(train["target_year"].max())],
            "validation": [
                int(validation["target_year"].min()),
                int(validation["target_year"].max()),
            ],
            "test": [int(test["target_year"].min()), int(test["target_year"].max())],
        },
        "selected_alpha": float(best_alpha),
        "alpha_grid": t3.ALPHA_GRID,
        "model": "Ridge regression dengan StandardScaler",
        "baseline": ["mean", "persistence", "country_mean", "ols"],
        "metrics": metrics_df.to_dict(orient="records"),
        "bootstrap_ci": bootstrap.to_dict(orient="records"),
        "paired_tests": paired.to_dict(orient="records"),
        "rolling_cv": rolling.to_dict(orient="records"),
        "coefficient_stability": stability.to_dict(orient="records"),
        "final_coefficients": final_coef.to_dict(orient="records"),
        "residual_by_country": residuals["by_country"].to_dict(orient="records"),
        "residual_by_year": residuals["by_year"].to_dict(orient="records"),
        "residual_by_region": residuals["by_region"].to_dict(orient="records"),
        "residual_by_income": residuals["by_income"].to_dict(orient="records"),
        "worst_errors": residuals["worst"].to_dict(orient="records"),
        "lag_autocorrelation": lag_table.to_dict(orient="records"),
        "key_results": {
            "validation_ridge_mae": metric_value("validation", "ridge", "mae"),
            "validation_ridge_rmse": metric_value("validation", "ridge", "rmse"),
            "validation_ridge_r2": metric_value("validation", "ridge", "r2"),
            "test_ridge_mae": metric_value("test", "ridge", "mae"),
            "test_ridge_rmse": metric_value("test", "ridge", "rmse"),
            "test_ridge_r2": metric_value("test", "ridge", "r2"),
            "test_mean_mae": metric_value("test", "mean", "mae"),
            "test_mean_rmse": metric_value("test", "mean", "rmse"),
            "test_mean_r2": metric_value("test", "mean", "r2"),
            "test_persistence_mae": metric_value("test", "persistence", "mae"),
            "test_persistence_r2": metric_value("test", "persistence", "r2"),
            "test_country_mean_mae": metric_value("test", "country_mean", "mae"),
            "test_country_mean_r2": metric_value("test", "country_mean", "r2"),
            "test_ridge_skill_vs_mean": metric_value("test", "ridge", "skill_vs_mean"),
            "ridge_prediction_std_ratio": (
                metric_value("test", "ridge", "prediction_std")
                / metric_value("test", "ridge", "target_std")
            ),
        },
        "leakage_controls": [
            "Target memakai tahun t+1; fitur hanya tahun t.",
            "Pasangan tahun tidak berurutan dibuang.",
            "StandardScaler di-fit di dalam pipeline pada data latih.",
            "Alpha dipilih hanya dari validation; test tidak dipakai untuk tuning.",
            "Model final di-fit ulang pada train+validation sebelum test.",
        ],
    }
    save_json(summary, t3.SUMMARY_JSON)

    print(f"Alpha terpilih: {best_alpha}")
    print("\nMetrik validation dan test:")
    print(
        metrics_df[
            [
                "split",
                "model",
                "n",
                "mae",
                "rmse",
                "r2",
                "bias",
                "skill_vs_mean",
            ]
        ]
        .round(4)
        .to_string(index=False)
    )
    print(f"\nRingkasan disimpan di: {t3.SUMMARY_JSON}")
    return summary


if __name__ == "__main__":
    main()
