"""Run or update the project with PyDoit (`doit`).

Skeleton: only the configuration and test tasks exist so far. Pull, clean,
prediction, table, report and ChartBook-site tasks are added as each module
is implemented.
"""

import subprocess
import sys

sys.path.insert(1, "./src/")

from pathlib import Path

from settings import config

DOIT_CONFIG = {"backend": "sqlite3", "dep_file": "./.doit-db.sqlite"}

DATA_DIR = config("DATA_DIR")
OUTPUT_DIR = config("OUTPUT_DIR")


def task_report():
    """Compile the project report into the configured output directory."""
    source = Path("reports/report.tex")
    target = OUTPUT_DIR / "report.pdf"

    def compile_report():
        """Run LaTeX and stop on the first compilation error."""
        target.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            ["latexmk", "-pdf", "-halt-on-error", "-interaction=nonstopmode",
             f"-outdir={target.parent}", str(source)],
            check=True,
        )

    return {"file_dep": [source, ".latexmkrc"], "targets": [target], "actions": [compile_report]}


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
