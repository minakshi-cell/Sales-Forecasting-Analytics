
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

from statsmodels.tsa.statespace.sarimax import SARIMAX
from sklearn.metrics import mean_absolute_error, mean_squared_error
import numpy as np


PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_FILE = PROJECT_ROOT / "data" / "processed" / "weekly_sales.csv"
OUTPUT_DIR = PROJECT_ROOT / "outputs"
FIGURE_DIR = OUTPUT_DIR / "figures"

OUTPUT_DIR.mkdir(exist_ok=True)
FIGURE_DIR.mkdir(parents=True, exist_ok=True)


def run_forecasting():

    data = pd.read_csv(DATA_FILE, parse_dates=["Date"])
    data = data.sort_values("Date").set_index("Date")

    sales = data["Weekly_Sales"].asfreq("W-FRI")

    # Reserve last 12 weeks for testing
    train = sales.iloc[:-12]
    test = sales.iloc[-12:]

    # Fit SARIMA model
    model = SARIMAX(
        train,
        order=(1, 1, 1),
        seasonal_order=(1, 1, 1, 52),
        enforce_stationarity=False,
        enforce_invertibility=False
    )

    results = model.fit(disp=False, maxiter=100)

    # Predict test period
    predictions = results.get_forecast(
        steps=len(test)
    ).predicted_mean

    predictions.index = test.index

    # Evaluate model
    mae = mean_absolute_error(test, predictions)

    rmse = np.sqrt(
        mean_squared_error(test, predictions)
    )

    non_zero_actual = test != 0
    mape = (
        np.abs(
            (test[non_zero_actual] - predictions[non_zero_actual])
            / test[non_zero_actual]
        ).mean() * 100
    )

    # Save forecast comparison
    comparison = pd.DataFrame({
        "Actual_Sales": test,
        "Predicted_Sales": predictions
    })

    comparison.to_csv(
        OUTPUT_DIR / "forecast_comparison.csv"
    )

    # Plot actual vs predicted sales
    plt.figure(figsize=(13, 6))

    plt.plot(
        train.index,
        train,
        label="Training Sales"
    )

    plt.plot(
        test.index,
        test,
        label="Actual Sales",
        marker="o"
    )

    plt.plot(
        predictions.index,
        predictions,
        label="Predicted Sales",
        marker="o"
    )

    plt.title("SARIMA: Actual vs Predicted Weekly Sales")
    plt.xlabel("Date")
    plt.ylabel("Weekly Sales")
    plt.legend()
    plt.tight_layout()

    plt.savefig(
        FIGURE_DIR / "sarima_forecast.png",
        dpi=300
    )

    plt.close()

    print("\nSARIMA FORECASTING COMPLETED")
    print("-----------------------------")
    print("Training observations:", len(train))
    print("Testing observations:", len(test))
    print("MAE:", round(mae, 2))
    print("RMSE:", round(rmse, 2))
    print("MAPE:", round(mape, 2), "%")
    print("\nForecast comparison saved.")
    print("Forecast chart saved.")


if __name__ == "__main__":
    run_forecasting()
