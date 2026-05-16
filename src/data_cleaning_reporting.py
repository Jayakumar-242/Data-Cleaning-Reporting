import logging
from pathlib import Path
from typing import Dict

import numpy as np
import pandas as pd

LOGGER = logging.getLogger(__name__)

FILL_STRATEGIES = {
    "numeric": "median",
    "categorical": "mode",
    "datetime": "ffill",
}


def load_data(source_path: str) -> pd.DataFrame:
    path = Path(source_path)
    LOGGER.info("Loading data from %s", path)
    if path.suffix.lower() == ".csv":
        return pd.read_csv(path)
    return pd.read_excel(path)


def standardize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [col.strip().lower().replace(" ", "_") for col in df.columns]
    return df


def clean_strings(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    string_cols = df.select_dtypes(include=["object"]).columns
    for col in string_cols:
        df[col] = df[col].astype(str).str.strip().replace({"nan": np.nan})
    return df


def fill_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for column in df.columns:
        if pd.api.types.is_numeric_dtype(df[column]):
            value = df[column].median()
            df[column] = df[column].fillna(value)
        elif pd.api.types.is_datetime64_any_dtype(df[column]):
            df[column] = df[column].fillna(method="ffill").fillna(method="bfill")
        else:
            mode = df[column].mode(dropna=True)
            if not mode.empty:
                df[column] = df[column].fillna(mode.iloc[0])
            else:
                df[column] = df[column].fillna("Unknown")
    return df


def detect_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    duplicate_rows = df.duplicated(keep="first")
    if duplicate_rows.any():
        LOGGER.info("Removing %d duplicate rows", duplicate_rows.sum())
        return df.loc[~duplicate_rows].reset_index(drop=True)
    return df.reset_index(drop=True)


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    LOGGER.info("Starting data cleaning pipeline")
    df = standardize_column_names(df)
    df = clean_strings(df)
    df = detect_duplicates(df)
    df = df.apply(lambda x: x.str.strip() if x.dtype == object else x)

    for col in df.select_dtypes(include=["object"]).columns:
        if df[col].str.lower().isin(["n/a", "na", "none", "null"]).any():
            df[col] = df[col].replace({"n/a": np.nan, "na": np.nan, "none": np.nan, "null": np.nan})

    df = fill_missing_values(df)

    if "date" in df.columns and not pd.api.types.is_datetime64_any_dtype(df["date"]):
        df["date"] = pd.to_datetime(df["date"], errors="coerce")

    if {"sales", "cost"}.issubset(df.columns):
        df["profit"] = df["sales"] - df["cost"]
        df["margin"] = np.where(df["sales"] != 0, df["profit"] / df["sales"], 0.0)

    LOGGER.info("Data cleaning complete with %d rows and %d columns", df.shape[0], df.shape[1])
    return df


def generate_summary(df: pd.DataFrame) -> Dict[str, object]:
    summary = {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "missing_values": int(df.isna().sum().sum()),
        "duplicates_removed": int(df.duplicated().sum()),
        "numeric_summary": df.select_dtypes(include=["number"]).describe().to_dict(),
        "top_categories": {
            col: df[col].value_counts().head(5).to_dict()
            for col in df.select_dtypes(include=["object"]).columns
        },
    }
    return summary


def save_clean_data(df: pd.DataFrame, output_path: str) -> Path:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.suffix.lower() == ".xlsx":
        df.to_excel(output, index=False)
    else:
        df.to_csv(output, index=False)
    LOGGER.info("Saved cleaned data to %s", output)
    return output


def save_summary_as_excel(summary: Dict[str, object], output_path: str) -> Path:
    workbook = Path(output_path)
    workbook.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(workbook, engine="openpyxl") as writer:
        pd.DataFrame([summary])["rows columns missing_values duplicates_removed".split()].to_excel(writer, sheet_name="overview", index=False)
        if isinstance(summary.get("numeric_summary"), dict):
            for field, stats in summary["numeric_summary"].items():
                pd.DataFrame(stats, index=[field]).to_excel(writer, sheet_name=f"num_{field}")
    LOGGER.info("Saved summary workbook to %s", workbook)
    return workbook
