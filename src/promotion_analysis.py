
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = PROJECT_ROOT / "data" / "processed" / "weekly_sales.csv"
OUTPUT_DIR = PROJECT_ROOT / "outputs"
FIGURE_DIR = OUTPUT_DIR / "figures"

OUTPUT_DIR.mkdir(exist_ok=True)
FIGURE_DIR.mkdir(parents=True, exist_ok=True)


def analyze_promotions():
    data = pd.read_csv(DATA_FILE, parse_dates=["Date"])

    markdown_columns = [
        "MarkDown1",
        "MarkDown2",
        "MarkDown3",
        "MarkDown4",
        "MarkDown5"
    ]

    # Check which markdown columns are available
    available_columns = [
        column for column in markdown_columns
        if column in data.columns
    ]

    if not available_columns:
        raise ValueError("No markdown columns found in weekly sales data.")

    # Preserve missingness information before filling values
    data["Markdown_Data_Available"] = (
        data[available_columns].notna().any(axis=1)
    )

    data["Total_Markdown"] = data[available_columns].sum(
        axis=1,
        min_count=1
    )

    # Group sales by markdown data availability
    promotion_summary = (
        data.groupby("Markdown_Data_Available")
        .agg(
            Weeks=("Weekly_Sales", "count"),
            Average_Weekly_Sales=("Weekly_Sales", "mean"),
            Total_Weekly_Sales=("Weekly_Sales", "sum")
        )
        .reset_index()
    )

    promotion_summary["Markdown_Data_Available"] = (
        promotion_summary["Markdown_Data_Available"]
        .map({
            True: "Markdown data available",
            False: "Markdown data missing"
        })
    )

    # Holiday vs non-holiday sales
    holiday_summary = (
        data.groupby("IsHoliday")["Weekly_Sales"]
        .agg(["count", "mean", "sum"])
        .reset_index()
    )

    holiday_summary.rename(
        columns={
            "count": "Weeks",
            "mean": "Average_Weekly_Sales",
            "sum": "Total_Weekly_Sales"
        },
        inplace=True
    )

    # Save summaries
    promotion_summary.to_csv(
        OUTPUT_DIR / "promotion_summary.csv",
        index=False
    )

    holiday_summary.to_csv(
        OUTPUT_DIR / "holiday_sales_summary.csv",
        index=False
    )

    # Promotion data availability chart
    plt.figure(figsize=(9, 6))

    plt.bar(
        promotion_summary["Markdown_Data_Available"],
        promotion_summary["Average_Weekly_Sales"]
    )

    plt.title("Average Sales by Markdown Data Availability")
    plt.xlabel("Markdown Data Status")
    plt.ylabel("Average Weekly Sales")
    plt.xticks(rotation=10)
    plt.tight_layout()

    plt.savefig(
        FIGURE_DIR / "promotion_analysis.png",
        dpi=300
    )
    plt.close()

    # Holiday sales chart
    holiday_labels = holiday_summary["IsHoliday"].map({
        True: "Holiday",
        False: "Non-Holiday"
    })

    plt.figure(figsize=(8, 6))

    plt.bar(
        holiday_labels,
        holiday_summary["Average_Weekly_Sales"]
    )

    plt.title("Average Weekly Sales: Holiday vs Non-Holiday")
    plt.xlabel("Week Type")
    plt.ylabel("Average Weekly Sales")
    plt.tight_layout()

    plt.savefig(
        FIGURE_DIR / "holiday_comparison.png",
        dpi=300
    )
    plt.close()

    print("\nPROMOTION ANALYSIS COMPLETED")
    print("-----------------------------")

    print("\nMarkdown Data Availability:")
    print(promotion_summary.to_string(index=False))

    print("\nHoliday Sales Summary:")
    print(holiday_summary.to_string(index=False))

    print("\nOutput files saved in:", OUTPUT_DIR)


if __name__ == "__main__":
    analyze_promotions()
