"""Published numbers from Koijen and Levy (2026), transcribed by hand from the PDF.

TRANSCRIPTION HAZARD -- read before editing
-------------------------------------------
Every number here was copied from the Becker Friedman Institute Working Paper
2026-100 (July 2026) version of the paper, Tables 1-7. A wrong transcription is
the quietest way for a replication to fail, so:

* This module is data only. It imports nothing from the pipeline, so it can be
  read on its own and diffed against the PDF.
* Do not change a value to make a test pass. Change it only after re-reading
  the PDF, and say in the commit message which table and cell you fixed.
* ``test_paper_values.py`` checks that the transcription is internally
  consistent (row sums equal totals, early + late = full sample). Those checks
  catch typos, not misreadings.

Conventions
-----------
* R² values and bootstrap intervals are fractions (0.050 = 5.0%).
* Intervals are 99% bootstrap intervals from 1,000 draws, as (low, high).
* Coefficients are on percentile-ranked variables (paper Eq. 8).
* Model keys: "gemini" = Gemini 2.5 Flash-Lite, "gpt5nano" = GPT-5 nano,
  "opus" = Claude Opus 4.5. Opus values are transcribed for reference only;
  per the consultation we do not run Opus (see README, Extension).
"""

SAMPLE_SIZE = 1849
N_EARLY = 1032
N_LATE = 817

FF12_INDUSTRIES = [
    "NoDur", "Durbl", "Manuf", "Enrgy", "Chems", "BusEq",
    "Telcm", "Utils", "Shops", "Hlth", "Fin", "Other",
]  # fmt: skip

########################################################################
## Table 1, Panel A: number of events by reporting week and FF12 industry
########################################################################
# Columns follow FF12_INDUSTRIES order.
TABLE1_PANEL_A = {
    1: [2, 0, 2, 0, 0, 0, 0, 0, 0, 1, 0, 1],
    2: [0, 1, 4, 1, 1, 1, 0, 0, 1, 1, 36, 3],
    3: [8, 6, 26, 9, 6, 23, 3, 4, 10, 10, 89, 28],
    4: [16, 16, 62, 18, 12, 80, 7, 19, 39, 53, 77, 59],
    5: [35, 13, 57, 30, 30, 198, 17, 32, 57, 169, 82, 130],
    6: [6, 7, 21, 7, 3, 59, 6, 2, 16, 85, 16, 36],
}  # fmt: skip
TABLE1_PANEL_A_INDUSTRY_TOTALS = [67, 43, 172, 65, 52, 361, 33, 57, 123, 319, 300, 257]
TABLE1_PANEL_A_WEEK_TOTALS = {1: 6, 2: 49, 3: 222, 4: 458, 5: 850, 6: 264}

########################################################################
## Table 1, Panel B: weekly statistics
########################################################################
# Abnormal return r_abn is a raw (not ranked) one-day return; surprise s is in
# percent of price. r2 is from PRank(r_abn) on PRank(s); None where the paper
# leaves the cell blank (week 1, N = 6).
TABLE1_PANEL_B = {
    # week: (N, r_mean, r_med, r_sd, s_mean, s_med, s_sd, r2)
    1: (6, 0.06, 0.05, 0.12, 0.18, 0.17, 0.11, None),
    2: (49, -0.00, -0.00, 0.07, 0.13, 0.12, 0.16, 0.00),
    3: (222, 0.00, -0.01, 0.08, 0.13, 0.10, 1.26, 0.16),
    4: (458, -0.01, -0.01, 0.10, 0.11, 0.10, 1.31, 0.05),
    5: (850, -0.01, -0.01, 0.12, -0.02, 0.14, 2.93, 0.05),
    6: (264, -0.01, -0.02, 0.12, -0.58, 0.15, 6.59, 0.03),
    "Total": (1849, -0.01, -0.01, 0.11, -0.05, 0.12, 3.28, 0.05),
}
TABLE1_PANEL_B_COLUMNS = [
    "N", "r_mean", "r_med", "r_sd", "s_mean", "s_med", "s_sd", "r2",
]  # fmt: skip

########################################################################
## Table 1, Panel C: firm characteristics (winsorized at 1%/99%)
########################################################################
TABLE1_PANEL_C = {
    # variable: (N, mean, sd, p25, median, p75)
    "price": (1849, 71.41, 112.68, 8.67, 29.66, 79.98),
    "r_abn": (1849, -0.01, 0.11, -0.06, -0.01, 0.05),
    "coverage": (1796, 8.30, 6.20, 3.00, 6.00, 12.00),
    "dispersion": (1694, 0.09, 0.16, 0.02, 0.04, 0.10),
    "surprise_pct": (1849, -0.05, 3.28, -0.03, 0.12, 0.44),
}
TABLE1_PANEL_C_COLUMNS = ["N", "mean", "sd", "p25", "median", "p75"]

########################################################################
## Tables 2-4: full sample (N = 1,849)
########################################################################
# Each spec: coefficients, R², 99% bootstrap interval on R².
# "llm" is the coefficient on the model prediction g_hat; "s" on the surprise.

# Table 2: full transcripts
TABLE2 = {
    "baseline": {"alpha": 0.384, "s": 0.219, "r2": 0.050, "r2_ci": (0.02, 0.08)},
    "gemini": {"alpha": 0.206, "llm": 0.374, "r2": 0.075, "r2_ci": (0.05, 0.11)},
    "gpt5nano": {"alpha": 0.026, "llm": 0.726, "r2": 0.071, "r2_ci": (0.04, 0.10)},
    "opus": {"alpha": 0.140, "llm": 0.608, "r2": 0.109, "r2_ci": (0.08, 0.15)},
    "gemini+s": {"alpha": 0.135, "s": 0.190, "llm": 0.343, "r2": 0.112, "r2_ci": (0.08, 0.15)},
    "gpt5nano+s": {"alpha": -0.023, "s": 0.187, "llm": 0.656, "r2": 0.107, "r2_ci": (0.08, 0.15)},
    "opus+s": {"alpha": 0.075, "s": 0.181, "llm": 0.565, "r2": 0.143, "r2_ci": (0.10, 0.18)},
}  # fmt: skip

# Table 3: transcript summaries, each model summarizing for itself
TABLE3 = {
    "baseline": {"alpha": 0.384, "s": 0.219, "r2": 0.050, "r2_ci": (0.03, 0.08)},
    "gemini": {"alpha": 0.283, "llm": 0.289, "r2": 0.065, "r2_ci": (0.04, 0.10)},
    "gpt5nano": {"alpha": 0.271, "llm": 0.295, "r2": 0.030, "r2_ci": (0.01, 0.05)},
    "opus": {"alpha": 0.210, "llm": 0.474, "r2": 0.093, "r2_ci": (0.06, 0.13)},
    "gemini+s": {"alpha": 0.220, "s": 0.180, "llm": 0.252, "r2": 0.098, "r2_ci": (0.07, 0.13)},
    "gpt5nano+s": {"alpha": 0.198, "s": 0.203, "llm": 0.257, "r2": 0.073, "r2_ci": (0.04, 0.11)},
    "opus+s": {"alpha": 0.134, "s": 0.189, "llm": 0.442, "r2": 0.130, "r2_ci": (0.09, 0.18)},
}  # fmt: skip
SUMMARY_COMPRESSION_RATIO = 28  # Section 3.3.2: summaries ~28x shorter

# Table 4: all models predicting from Opus 4.5 summaries (reference only;
# we cannot reproduce it without running Opus).
TABLE4 = {
    "baseline": {"alpha": 0.384, "s": 0.219, "r2": 0.050, "r2_ci": (0.03, 0.08)},
    "gemini": {"alpha": 0.288, "llm": 0.289, "r2": 0.075, "r2_ci": (0.05, 0.11)},
    "gpt5nano": {"alpha": 0.229, "llm": 0.358, "r2": 0.067, "r2_ci": (0.04, 0.10)},
    "opus": {"alpha": 0.210, "llm": 0.474, "r2": 0.093, "r2_ci": (0.06, 0.13)},
    "gemini+s": {"alpha": 0.211, "s": 0.189, "llm": 0.264, "r2": 0.112, "r2_ci": (0.08, 0.15)},
    "gpt5nano+s": {"alpha": 0.154, "s": 0.194, "llm": 0.329, "r2": 0.106, "r2_ci": (0.07, 0.15)},
    "opus+s": {"alpha": 0.134, "s": 0.189, "llm": 0.442, "r2": 0.130, "r2_ci": (0.09, 0.18)},
}  # fmt: skip

########################################################################
## Table 5: early (training) versus late (evaluation) announcers
########################################################################
# Split at the median announcement date. All specs include the surprise.
# NOTE: the paper feeds every model Opus 4.5 summaries here. We feed each model
# its own summaries, so our Table 5 is comparable in ordering, not in level.
TABLE5 = {
    ("gemini", "early"): {"alpha": 0.230, "llm": 0.222, "s": 0.218, "r2": 0.093, "r2_ci": (0.06, 0.14), "n": 1032},
    ("gemini", "late"): {"alpha": 0.207, "llm": 0.276, "s": 0.156, "r2": 0.105, "r2_ci": (0.06, 0.16), "n": 817},
    ("gpt5nano", "early"): {"alpha": 0.251, "llm": 0.170, "s": 0.244, "r2": 0.066, "r2_ci": (0.04, 0.11), "n": 1032},
    ("gpt5nano", "late"): {"alpha": 0.138, "llm": 0.345, "s": 0.176, "r2": 0.085, "r2_ci": (0.05, 0.14), "n": 817},
    ("opus", "early"): {"alpha": 0.150, "llm": 0.398, "s": 0.213, "r2": 0.118, "r2_ci": (0.07, 0.18), "n": 1032},
    ("opus", "late"): {"alpha": 0.118, "llm": 0.481, "s": 0.175, "r2": 0.141, "r2_ci": (0.09, 0.20), "n": 817},
}  # fmt: skip

########################################################################
## Table 6: GEPA prompt optimization, Gemini 2.5 Flash-Lite, late sample
########################################################################
# The optimization step we replicate (Table 7 needs Opus 4.5).
TABLE6 = {
    "baseline": {"alpha": 0.261, "llm": 0.310, "r2": 0.075, "r2_ci": (0.04, 0.13)},
    "baseline+s": {"alpha": 0.207, "llm": 0.276, "s": 0.156, "r2": 0.105, "r2_ci": (0.06, 0.16)},
    "mse": {"alpha": 0.296, "llm": 0.369, "r2": 0.090, "r2_ci": (0.05, 0.15)},
    "mse+s": {"alpha": 0.217, "llm": 0.352, "s": 0.175, "r2": 0.128, "r2_ci": (0.08, 0.19)},
    "mse_minus_cov": {"alpha": 0.223, "llm": 0.443, "r2": 0.091, "r2_ci": (0.05, 0.14)},
    "mse_minus_cov+s": {"alpha": 0.151, "llm": 0.419, "s": 0.172, "r2": 0.128, "r2_ci": (0.08, 0.18)},
}  # fmt: skip
TABLE6_N = 817

########################################################################
## Table 7: ACE rulebook, Opus 4.5, late sample (reference only)
########################################################################
TABLE7 = {
    "baseline": {"alpha": 0.195, "llm": 0.502, "r2": 0.103, "r2_ci": (0.06, 0.16)},
    "baseline+s": {"alpha": 0.118, "llm": 0.481, "s": 0.175, "r2": 0.141, "r2_ci": (0.09, 0.20)},
    "ace": {"alpha": 0.199, "llm": 0.506, "r2": 0.137, "r2_ci": (0.08, 0.20)},
    "ace+s": {"alpha": 0.128, "llm": 0.484, "s": 0.166, "r2": 0.171, "r2_ci": (0.12, 0.24)},
}  # fmt: skip
