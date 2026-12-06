
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent

PROCESSED_DATA = PROJECT_ROOT / "data" / "processed"
RAW_DATA = PROJECT_ROOT / "data" / "raw"


def prepare_weekly_sales():

    # Load processed sales data
    sales = pd.read_csv(
        PROCESSED_DATA / "sales_processed.csv",
        parse_dates=["Date"]
    )

    # Aggregate total sales by week
    weekly_sales = (
        sales.groupby("Date")
        .agg(
            Weekly_Sales=("Weekly_Sales", "sum"),
            IsHoliday=("IsHoliday", "max")
        )
        .reset_index()
    )

    # Load original store-level features separately
    # to avoid duplicating markdown values across departments
    features = pd.read_csv(
        RAW_DATA / "features.csv",
        parse_dates=["Date"]
    )

    markdown_columns = [
        f"MarkDown{i}" for i in range(1, 6)
    ]

    # Aggregate promotional and economic features by date
    weekly_features = (
        features.groupby("Date")
        .agg(
            **{
                column: (column, lambda values: values.sum(min_count=1))
                for column in markdown_columns
            },
            Temperature=("Temperature", "mean"),
            Fuel_Price=("Fuel_Price", "mean"),
            CPI=("CPI", "mean"),
            Unemployment=("Unemployment", "mean")
        )
        .reset_index()
    )

    # Merge weekly sales and features
    weekly_data = weekly_sales.merge(
        weekly_features,
        on="Date",
        how="left",
        validate="one_to_one"
    )

    # Sort by date
    weekly_data = weekly_data.sort_values("Date")

    # Save weekly dataset
    output_file = (
        PROCESSED_DATA / "weekly_sales.csv"
    )

    weekly_data.to_csv(output_file, index=False)

    print("\nWEEKLY TIME SERIES PREPARATION COMPLETED")
    print("----------------------------------------")
    print("Total weeks:", len(weekly_data))
    print("Total columns:", len(weekly_data.columns))
    print("Date range:",
          weekly_data["Date"].min(),
          "to",
          weekly_data["Date"].max())
    print("Missing values:")
    print(weekly_data.isna().sum())
    print("Output file:", output_file)


if __name__ == "__main__":
    prepare_weekly_sales()
