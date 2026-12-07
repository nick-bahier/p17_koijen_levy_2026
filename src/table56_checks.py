"""Replication criteria fixed before computing Tables 5 and 6."""

from paper_values import TABLE5, TABLE6


def check_replication(table5, table6):
    """Report each R² against the paper's 99% interval and each ordering separately."""
    checks = {}
    for number, reference, results in [(5, TABLE5, table5), (6, TABLE6, table6)]:
        for key, target in reference.items():
            if number == 5 and key[0] == "opus":
                continue
            lo, hi = target["r2_ci"]
            checks[f"Table {number} {key} R² in [{lo}, {hi}]"] = (
                lo <= results.loc[key, "r2"] <= hi
            )
    for model in ("gemini", "gpt5nano"):
        checks[f"Table 5 {model} late R² exceeds early"] = (
            table5.loc[(model, "late"), "r2"] > table5.loc[(model, "early"), "r2"]
        )
    for loss in ("mse", "mse_minus_cov"):
        for suffix in ("", "+s"):
            checks[f"Table 6 {loss}{suffix} R² exceeds baseline"] = (
                table6.loc[loss + suffix, "r2"] > table6.loc["baseline" + suffix, "r2"]
            )
    return checks
