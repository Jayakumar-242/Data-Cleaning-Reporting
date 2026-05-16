# Data Cleaning & Reporting Automation

A professional Python project for automated data preprocessing, cleaning, and reporting.
This repository uses modern tooling to ingest raw tabular data, handle missing values and duplicates, normalize data, and generate automated visual summaries and Excel reports.

## Key Features

- Automated data cleaning workflow using Python and pandas
- Handles missing values, duplicate rows, and inconsistent text formatting
- Generates Excel reports and Power BI-ready exports
- Creates visual summaries with charts saved as PNG files
- Includes a reproducible example dataset and a notebook demo

## Project Structure

- `src/` - core Python modules for cleaning and reporting
- `data/` - sample raw dataset and cleaned outputs
- `reports/` - generated summary reports and dashboards
- `outputs/` - chart and export artifacts
- `notebooks/` - demo notebook with end-to-end workflow

## Installation

1. Create a Python virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\activate
```

2. Install dependencies

```powershell
pip install -r requirements.txt
```

## Usage

```powershell
python scripts\run_report.py --input data\sample_raw_data.csv --output outputs
```

This command performs data cleaning, saves a cleaned dataset, exports an Excel report, and writes summary charts.

## Notebook Demo

Open `notebooks/data_cleaning_reporting_demo.ipynb` to explore the workflow interactively.

## Modern Technology and Best Practices

- Uses pandas for robust data processing
- Saves polished Excel reports with `openpyxl`
- Exports charts using `matplotlib` and `seaborn`
- Organizes code into reusable modules and a CLI entrypoint
