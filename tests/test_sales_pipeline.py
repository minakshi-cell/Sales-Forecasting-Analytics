
from pathlib import Path

import pandas as pd
import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_DIR = PROJECT_ROOT / "outputs"


def test_processed_sales_file_exists():
    assert (PROCESSED_DIR / "sales_processed.csv").exists()


def test_weekly_sales_file_exists():
    assert (PROCESSED_DIR / "weekly_sales.csv").exists()


def test_processed_sales_data_quality():
    file_path = PROCESSED_DIR / "sales_processed.csv"
    df = pd.read_csv(file_path)

    required_columns = {
        "Store",
        "Dept",
        "Date",
        "Weekly_Sales",
        "IsHoliday",
    }

    assert required_columns.issubset(df.columns)
    assert len(df) > 0
    assert df["Weekly_Sales"].notna().all()
    assert df["Date"].notna().all()


def test_weekly_sales_data_quality():
    file_path = PROCESSED_DIR / "weekly_sales.csv"
    df = pd.read_csv(file_path)

    required_columns = {"Date", "Weekly_Sales", "IsHoliday"}

    assert required_columns.issubset(df.columns)
    assert len(df) == 143
    assert df["Weekly_Sales"].notna().all()
    assert (df["Weekly_Sales"] > 0).all()


def test_weekly_sales_dates_are_sorted():
    df = pd.read_csv(PROCESSED_DIR / "weekly_sales.csv")
    dates = pd.to_datetime(df["Date"])

    assert dates.is_monotonic_increasing


def test_forecast_outputs_exist():
    assert (OUTPUT_DIR / "forecast_comparison.csv").exists()
    assert (OUTPUT_DIR / "future_12_week_forecast.csv").exists()


def test_model_evaluation_results():
    file_path = OUTPUT_DIR / "model_evaluation.csv"
    df = pd.read_csv(file_path)

    assert {"Model", "MAE", "RMSE", "MAPE_Percent"}.issubset(df.columns)
    assert len(df) >= 3
    assert df[["MAE", "RMSE", "MAPE_Percent"]].notna().all().all()
    assert (df[["MAE", "RMSE", "MAPE_Percent"]] >= 0).all().all()
