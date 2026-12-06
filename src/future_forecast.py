
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
from statsmodels.tsa.statespace.sarimax import SARIMAX


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = PROJECT_ROOT / "data" / "processed" / "weekly_sales.csv"
OUTPUT_DIR = PROJECT_ROOT / "outputs"
FIGURE_DIR = OUTPUT_DIR / "figures"

OUTPUT_DIR.mkdir(exist_ok=True)
FIGURE_DIR.mkdir(parents=True, exist_ok=True)


def generate_future_forecast():
    data = pd.read_csv(DATA_FILE, parse_dates=["Date"])
    data = data.sort_values("Date").set_index("Date")

    sales = data["Weekly_Sales"].asfreq("W-FRI")

    model = SARIMAX(
        sales,
        order=(1, 1, 1),
        seasonal_order=(1, 1, 1, 52),
        enforce_stationarity=False,
        enforce_invertibility=False
    )

    results = model.fit(disp=False, maxiter=100)

    forecast_result = results.get_forecast(steps=12)

    forecast_mean = forecast_result.predicted_mean
    confidence_interval = forecast_result.conf_int()

    forecast_df = pd.DataFrame({
        "Forecast_Sales": forecast_mean,
        "Lower_Bound": confidence_interval.iloc[:, 0],
        "Upper_Bound": confidence_interval.iloc[:, 1]
    })

    forecast_df.index.name = "Date"

    output_file = OUTPUT_DIR / "future_12_week_forecast.csv"
    forecast_df.to_csv(output_file)

    # Forecast visualization
    plt.figure(figsize=(14, 7))

    plt.plot(
        sales.index,
        sales.values,
        label="Historical Weekly Sales"
    )

    plt.plot(
        forecast_df.index,
        forecast_df["Forecast_Sales"],
        label="Next 12 Weeks Forecast",
        marker="o"
    )

    plt.fill_between(
        forecast_df.index,
        forecast_df["Lower_Bound"],
        forecast_df["Upper_Bound"],
        alpha=0.2,
        label="Confidence Interval"
    )

    plt.title("12-Week Future Sales Forecast")
    plt.xlabel("Date")
    plt.ylabel("Weekly Sales")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()

    chart_file = FIGURE_DIR / "future_sales_forecast.png"
    plt.savefig(chart_file, dpi=300)
    plt.close()

    print("\nFUTURE SALES FORECAST COMPLETED")
    print("--------------------------------")
    print(forecast_df.round(2).to_string())
    print("\nForecast CSV:", output_file)
    print("Forecast chart:", chart_file)


if __name__ == "__main__":
    generate_future_forecast()
