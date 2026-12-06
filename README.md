# Sales Forecasting & Weekly Retail Sales Intelligence

A Python-based data analytics and time-series forecasting project that analyzes historical retail sales, identifies weekly and seasonal patterns, evaluates forecasting models, and generates future sales predictions through an interactive dashboard.

## 1. Project Overview

This project uses the Walmart Store Sales Forecasting dataset to analyze historical retail sales and forecast weekly sales.

The workflow includes data preprocessing, exploratory data analysis, time-series forecasting, model evaluation, holiday and markdown analysis, and an interactive Streamlit dashboard.

## 2. Key Features

- Historical retail sales analysis
- Data cleaning and preprocessing
- Weekly sales aggregation
- Exploratory data analysis and visualizations
- SARIMA-based time-series forecasting
- Comparison of Naive, Seasonal Naive, and SARIMA models
- Forecast confidence intervals
- Holiday and markdown data availability analysis
- Interactive Streamlit dashboard
- Local account access
- Automated testing with Pytest
- Automated end-to-end analysis pipeline

## 3. Technologies Used

- Python
- Pandas and NumPy
- Matplotlib and Seaborn
- Plotly
- Statsmodels
- Scikit-learn
- Streamlit
- Pytest

## 4. Project Structure

    Sales_Forecasting/
    |-- dashboard/
    |   |-- app.py
    |-- data/
    |   |-- raw/
    |   |-- processed/
    |-- notebooks/
    |-- outputs/
    |   |-- figures/
    |   |-- forecast_comparison.csv
    |   |-- future_12_week_forecast.csv
    |   |-- holiday_sales_summary.csv
    |   |-- model_evaluation.csv
    |   |-- promotion_summary.csv
    |-- reports/
    |-- src/
    |   |-- data_processing.py
    |   |-- prepare_timeseries.py
    |   |-- exploratory_analysis.py
    |   |-- forecasting.py
    |   |-- model_evaluation.py
    |   |-- future_forecast.py
    |   |-- promotion_analysis.py
    |   |-- run_pipeline.py
    |-- tests/
    |   |-- test_sales_pipeline.py
    |-- .gitignore
    |-- requirements.txt
    |-- README.md

## 5. Dataset Information

The project uses the Walmart Store Sales Forecasting dataset.

Dataset details:
- 421,570 sales records
- 45 stores
- Historical period: February 2010 to October 2012

The dataset contains:
- Historical weekly sales
- Store and department information
- Holiday indicators
- Temperature and fuel prices
- Consumer Price Index (CPI)
- Unemployment information
- Markdown-related promotional fields

Required raw files:
- train.csv
- features.csv
- stores.csv

Place these files inside data/raw/ before running the pipeline.

The original competition dataset is subject to its applicable competition terms. Raw dataset files are not included in this public project repository. Obtain the data from an authorized source and review its applicable usage terms.

## 6. Installation and Setup

Create a virtual environment:

    python -m venv .venv

Activate it on Windows PowerShell:

    .venv\Scripts\Activate.ps1

Install dependencies:

    python -m pip install -r requirements.txt

## 7. Run the Project

Run the complete analysis pipeline:

    python src/run_pipeline.py

The pipeline performs:

1. Data processing
2. Time-series preparation
3. Exploratory data analysis
4. Sales forecasting
5. Model evaluation
6. Future sales forecasting
7. Promotion and holiday analysis

Launch the interactive dashboard:

    streamlit run dashboard/app.py

The dashboard presents sales KPIs, historical trends, forecast analysis, model comparisons, and business insights.

The dashboard provides local account access. Account information is stored locally and is not sent to an external login service. This is a local project-level access feature, not a production authentication system.

## 8. Model Evaluation

Three forecasting approaches are compared:

- Naive Forecast
- Seasonal Naive Forecast
- SARIMA Forecast

Evaluation metrics:

- Mean Absolute Error (MAE)
- Root Mean Squared Error (RMSE)
- Mean Absolute Percentage Error (MAPE)

The evaluation uses a time-ordered holdout containing the final 12 weeks.

SARIMA results:

- MAE: 760,840.46
- RMSE: 890,763.33
- MAPE: 1.65%

SARIMA performed better than the two baseline models on this holdout.

These results are preliminary. The test period is limited, and the seasonal model produced a parameter-initialization warning. Rolling time-series validation and additional historical data would improve confidence in model performance.

## 9. Future Forecast

The project generates a 12-week forecast beyond the final observed dataset date.

The forecast covers November 2012 to January 2013. These are historical dataset-period projections, not live or current-year sales predictions.

Forecast output includes lower and upper confidence bounds.

## 10. Business Insights

The analysis explores:

- Weekly and monthly sales trends
- Holiday versus non-holiday sales
- Availability of markdown information
- Forecasting model performance
- Future weekly sales projections

Markdown availability is treated as a data-availability indicator. Missing markdown information does not necessarily mean that no promotion occurred.

Holiday and markdown comparisons are descriptive and should not be interpreted as proof of causation.

## 11. Testing

Automated tests are implemented using Pytest.

Run tests:

    python -m pytest tests/ -v

Latest verification:

**7 tests passed.**

The tests cover processed data, weekly sales quality, date ordering, forecast output files, and model evaluation results.

## 12. Limitations and Future Improvements

- The dataset represents historical retail activity rather than current sales.
- Forecast performance requires further validation across additional time periods.
- Missing markdown values require careful interpretation.
- Additional forecasting methods such as Prophet and machine learning models could be explored.
- More advanced store-level and promotional analysis could be added.

## 13. Project Purpose

This project demonstrates practical skills in data analytics, data preprocessing, time-series forecasting, statistical model evaluation, data visualization, Python automation, testing, and dashboard development.

---

**Project Category:** Data Analytics & Time-Series Forecasting

**Internship:** Codec Technologies

## 14. Dashboard Screenshots

### Login Page
![Login Page](reports/screenshots/01_login_page.png)

### Executive Overview
![Executive Overview](reports/screenshots/02_executive_overview.png)

### Sales Performance
![Sales Performance](reports/screenshots/03_sales_performance.png)

### Forecast Analysis
![Forecast Analysis](reports/screenshots/04_forecast_analysis.png)

### Model Evaluation
![Model Evaluation](reports/screenshots/05_model_evaluation.png)

### Business Insights
![Business Insights](reports/screenshots/06_business_insights.png)

### Data and Security
![Data and Security](reports/screenshots/07_data_and_security.png)
