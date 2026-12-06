
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error
from statsmodels.tsa.statespace.sarimax import SARIMAX


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = PROJECT_ROOT / "data" / "processed" / "weekly_sales.csv"
OUTPUT_DIR = PROJECT_ROOT / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)


def calculate_metrics(actual, predicted):
    mae = mean_absolute_error(actual, predicted)
    rmse = np.sqrt(mean_squared_error(actual, predicted))
    mape = (
        np.abs((actual - predicted) / actual).mean() * 100
    )

    return {
        "MAE": mae,
        "RMSE": rmse,
        "MAPE_Percent": mape,
    }


def evaluate_models():
    data = pd.read_csv(DATA_FILE, parse_dates=["Date"])
    data = data.sort_values("Date").set_index("Date")

    sales = data["Weekly_Sales"].asfreq("W-FRI")

    train = sales.iloc[:-12]
    test = sales.iloc[-12:]

    # Model 1: Naive forecast
    naive_predictions = pd.Series(
        train.iloc[-1],
        index=test.index
    )

    # Model 2: Seasonal Naive forecast
    seasonal_predictions = sales.iloc[-64:-52].copy()
    seasonal_predictions.index = test.index

    # Model 3: SARIMA forecast
    model = SARIMAX(
        train,
        order=(1, 1, 1),
        seasonal_order=(1, 1, 1, 52),
        enforce_stationarity=False,
        enforce_invertibility=False
    )

    results = model.fit(disp=False, maxiter=100)
    sarima_predictions = results.get_forecast(
        steps=len(test)
    ).predicted_mean
    sarima_predictions.index = test.index

    # Compare all models
    model_predictions = {
        "Naive": naive_predictions,
        "Seasonal Naive": seasonal_predictions,
        "SARIMA": sarima_predictions,
    }

    evaluation_results = []

    for model_name, predictions in model_predictions.items():
        metrics = calculate_metrics(test, predictions)

        evaluation_results.append({
            "Model": model_name,
            **metrics
        })

    results_df = pd.DataFrame(evaluation_results)
    results_df = results_df.sort_values("RMSE")

    output_file = OUTPUT_DIR / "model_evaluation.csv"
    results_df.to_csv(output_file, index=False)

    print("\nMODEL EVALUATION COMPLETED")
    print("--------------------------")
    print(results_df.to_string(index=False))
    print("\nBest model based on RMSE:")
    print(results_df.iloc[0]["Model"])
    print("\nResults saved to:", output_file)


if __name__ == "__main__":
    evaluate_models()
