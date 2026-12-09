"""Tests of the report sentences for Tables 5 and 6, on made-up results."""

import pandas as pd

from build_report import early_late_text, optimization_text, split_findings


def make_table5(gemini=(0.10, 0.12), gpt5nano=(0.09, 0.08)):
    rows = {
        ("gemini", "early"): gemini[0],
        ("gemini", "late"): gemini[1],
        ("gpt5nano", "early"): gpt5nano[0],
        ("gpt5nano", "late"): gpt5nano[1],
    }
    return pd.DataFrame({"r2": rows}).rename_axis(["model", "half"])


def make_table6(baseline=0.10, optimized=0.09):
    r2 = {
        "baseline": baseline,
        "baseline+s": baseline + 0.04,
        "mse": optimized,
        "mse+s": optimized + 0.04,
        "mse_minus_cov": optimized,
        "mse_minus_cov+s": optimized + 0.04,
    }
    table = pd.DataFrame({"n": 1000, "r2": r2}).rename_axis("spec")
    return table.assign(r2_lo=table.r2 - 0.02, r2_hi=table.r2 + 0.02)


def test_early_late_text_names_the_model_that_departs_from_the_paper():
    text = early_late_text(make_table5(), "2025Q4")
    assert "10.0 percent on early calls and 12.0 on late calls" in text
    assert "holds here for Gemini 3.1 Flash-Lite but not for GPT-5 nano" in text
    both = early_late_text(make_table5(gpt5nano=(0.05, 0.08)), "2025Q4")
    assert "as for both models here" in both


def test_optimization_text_says_which_prompt_wins():
    worse = optimization_text(make_table6(optimized=0.09), "2025Q4")
    assert "Neither optimized prompt beats the baseline" in worse
    assert "which we do not reproduce" in worse
    better = optimization_text(make_table6(optimized=0.12), "2025Q4")
    assert "Both optimized prompts beat the baseline" in better
    assert "do not reproduce" not in better


def test_optimization_text_flags_differences_inside_the_baseline_interval():
    near = optimization_text(make_table6(baseline=0.10, optimized=0.09), "2026Q3")
    assert "inside the baseline's 99 percent bootstrap interval of 8.0 to 12.0" in near
    far = optimization_text(make_table6(baseline=0.10, optimized=0.15), "2026Q3")
    assert "sampling error" not in far


def test_update_text_does_not_compare_with_the_paper():
    text = optimization_text(make_table6(), "2026Q3")
    assert text.startswith("Applied unchanged to the 1,000 late calls of 2026Q3")
    assert "paper" not in text


def test_split_findings_reads_whichever_tables_exist(tmp_path):
    assert split_findings(tmp_path) == ""
    make_table5().to_csv(tmp_path / "table5.csv")
    (tmp_path / "2026Q3").mkdir()
    make_table6().to_csv(tmp_path / "2026Q3" / "table6.csv")
    first, second = split_findings(tmp_path).split("\n\n")
    assert "Table 5" in first and "Table 6" not in first
    assert second.startswith("Applied unchanged")
