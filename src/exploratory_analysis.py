
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = PROJECT_ROOT / "data" / "processed" / "weekly_sales.csv"
FIGURE_DIR = PROJECT_ROOT / "outputs" / "figures"

FIGURE_DIR.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid")


def run_analysis():

    data = pd.read_csv(DATA_FILE, parse_dates=["Date"])

    # 1. Weekly sales trend
    plt.figure(figsize=(13, 6))
    plt.plot(data["Date"], data["Weekly_Sales"])
    plt.title("Walmart Weekly Sales Trend")
    plt.xlabel("Date")
    plt.ylabel("Weekly Sales")
    plt.tight_layout()
    plt.savefig(FIGURE_DIR / "sales_trend.png", dpi=300)
    plt.close()

    # 2. Monthly sales pattern
    data["Month"] = data["Date"].dt.month

    monthly_sales = data.groupby("Month")["Weekly_Sales"].mean()

    plt.figure(figsize=(11, 5))
    sns.barplot(x=monthly_sales.index, y=monthly_sales.values)
    plt.title("Average Weekly Sales by Month")
    plt.xlabel("Month")
    plt.ylabel("Average Weekly Sales")
    plt.tight_layout()
    plt.savefig(FIGURE_DIR / "monthly_sales.png", dpi=300)
    plt.close()

    # 3. Holiday vs non-holiday sales
    holiday_sales = data.groupby("IsHoliday")["Weekly_Sales"].mean()

    plt.figure(figsize=(8, 5))
    sns.barplot(
        x=["Non-Holiday", "Holiday"],
        y=[holiday_sales.get(False, 0), holiday_sales.get(True, 0)]
    )
    plt.title("Average Sales: Holiday vs Non-Holiday")
    plt.ylabel("Average Weekly Sales")
    plt.tight_layout()
    plt.savefig(FIGURE_DIR / "holiday_sales.png", dpi=300)
    plt.close()

    print("\nEXPLORATORY ANALYSIS COMPLETED")
    print("--------------------------------")
    print("Total weeks:", len(data))
    print("Average weekly sales:", round(data["Weekly_Sales"].mean(), 2))
    print("Highest weekly sales:", round(data["Weekly_Sales"].max(), 2))
    print("Lowest weekly sales:", round(data["Weekly_Sales"].min(), 2))
    print("\nCharts saved in:", FIGURE_DIR)


if __name__ == "__main__":
    run_analysis()
