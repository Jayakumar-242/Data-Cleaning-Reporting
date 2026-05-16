import argparse
import json
import logging
import sys
import os
from pathlib import Path

# Add src folder to Python path
sys.path.append(os.path.abspath("src"))

from data_cleaning_reporting import (
    clean_data,
    generate_summary,
    load_data,
    save_clean_data,
    save_summary_as_excel,
)

from report_generator import (
    create_charts,
    export_powerbi_ready,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

LOGGER = logging.getLogger(__name__)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run automated data cleaning and reporting."
    )

    parser.add_argument(
        "--input",
        required=True,
        help="Path to source CSV or Excel file",
    )

    parser.add_argument(
        "--output",
        required=True,
        help="Output folder path",
    )

    return parser


def main() -> None:

    parser = build_parser()
    args = parser.parse_args()

    source_path = Path(args.input)
    output_dir = Path(args.output)

    output_dir.mkdir(parents=True, exist_ok=True)

    LOGGER.info("🚀 Starting Data Cleaning Pipeline")

    # Load dataset
    df = load_data(str(source_path))

    LOGGER.info("✅ Dataset Loaded Successfully")

    # Clean data
    cleaned_df = clean_data(df)

    LOGGER.info("✅ Data Cleaning Completed")

    # Save cleaned dataset
    cleaned_file = save_clean_data(
        cleaned_df,
        str(output_dir / "cleaned_data.xlsx")
    )

    # Generate summary
    summary = generate_summary(cleaned_df)

    # Save summary report
    summary_file = save_summary_as_excel(
        summary,
        str(output_dir / "summary_report.xlsx")
    )

    # Generate charts
    chart_paths = create_charts(
        cleaned_df,
        str(output_dir / "charts")
    )

    # Export Power BI ready files
    powerbi_files = export_powerbi_ready(
        cleaned_df,
        str(output_dir / "powerbi_exports")
    )

    # Save metadata
    metadata_path = output_dir / "pipeline_metadata.json"

    with metadata_path.open("w", encoding="utf-8") as fp:

        json.dump(
            {
                "cleaned_file": str(cleaned_file),
                "summary_file": str(summary_file),
                "charts": {
                    name: str(path)
                    for name, path in chart_paths.items()
                },
                "powerbi_exports": {
                    name: str(path)
                    for name, path in powerbi_files.items()
                },
                "row_count": summary["rows"],
                "column_count": summary["columns"],
            },
            fp,
            indent=4,
        )

    LOGGER.info("🎉 Data Cleaning & Reporting Completed Successfully")
    LOGGER.info("📁 Outputs saved in: %s", output_dir.resolve())


if __name__ == "__main__":
    main()