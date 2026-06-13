"""BRFSS diabetes risk factor statistical analysis.

This script runs a compact descriptive analysis and multivariable logistic
regression using either the full BRFSS 2015 diabetes binary dataset or the
included sample dataset for demo purposes.
"""

from __future__ import annotations

import os
import warnings
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("MPLCONFIGDIR", str(PROJECT_ROOT / ".matplotlib_cache"))
(PROJECT_ROOT / ".matplotlib_cache").mkdir(exist_ok=True)

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm


DATA_DIR = PROJECT_ROOT / "data"
FULL_DATA = DATA_DIR / "diabetes_binary_health_indicators_BRFSS2015.csv"
SAMPLE_DATA = DATA_DIR / "sample_diabetes_binary_health_indicators_BRFSS2015.csv"
TABLE_DIR = PROJECT_ROOT / "outputs" / "tables"
FIGURE_DIR = PROJECT_ROOT / "outputs" / "figures"

OUTCOME = "Diabetes_binary"
PREDICTORS = [
    "HighBP",
    "HighChol",
    "BMI",
    "PhysActivity",
    "Smoker",
    "Sex",
    "Age",
    "Education",
    "Income",
]
REQUIRED_COLUMNS = [OUTCOME] + PREDICTORS


def ensure_output_dirs() -> None:
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)


def load_data() -> tuple[pd.DataFrame, str]:
    if FULL_DATA.exists():
        print(f"Using full data: {FULL_DATA}")
        return pd.read_csv(FULL_DATA), "full"

    if SAMPLE_DATA.exists():
        print(f"Using sample data: {SAMPLE_DATA}")
        print("Warning: sample data is for demo only; results may be unstable.")
        return pd.read_csv(SAMPLE_DATA), "sample"

    raise FileNotFoundError(
        "No dataset found. Place the complete BRFSS 2015 diabetes binary dataset at "
        "data/diabetes_binary_health_indicators_BRFSS2015.csv, or keep the demo sample at "
        "data/sample_diabetes_binary_health_indicators_BRFSS2015.csv."
    )


def prepare_data(df: pd.DataFrame) -> pd.DataFrame:
    missing = [column for column in REQUIRED_COLUMNS if column not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")

    analysis_df = df[REQUIRED_COLUMNS].copy()
    for column in REQUIRED_COLUMNS:
        analysis_df[column] = pd.to_numeric(analysis_df[column], errors="coerce")

    before = len(analysis_df)
    analysis_df = analysis_df.dropna(subset=REQUIRED_COLUMNS)
    dropped = before - len(analysis_df)
    if dropped:
        print(f"Warning: dropped {dropped} rows with missing/non-numeric analysis values.")

    analysis_df[OUTCOME] = analysis_df[OUTCOME].astype(int)
    invalid_outcome = ~analysis_df[OUTCOME].isin([0, 1])
    if invalid_outcome.any():
        removed = int(invalid_outcome.sum())
        analysis_df = analysis_df.loc[~invalid_outcome].copy()
        print(f"Warning: removed {removed} rows with non-binary Diabetes_binary values.")

    if analysis_df[OUTCOME].nunique() < 2:
        raise ValueError("Diabetes_binary must contain both 0 and 1 for this analysis.")

    return analysis_df


def write_data_overview(df: pd.DataFrame, data_source: str) -> None:
    diabetes_count = int((df[OUTCOME] == 1).sum())
    no_diabetes_count = int((df[OUTCOME] == 0).sum())
    overview = pd.DataFrame(
        [
            {
                "sample_size": int(len(df)),
                "diabetes_count": diabetes_count,
                "no_diabetes_count": no_diabetes_count,
                "diabetes_proportion": diabetes_count / len(df),
                "data_source": data_source,
            }
        ]
    )
    overview.to_csv(TABLE_DIR / "data_overview.csv", index=False)


def write_descriptive_summary(df: pd.DataFrame) -> None:
    metrics = [
        ("HighBP proportion", "HighBP", "mean"),
        ("HighChol proportion", "HighChol", "mean"),
        ("PhysActivity proportion", "PhysActivity", "mean"),
        ("Smoker proportion", "Smoker", "mean"),
        ("Sex proportion", "Sex", "mean"),
        ("BMI mean", "BMI", "mean"),
        ("BMI std", "BMI", "std"),
        ("Age mean", "Age", "mean"),
        ("Education mean", "Education", "mean"),
        ("Income mean", "Income", "mean"),
    ]

    rows = []
    for label, column, agg_func in metrics:
        grouped = df.groupby(OUTCOME)[column].agg(agg_func)
        rows.append(
            {
                "metric": label,
                "no_diabetes": grouped.get(0, np.nan),
                "diabetes": grouped.get(1, np.nan),
            }
        )

    pd.DataFrame(rows).to_csv(TABLE_DIR / "descriptive_summary.csv", index=False)


def fit_logistic_regression(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    messages: list[str] = []
    x = sm.add_constant(df[PREDICTORS], has_constant="add")
    y = df[OUTCOME]

    result = None
    try:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            result = sm.Logit(y, x).fit(disp=False, maxiter=200)
            for warning in caught:
                messages.append(str(warning.message))

        if hasattr(result, "mle_retvals") and not result.mle_retvals.get("converged", True):
            messages.append("Logit model did not fully converge.")

    except Exception as exc:
        messages.append(f"Logit failed: {exc}. Trying GLM Binomial instead.")
        try:
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                result = sm.GLM(y, x, family=sm.families.Binomial()).fit()
                for warning in caught:
                    messages.append(str(warning.message))
        except Exception as glm_exc:
            messages.append(f"GLM Binomial also failed: {glm_exc}")
            empty = pd.DataFrame(
                columns=["variable", "coefficient", "odds_ratio", "ci_lower", "ci_upper", "p_value"]
            )
            empty.to_csv(TABLE_DIR / "logistic_regression_results.csv", index=False)
            return empty, messages

    params = result.params
    conf = result.conf_int()
    rows = []
    for variable in params.index:
        if variable == "const":
            continue
        coefficient = params[variable]
        ci_lower, ci_upper = conf.loc[variable]
        rows.append(
            {
                "variable": variable,
                "coefficient": coefficient,
                "odds_ratio": np.exp(coefficient),
                "ci_lower": np.exp(ci_lower),
                "ci_upper": np.exp(ci_upper),
                "p_value": result.pvalues[variable],
            }
        )

    results = pd.DataFrame(rows)
    results.to_csv(TABLE_DIR / "logistic_regression_results.csv", index=False)
    return results, messages


def status_labels(index_values: pd.Index | list[float] | np.ndarray) -> list[str]:
    labels = {0: "No Diabetes", 1: "Diabetes"}
    return [labels.get(int(value), str(value)) for value in index_values]


def save_bar(values: pd.Series, title: str, ylabel: str, filename: str, labels: list[str] | None = None) -> None:
    plt.figure(figsize=(7, 4.5))
    x = np.arange(len(values))
    plt.bar(x, values.values, color="#4C78A8")
    plt.xticks(x, labels if labels is not None else [str(value) for value in values.index])
    plt.title(title)
    plt.ylabel(ylabel)
    plt.tight_layout()
    plt.savefig(FIGURE_DIR / filename, dpi=160)
    plt.close()


def diabetes_rate_by_group(df: pd.DataFrame, column: str) -> pd.Series:
    return df.groupby(column)[OUTCOME].mean().sort_index()


def make_figures(df: pd.DataFrame, regression_results: pd.DataFrame) -> None:
    distribution = df[OUTCOME].value_counts().sort_index()
    save_bar(
        distribution,
        "Diabetes Status Distribution",
        "Count",
        "diabetes_distribution.png",
        labels=status_labels(distribution.index),
    )

    highbp_rate = diabetes_rate_by_group(df, "HighBP")
    save_bar(
        highbp_rate,
        "Diabetes Proportion by High Blood Pressure",
        "Diabetes Proportion",
        "diabetes_by_highbp.png",
        labels=["No HighBP", "HighBP"][: len(highbp_rate)],
    )

    highchol_rate = diabetes_rate_by_group(df, "HighChol")
    save_bar(
        highchol_rate,
        "Diabetes Proportion by High Cholesterol",
        "Diabetes Proportion",
        "diabetes_by_highchol.png",
        labels=["No HighChol", "HighChol"][: len(highchol_rate)],
    )

    bmi_groups = [df.loc[df[OUTCOME] == value, "BMI"] for value in [0, 1]]
    plt.figure(figsize=(7, 4.5))
    plt.boxplot(bmi_groups, showfliers=False)
    plt.xticks([1, 2], ["No Diabetes", "Diabetes"])
    plt.title("BMI by Diabetes Status")
    plt.ylabel("BMI")
    plt.tight_layout()
    plt.savefig(FIGURE_DIR / "bmi_by_diabetes_status.png", dpi=160)
    plt.close()

    age_rate = diabetes_rate_by_group(df, "Age")
    save_bar(age_rate, "Diabetes Proportion by Age Group", "Diabetes Proportion", "diabetes_by_age_group.png")

    income_rate = diabetes_rate_by_group(df, "Income")
    save_bar(
        income_rate,
        "Diabetes Proportion by Income Group",
        "Diabetes Proportion",
        "diabetes_by_income_group.png",
    )

    make_forest_plot(regression_results)


def make_forest_plot(regression_results: pd.DataFrame) -> None:
    if regression_results.empty:
        plt.figure(figsize=(7, 4))
        plt.text(0.5, 0.5, "Logistic regression results unavailable", ha="center", va="center")
        plt.axis("off")
        plt.tight_layout()
        plt.savefig(FIGURE_DIR / "odds_ratio_forest_plot.png", dpi=160)
        plt.close()
        return

    plot_df = regression_results.replace([np.inf, -np.inf], np.nan).dropna(
        subset=["odds_ratio", "ci_lower", "ci_upper"]
    )
    if plot_df.empty:
        plt.figure(figsize=(7, 4))
        plt.text(0.5, 0.5, "Finite odds ratio results unavailable", ha="center", va="center")
        plt.axis("off")
        plt.tight_layout()
        plt.savefig(FIGURE_DIR / "odds_ratio_forest_plot.png", dpi=160)
        plt.close()
        return

    plot_df = plot_df.sort_values("odds_ratio")
    y_pos = np.arange(len(plot_df))
    lower_error = plot_df["odds_ratio"] - plot_df["ci_lower"]
    upper_error = plot_df["ci_upper"] - plot_df["odds_ratio"]

    plt.figure(figsize=(8, max(4.5, len(plot_df) * 0.45)))
    plt.errorbar(
        plot_df["odds_ratio"],
        y_pos,
        xerr=[lower_error, upper_error],
        fmt="o",
        color="#2F5597",
        ecolor="#8FAADC",
        capsize=3,
    )
    plt.axvline(1, color="#666666", linestyle="--", linewidth=1)
    plt.yticks(y_pos, plot_df["variable"])
    plt.xlabel("Odds Ratio (log scale)")
    plt.title("Adjusted Odds Ratios from Logistic Regression")
    plt.xscale("log")
    plt.tight_layout()
    plt.savefig(FIGURE_DIR / "odds_ratio_forest_plot.png", dpi=160)
    plt.close()


def main() -> None:
    ensure_output_dirs()
    raw_df, data_source = load_data()
    df = prepare_data(raw_df)

    write_data_overview(df, data_source)
    write_descriptive_summary(df)
    regression_results, model_messages = fit_logistic_regression(df)
    make_figures(df, regression_results)

    print(f"Rows analyzed: {len(df)}")
    print(f"Tables saved to: {TABLE_DIR}")
    print(f"Figures saved to: {FIGURE_DIR}")

    for message in model_messages:
        print(f"Warning: {message}")

    if data_source == "sample":
        print("Warning: this run used sample data, so statistical estimates are for demo only.")


if __name__ == "__main__":
    main()
