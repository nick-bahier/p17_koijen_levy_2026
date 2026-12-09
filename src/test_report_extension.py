"""Tests of the report paragraph on the extension's return legs, on made-up results."""

import pandas as pd

from build_report import extension_findings, extension_text


def make_legs(during=True):
    """A small extension table: one R² per group of calls, leg and signal set."""
    values = {"overnight": 0.10, "intraday": 0.01, "5-day drift": 0.005, "close to close": 0.08}
    signals = ["surprise_pct", "gemini_full", "gpt5nano_full",
               "gemini_full + surprise_pct", "gpt5nano_full + surprise_pct"]
    groups = {"all calls": 1000, "during trading hours": 200} if during else {"all calls": 1000}
    rows = [{"table": 2, "half": "all", "calls": calls, "return": leg, "signals": s, "n": n,
             "r2": r2 + 0.01 * i, "r2_lo": r2, "r2_hi": r2 + 0.05}
            for calls, n in groups.items()
            for leg, r2 in values.items()
            for i, s in enumerate(signals)]
    return pd.DataFrame(rows)


def test_extension_text_reports_each_leg_and_the_trading_hours_calls():
    text = extension_text(make_legs())
    assert text.startswith("Splitting the 2025Q4 return into legs (the extension), on the same 1,000")
    assert "11.0 percent overnight and 2.0 intraday for Gemini 3.1 Flash-Lite" in text
    assert "The surprise alone explains 10.0 percent overnight and 1.0 intraday" in text
    assert "For the 200 calls held during trading hours" in text
    assert "No system explains more than 4.5 percent of the drift" in text


def test_extension_text_skips_the_trading_hours_sentence_when_that_cell_is_left_out():
    text = extension_text(make_legs(during=False))
    assert "during trading hours" not in text
    assert "drift" in text


def test_extension_findings_is_empty_until_the_table_exists(tmp_path):
    assert extension_findings(tmp_path) == ""
    make_legs().to_csv(tmp_path / "extension_legs_table2_2025Q4.csv", index=False)
    assert "Splitting the 2025Q4 return" in extension_findings(tmp_path)
