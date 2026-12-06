
from pathlib import Path

import pandas as pd


# Project directory paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA = PROJECT_ROOT / "data" / "raw"
PROCESSED_DATA = PROJECT_ROOT / "data" / "processed"

PROCESSED_DATA.mkdir(parents=True, exist_ok=True)


def load_data():
    """Load raw Walmart datasets."""

    train = pd.read_csv(
        RAW_DATA / "train.csv",
        parse_dates=["Date"]
    )

    features = pd.read_csv(
        RAW_DATA / "features.csv",
        parse_dates=["Date"]
    )

    stores = pd.read_csv(
        RAW_DATA / "stores.csv"
    )

    return train, features, stores


def process_data():
    """Merge, clean and save Walmart sales data."""

    train, features, stores = load_data()

    # Merge sales and weekly features
    data = train.merge(
        features,
        on=["Store", "Date", "IsHoliday"],
        how="left",
        validate="many_to_one"
    )

    # Add store information
    data = data.merge(
        stores,
        on="Store",
        how="left",
        validate="many_to_one"
    )

    # Sort records chronologically
    data = data.sort_values(
        ["Store", "Dept", "Date"]
    ).reset_index(drop=True)

    # Preserve missing-value information
    markdown_columns = [
        f"MarkDown{i}" for i in range(1, 6)
    ]

    for column in markdown_columns:
        data[f"{column}_Missing"] = (
            data[column].isna().astype(int)
        )

        # Fill missing markdown values for processing
        data[column] = data[column].fillna(0)

    # Save processed dataset
    output_file = (
        PROCESSED_DATA / "sales_processed.csv"
    )

    data.to_csv(output_file, index=False)

    print("\nDATA PROCESSING COMPLETED")
    print("-------------------------")
    print("Total records:", len(data))
    print("Total columns:", len(data.columns))
    print("Date range:", data["Date"].min(), "to", data["Date"].max())
    print("Remaining missing values:", data.isna().sum().sum())
    print("Output file:", output_file)


if __name__ == "__main__":
    process_data()
