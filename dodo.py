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


def task_pull_ciq_transcripts():
    """Pull Capital IQ earnings-call metadata from WRDS."""
    return {
        "actions": ["python ./src/pull_ciq_transcripts.py"],
        "targets": [DATA_DIR / "ciq_transcript_events.parquet"],
        "file_dep": ["./src/pull_ciq_transcripts.py", "./src/settings.py"],
        "task_dep": ["config"],
        "clean": True,
    }


def task_pull_ibes():
    """Pull quarterly I/B/E/S consensus snapshots and actual EPS from WRDS."""
    return {
        "actions": ["python ./src/pull_ibes.py"],
        "targets": [DATA_DIR / "ibes_statsum_quarterly.parquet"],
        "file_dep": ["./src/pull_ibes.py", "./src/settings.py"],
        "task_dep": ["config"],
        "clean": True,
    }


def task_pull_links():
    """Pull the I/B/E/S-CRSP, CIQ-gvkey and CRSP-Compustat identifier links."""
    return {
        "actions": ["python ./src/pull_links.py"],
        "targets": [
            DATA_DIR / f"link_{name}.parquet"
            for name in ("ibes_crsp_link", "ciq_gvkey", "ccm_link")
        ],
        "file_dep": ["./src/pull_links.py", "./src/settings.py"],
        "task_dep": ["config"],
        "clean": True,
    }


def task_pull_crsp_daily():
    """Pull CRSP daily prices and returns for every security and for the market proxy."""
    return {
        "actions": ["python ./src/pull_crsp_daily.py"],
        "targets": [
            DATA_DIR / "crsp_daily.parquet",
            DATA_DIR / "crsp_vti_daily.parquet",
        ],
        "file_dep": ["./src/pull_crsp_daily.py", "./src/settings.py"],
        "task_dep": ["config"],
        "clean": True,
    }


def task_pull_compustat_sic():
    """Pull Compustat SIC codes, used for the Fama-French 12 industries."""
    return {
        "actions": ["python ./src/pull_compustat_sic.py"],
        "targets": [DATA_DIR / "compustat_sic.parquet"],
        "file_dep": ["./src/pull_compustat_sic.py", "./src/settings.py"],
        "task_dep": ["config"],
        "clean": True,
    }


def task_pull_live_prices():
    """Pull free daily prices for the 2026Q3 update season, which CRSP may not cover yet."""
    return {
        "actions": ["python ./src/pull_live_prices.py"],
        "targets": [
            DATA_DIR / "live_prices.parquet",
            DATA_DIR / "live_vti_daily.parquet",
        ],
        # clean_events.py is left out on purpose, so editing it does not re-download
        # every Yahoo price.
        "file_dep": [
            "./src/pull_live_prices.py",
            "./src/settings.py",
            DATA_DIR / "ibes_statsum_quarterly.parquet",
            DATA_DIR / "link_ibes_crsp_link.parquet",
        ],
        "task_dep": ["config"],
        "clean": True,
    }


def task_clean_events():
    """Link the pulled sources and build the tidy event dataset and its filter funnel."""
    return {
        "actions": ["python ./src/clean_events.py"],
        "targets": [
            DATA_DIR / "clean_events.parquet",
            DATA_DIR / "clean_events_funnel.parquet",
        ],
        "file_dep": [
            "./src/clean_events.py",
            "./src/settings.py",
            DATA_DIR / "ciq_transcript_events.parquet",
            DATA_DIR / "ibes_statsum_quarterly.parquet",
            DATA_DIR / "link_ibes_crsp_link.parquet",
            DATA_DIR / "link_ciq_gvkey.parquet",
            DATA_DIR / "link_ccm_link.parquet",
            "./src/event_returns.py",
            "./src/pull_compustat_sic.py",
            "./src/pull_crsp_daily.py",
            "./src/pull_live_prices.py",
            DATA_DIR / "compustat_sic.parquet",
            DATA_DIR / "crsp_daily.parquet",
            DATA_DIR / "crsp_vti_daily.parquet",
            DATA_DIR / "live_prices.parquet",
            DATA_DIR / "live_vti_daily.parquet",
        ],
        "task_dep": ["config"],
        "clean": True,
    }


def task_pull_transcript_text():
    """Pull the transcript text of the cleaned events from WRDS (never committed)."""
    return {
        "actions": ["python ./src/pull_transcript_text.py"],
        "targets": [DATA_DIR / "ciq_transcripts.parquet"],
        "file_dep": [
            "./src/pull_transcript_text.py",
            DATA_DIR / "clean_events.parquet",
        ],
        "task_dep": ["config"],
        "clean": True,
    }


def task_pull_compustat_eps():
    """Pull quarterly EPS from Compustat to reconcile the I/B/E/S actuals."""
    return {
        "actions": ["python ./src/pull_compustat_eps.py"],
        "targets": [DATA_DIR / "compustat_eps.parquet"],
        "file_dep": ["./src/pull_compustat_eps.py", "./src/settings.py"],
        "task_dep": ["config"],
        "clean": True,
    }


def task_create_tables():
    """Write the validation tables (funnel, transcript lag, EPS reconciliation) as LaTeX."""
    seasons = ["2025Q4", "2026Q3"]
    tables = ["table_funnel", "table_lag", "table_eps_reconciliation"]
    return {
        "actions": ["python ./src/create_tables.py"],
        "targets": [OUTPUT_DIR / f"{t}_{s}.tex" for t in tables for s in seasons],
        "file_dep": [
            "./src/create_tables.py",
            "./src/validation.py",
            "./src/tolerances.py",
            "./src/clean_events.py",
            "./src/paper_values.py",
            DATA_DIR / "clean_events.parquet",
            DATA_DIR / "clean_events_funnel.parquet",
            DATA_DIR / "compustat_eps.parquet",
        ],
        "task_dep": ["config"],
        "clean": True,
    }


def task_create_figures():
    """Draw the coverage-through-time figure (PNG for the report, HTML for the site)."""
    return {
        "actions": ["python ./src/create_figures.py"],
        "targets": [
            OUTPUT_DIR / "coverage_by_week.png",
            OUTPUT_DIR / "coverage_by_week.html",
        ],
        "file_dep": [
            "./src/create_figures.py",
            "./src/clean_events.py",
            DATA_DIR / "clean_events_funnel.parquet",
        ],
        "task_dep": ["config"],
        "clean": True,
    }


def task_notebook():
    """Execute the data tour notebook so ChartBook can show it with its outputs."""
    name = "01_clean_events_tour"
    output = OUTPUT_DIR / f"{name}.ipynb"
    return {
        "actions": [
            f"jupytext --to ipynb --execute --output {output} ./src/{name}.ipynb.py"
        ],
        "targets": [output],
        "file_dep": [
            f"./src/{name}.ipynb.py",
            "./src/create_tables.py",
            DATA_DIR / "clean_events.parquet",
            DATA_DIR / "clean_events_funnel.parquet",
        ],
        "task_dep": ["config"],
        "clean": True,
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


def task_extension_legs():
    """Rerun Tables 2, 5 and 6 on the overnight, intraday and drift returns (extension).

    A table is built only once its committed prediction logs exist, so `doit` still runs
    before the predictions are in.
    """
    from extension_legs import build, log_paths

    for number in (2, 5, 6):
        if not all(path.exists() for path in log_paths(number)):
            continue
        stem = f"extension_legs_table{number}_2025Q4"
        yield {
            "name": str(number),
            "actions": [(build, [number])],
            "targets": [OUTPUT_DIR / f"{stem}.{ext}" for ext in ("csv", "tex")],
            "file_dep": [
                "./src/extension_legs.py",
                "./src/regression.py",
                "./src/settings.py",
                DATA_DIR / "clean_events.parquet",
                DATA_DIR / "predictions.parquet",
                *log_paths(number),
            ],
            "task_dep": ["config", "predictions"],
            "clean": True,
        }


def task_extension_by_week():
    """Track R² on each return leg through each season's reporting weeks (extension)."""
    return {
        "actions": ["python ./src/extension_by_week.py"],
        "targets": [
            DATA_DIR / "extension_r2_by_week.parquet",
            OUTPUT_DIR / "extension_r2_by_week.html",
            OUTPUT_DIR / "extension_r2_by_week.png",
        ],
        "file_dep": [
            "./src/extension_by_week.py",
            "./src/regression.py",
            "./src/settings.py",
            DATA_DIR / "clean_events.parquet",
            DATA_DIR / "predictions.parquet",
        ],
        "task_dep": ["config", "predictions"],
        "clean": True,
    }


def registered_files():
    """Every dataframe, chart and notebook file chartbook.toml registers."""
    import tomllib

    with open("chartbook.toml", "rb") as f:
        manifest = tomllib.load(f)
    # Resolved, so they match the absolute targets of the tasks that build them.
    return [
        Path(entry["path"]).resolve()
        for kind in ("dataframes", "charts", "notebooks")
        for entry in manifest.get(kind, {}).values()
        if "path" in entry
    ]


def task_site():
    """Build the ChartBook site into docs/ once every registered file exists."""
    import os

    from doit.action import CmdAction

    # CHARTBOOK_TRUST lets this build run without the interactive trust prompt.
    build = CmdAction(
        "chartbook docs build -f", env={**os.environ, "CHARTBOOK_TRUST": "all"}
    )
    return {
        "actions": [build],
        "targets": ["./docs/index.html"],
        "file_dep": [
            "./chartbook.toml",
            "./README.md",
            *Path("./docs_src").rglob("*.md"),
            *registered_files(),
        ],
        "task_dep": ["config"],
        "clean": True,
        "verbosity": 2,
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
