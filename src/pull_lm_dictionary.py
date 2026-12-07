"""Cache the active tone words from Notre Dame's 1993–2025 master dictionary."""

import pandas as pd

from settings import config

SOURCE = "https://docs.google.com/spreadsheets/d/1P3KtWuDyQT2Eu_VwTU3D2sEeQxR9dWCS/export?format=csv"


def pull_dictionary(source=SOURCE):
    """Keep words marked as active in either of the two sentiment categories."""
    words = pd.read_csv(
        source, usecols=["Word", "Positive", "Negative"], keep_default_na=False
    )
    words = words.loc[(words.Positive > 0) | (words.Negative > 0)]
    if not (words.Positive.gt(0).any() and words.Negative.gt(0).any()):
        raise ValueError("The dictionary must contain positive and negative words.")
    dest = config("DATA_DIR") / "lm_dictionary.parquet"
    dest.parent.mkdir(parents=True, exist_ok=True)
    words.to_parquet(dest, index=False)
