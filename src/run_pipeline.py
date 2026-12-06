
from pathlib import Path
import subprocess
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]

PIPELINE_STEPS = [
    ("Data Processing", "src/data_processing.py"),
    ("Time Series Preparation", "src/prepare_timeseries.py"),
    ("Exploratory Analysis", "src/exploratory_analysis.py"),
    ("Sales Forecasting", "src/forecasting.py"),
    ("Model Evaluation", "src/model_evaluation.py"),
    ("Future Sales Forecast", "src/future_forecast.py"),
    ("Promotion and Holiday Analysis", "src/promotion_analysis.py"),
]


def run_pipeline():
    print("=" * 65)
    print("       SALES FORECASTING - MASTER PIPELINE")
    print("=" * 65)

    for step_number, (step_name, script_path) in enumerate(
        PIPELINE_STEPS, start=1
    ):
        print(f"\n[{step_number}/{len(PIPELINE_STEPS)}] Running: {step_name}")
        print("-" * 65)

        full_script_path = PROJECT_ROOT / script_path

        if not full_script_path.exists():
            print(f"ERROR: Script not found: {script_path}")
            sys.exit(1)

        try:
            subprocess.run(
                [sys.executable, str(full_script_path)],
                cwd=PROJECT_ROOT,
                check=True,
            )
            print(f"SUCCESS: {step_name} completed.")

        except subprocess.CalledProcessError as error:
            print(f"FAILED: {step_name}")
            print(f"Exit code: {error.returncode}")
            sys.exit(error.returncode)

    print("\n" + "=" * 65)
    print("ALL PIPELINE STEPS COMPLETED SUCCESSFULLY!")
    print("=" * 65)


if __name__ == "__main__":
    run_pipeline()
