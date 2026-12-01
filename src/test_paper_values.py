"""Internal-consistency checks on the hand transcription in paper_values.py.

These catch typing slips (a row that no longer sums to its total), not
misreadings of the PDF. See the TRANSCRIPTION HAZARD note in paper_values.py.
"""

import paper_values as pv


def test_table1_panel_a_rows_sum_to_week_totals():
    for week, counts in pv.TABLE1_PANEL_A.items():
        assert sum(counts) == pv.TABLE1_PANEL_A_WEEK_TOTALS[week], week


def test_table1_panel_a_columns_sum_to_industry_totals():
    col_sums = [sum(col) for col in zip(*pv.TABLE1_PANEL_A.values())]
    assert col_sums == pv.TABLE1_PANEL_A_INDUSTRY_TOTALS


def test_sample_sizes_agree_across_tables():
    assert sum(pv.TABLE1_PANEL_A_INDUSTRY_TOTALS) == pv.SAMPLE_SIZE
    assert sum(pv.TABLE1_PANEL_A_WEEK_TOTALS.values()) == pv.SAMPLE_SIZE
    assert pv.TABLE1_PANEL_B["Total"][0] == pv.SAMPLE_SIZE
    assert pv.N_EARLY + pv.N_LATE == pv.SAMPLE_SIZE


def test_text_quoted_counts_match_table1():
    # Section 3.2 quotes these counts in prose; the table must agree.
    fin = pv.FF12_INDUSTRIES.index("Fin")
    hlth = pv.FF12_INDUSTRIES.index("Hlth")
    buseq = pv.FF12_INDUSTRIES.index("BusEq")
    assert pv.TABLE1_PANEL_A[2][fin] == 36 and pv.TABLE1_PANEL_A[3][fin] == 89
    assert pv.TABLE1_PANEL_A[5][hlth] + pv.TABLE1_PANEL_A[6][hlth] == 254
    assert pv.TABLE1_PANEL_A[5][buseq] == 198


def test_every_r2_lies_inside_its_interval():
    for name, table in [("2", pv.TABLE2), ("3", pv.TABLE3), ("4", pv.TABLE4),
                        ("5", pv.TABLE5), ("6", pv.TABLE6), ("7", pv.TABLE7)]:
        for spec, row in table.items():
            lo, hi = row["r2_ci"]
            assert lo <= row["r2"] <= hi, (name, spec)


def test_table6_baseline_with_surprise_is_table5_gemini_late():
    # Both are Gemini on the late sample with the default prompt and surprise.
    assert pv.TABLE6["baseline+s"]["r2"] == pv.TABLE5[("gemini", "late")]["r2"]
