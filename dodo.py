"""Run or update the project with PyDoit (`doit`).

Skeleton: only the configuration and test tasks exist so far. Pull, clean,
prediction, table, report and ChartBook-site tasks are added as each module
is implemented.
"""

import sys

sys.path.insert(1, "./src/")

from pathlib import Path

from settings import config

DOIT_CONFIG = {"backend": "sqlite3", "dep_file": "./.doit-db.sqlite"}

DATA_DIR = config("DATA_DIR")
OUTPUT_DIR = config("OUTPUT_DIR")


def task_config():
    """Create empty directories for data and output if they don't exist."""
    return {
        "actions": ["python ./src/settings.py"],
        "targets": [DATA_DIR, OUTPUT_DIR],
        "file_dep": ["./src/settings.py"],
        "clean": [],
    }


def task_predictions():
    """Rebuild the prediction tables from the committed frozen logs (no API calls).

    The logs in data_manual/predictions/ are file dependencies, so committing a
    new log reruns this task. New predictions are made only by hand with
    `python src/predict_llm.py --run ...` (see that file's docstring).
    """
    return {
        "actions": ["python ./src/predict_llm.py"],
        "file_dep": [
            "./src/predict_llm.py",
            "./src/llm_client.py",
            *Path("./data_manual/predictions").glob("*/*.csv"),
        ],
        "targets": [
            DATA_DIR / "predictions.parquet",
            DATA_DIR / "summary_lengths.parquet",
        ],
        "task_dep": ["config"],
        "clean": True,
    }


def task_run_pytest():
    """Run the test suite and save results to OUTPUT_DIR."""
    test_output = OUTPUT_DIR / "pytest_results.xml"

    def run_pytest():
        import subprocess

        result = subprocess.run(["pytest", f"--junitxml={test_output}"])
        if result.returncode != 0:
            Path(test_output).unlink(missing_ok=True)
            raise RuntimeError(f"pytest failed with exit code {result.returncode}")

    return {
        "actions": [run_pytest],
        "targets": [test_output],
        "file_dep": [*Path("./src").glob("*.py"), "./conftest.py"],
        "task_dep": ["config"],
        "clean": True,
        "verbosity": 2,
    }
