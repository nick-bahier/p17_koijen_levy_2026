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


def task_tables56():
    """Build each replication table when its frozen inputs exist."""
    from doit import get_var
    from tables56 import LOSSES, build

    season = get_var("season", "2025Q4")
    if season not in ("2025Q4", "2026Q3"):
        raise ValueError("Choose 2025Q4 or 2026Q3.")
    output = OUTPUT_DIR if season == "2025Q4" else OUTPUT_DIR / season
    folder = config("MANUAL_DATA_DIR") / "predictions" / season

    inputs = [DATA_DIR / "clean_events.parquet", DATA_DIR / "predictions.parquet"]
    baseline_logs = [
        folder / f"{model}_summary.csv" for model in ("gemini", "gpt5nano")
    ]
    if not all(path.is_file() for path in inputs) and not all(
        path.is_file() for path in baseline_logs
    ):
        return

    for number in (5, 6):
        deps = [
            *inputs,
            "src/tables56.py",
            "src/regression.py",
            "src/settings.py",
        ]
        targets = [output / f"table{number}.{ext}" for ext in ("csv", "tex")]
        if number == 6:
            logs = [folder / f"gemini_gepa_{loss}.csv" for loss in LOSSES]
            if not all(path.is_file() for path in logs):
                continue
            deps += logs
        if number == 6 and season == "2025Q4":
            deps += [
                OUTPUT_DIR / "table5.csv",
                "src/table56_checks.py",
                "src/paper_values.py",
            ]
            targets.append(OUTPUT_DIR / "table56_checks.csv")
        yield {
            "name": str(number),
            "file_dep": deps,
            "targets": targets,
            "actions": [(build, [number, season])],
        }
