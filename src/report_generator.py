import logging
from pathlib import Path
from typing import Dict

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

LOGGER = logging.getLogger(__name__)

sns.set_style("whitegrid")


def create_charts(df: pd.DataFrame, output_dir: str) -> Dict[str, Path]:
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    chart_paths = {}

    numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
    if numeric_cols:
        chart_paths["distribution"] = _save_distribution_plot(df, numeric_cols[0], output)
        if len(numeric_cols) > 1:
            chart_paths["correlation"] = _save_correlation_heatmap(df[numeric_cols], output)

    category_cols = df.select_dtypes(include=["object"]).columns.tolist()
    if category_cols:
        chart_paths["category"] = _save_category_plot(df, category_cols[0], output)

    return chart_paths


def _save_distribution_plot(df: pd.DataFrame, column: str, output_dir: Path) -> Path:
    path = output_dir / f"distribution_{column}.png"
    plt.figure(figsize=(10, 6))
    sns.histplot(df[column].dropna(), kde=True, color="#2c7fb8")
    plt.title(f"Distribution of {column.title()}")
    plt.savefig(path, bbox_inches="tight", dpi=150)
    plt.close()
    LOGGER.info("Saved distribution chart: %s", path)
    return path


def _save_correlation_heatmap(df: pd.DataFrame, output_dir: Path) -> Path:
    path = output_dir / "correlation_heatmap.png"
    corr = df.corr()
    plt.figure(figsize=(10, 8))
    sns.heatmap(corr, annot=True, cmap="Blues", fmt=".2f")
    plt.title("Correlation Heatmap")
    plt.savefig(path, bbox_inches="tight", dpi=150)
    plt.close()
    LOGGER.info("Saved correlation heatmap: %s", path)
    return path


def _save_category_plot(df: pd.DataFrame, column: str, output_dir: Path) -> Path:
    path = output_dir / f"category_{column}.png"
    counts = df[column].value_counts().nlargest(8)
    plt.figure(figsize=(10, 6))
    sns.barplot(x=counts.values, y=counts.index, palette="vlag", legend=False)
    plt.title(f"Top values for {column.title()}")
    plt.xlabel("Count")
    plt.ylabel(column.title())
    plt.savefig(path, bbox_inches="tight", dpi=150)
    plt.close()
    LOGGER.info("Saved category chart: %s", path)
    return path


def export_powerbi_ready(df: pd.DataFrame, output_dir: str) -> Dict[str, Path]:
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    exports = {}
    csv_path = output / "powerbi_export.csv"
    xlsx_path = output / "powerbi_export.xlsx"
    df.to_csv(csv_path, index=False)
    df.to_excel(xlsx_path, index=False)
    exports["csv"] = csv_path
    exports["xlsx"] = xlsx_path
    LOGGER.info("Saved Power BI ready exports: %s, %s", csv_path, xlsx_path)
    return exports
