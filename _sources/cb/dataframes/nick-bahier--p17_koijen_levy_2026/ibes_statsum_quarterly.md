# Dataframe: `nick-bahier/p17_koijen_levy_2026:ibes_statsum_quarterly` - I/B/E/S quarterly EPS consensus snapshots


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-08T05:52:16+00:00" title="2026-12-08 05:52 UTC">2026-12-08</time></p>
```


Raw snapshots; the last snapshot strictly before the announcement is chosen in clean_events.py. Actuals may appear in two currencies, so curr_act is kept.


## DataFrame Glimpse

```text
Rows: 46510
Columns: 14
$ ticker               <str> '000Y', '000Y', '000Y', '000Y', '000Y'
$ cusip                <str> '90400D10', '90400D10', '90400D10', '90400D10', '90400D10'
$ oftic                <str> 'RARE', 'RARE', 'RARE', 'RARE', 'RARE'
$ cname                <str> 'ULTRAGENYX', 'ULTRAGENYX', 'ULTRAGENYX', 'ULTRAGENYX', 'ULTRAGENYX'
$ statpers    <datetime[ns]> 2025-08-14 00:00:00, 2025-09-18 00:00:00, 2025-10-16 00:00:00, 2025-11-20 00:00:00, 2025-12-18 00:00:00
$ fpedats     <datetime[ns]> 2025-09-30 00:00:00, 2025-09-30 00:00:00, 2025-09-30 00:00:00, 2025-12-31 00:00:00, 2025-12-31 00:00:00
$ numest               <f64> 19.0, 19.0, 19.0, 17.0, 18.0
$ meanest              <f64> -1.24, -1.23, -1.23, -1.18, -1.17
$ medest               <f64> -1.29, -1.24, -1.24, -1.16, -1.14
$ stdev                <f64> 0.12, 0.12, 0.12, 0.3, 0.3
$ actual               <f64> -1.81, -1.81, -1.81, -1.29, -1.29
$ curr_act             <str> 'USD', 'USD', 'USD', 'USD', 'USD'
$ anndats_act <datetime[ns]> 2025-11-04 00:00:00, 2025-11-04 00:00:00, 2025-11-04 00:00:00, 2026-02-12 00:00:00, 2026-02-12 00:00:00
$ anntims_act          <str> '16:05:00', '16:05:00', '16:05:00', '16:01:00', '16:01:00'


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `nick-bahier/p17_koijen_levy_2026:ibes_statsum_quarterly`, of pipeline `nick-bahier/p17_koijen_levy_2026`     |
| Where                          | `_data/ibes_statsum_quarterly.parquet`                                                                 |
| Content                        | `sha256:ee7b791f0adcb99d3dda91962b5a57ae7bc5610e2ec8a8cf67c1e08e7c15a6e3` · 588,087 bytes · 46,510 rows · 14 columns                                                               |
| Built by                       | `doit` in `nick-bahier/p17_koijen_levy_2026`                                 |
| Series                         | 13 columns documented                                             |





## Dataframe Manifest

| Dataframe Name                 | I/B/E/S quarterly EPS consensus snapshots                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [ibes_statsum_quarterly](../nick-bahier--p17_koijen_levy_2026/ibes_statsum_quarterly.md)                                       |
| Sources                        | I/B/E/S summary history (tr_ibes.statsum_epsus)                                          |
| Providers                      | LSEG (Refinitiv) via WRDS                                        |
| How is data pulled?            | src/pull_ibes.py, WRDS SQL query                                                   |
| Data available up to (min)     | 2026-08-20 00:00:00                                                             |
| Data available up to (max)     | 2026-08-20 00:00:00                                                             |
| Dataframe Path                 | `_data/ibes_statsum_quarterly.parquet`                                                        |


**Linked Charts:**

- None


## Pipeline Manifest

| Pipeline Name                   | P17 Koijen Levy 2026                       |
|---------------------------------|--------------------------------------------------------|
| Pipeline ID                     | [nick-bahier/p17_koijen_levy_2026](../../../index.md)              |
| Maintainer                      | Ujan Banerjee, Apollinaire Abi, Nicolas Bahier, Marco Sukhatme               |
| Contributors                    | Ujan Banerjee, Apollinaire Abi, Nicolas Bahier, Marco Sukhatme |
| Repository                     | https://github.com/nick-bahier/p17_koijen_levy_2026                  |
| Pipeline Web Page               | <a href="https://nick-bahier.github.io/p17_koijen_levy_2026/">Pipeline Web Page</a> |
| OS Compatibility                | Windows, Linux, macOS |
| Linked Dataframes               |  [nick-bahier/p17_koijen_levy_2026:ciq_transcript_events](../../dataframes/nick-bahier--p17_koijen_levy_2026/ciq_transcript_events.md)<br>  [nick-bahier/p17_koijen_levy_2026:clean_events](../../dataframes/nick-bahier--p17_koijen_levy_2026/clean_events.md)<br>  [nick-bahier/p17_koijen_levy_2026:clean_events_funnel](../../dataframes/nick-bahier--p17_koijen_levy_2026/clean_events_funnel.md)<br>  [nick-bahier/p17_koijen_levy_2026:compustat_eps](../../dataframes/nick-bahier--p17_koijen_levy_2026/compustat_eps.md)<br>  [nick-bahier/p17_koijen_levy_2026:compustat_sic](../../dataframes/nick-bahier--p17_koijen_levy_2026/compustat_sic.md)<br>  [nick-bahier/p17_koijen_levy_2026:crsp_daily](../../dataframes/nick-bahier--p17_koijen_levy_2026/crsp_daily.md)<br>  [nick-bahier/p17_koijen_levy_2026:crsp_vti_daily](../../dataframes/nick-bahier--p17_koijen_levy_2026/crsp_vti_daily.md)<br>  [nick-bahier/p17_koijen_levy_2026:extension_r2_by_week](../../dataframes/nick-bahier--p17_koijen_levy_2026/extension_r2_by_week.md)<br>  [nick-bahier/p17_koijen_levy_2026:ibes_statsum_quarterly](../../dataframes/nick-bahier--p17_koijen_levy_2026/ibes_statsum_quarterly.md)<br>  [nick-bahier/p17_koijen_levy_2026:link_ccm_link](../../dataframes/nick-bahier--p17_koijen_levy_2026/link_ccm_link.md)<br>  [nick-bahier/p17_koijen_levy_2026:link_ciq_gvkey](../../dataframes/nick-bahier--p17_koijen_levy_2026/link_ciq_gvkey.md)<br>  [nick-bahier/p17_koijen_levy_2026:link_ibes_crsp_link](../../dataframes/nick-bahier--p17_koijen_levy_2026/link_ibes_crsp_link.md)<br>  [nick-bahier/p17_koijen_levy_2026:live_prices](../../dataframes/nick-bahier--p17_koijen_levy_2026/live_prices.md)<br>  [nick-bahier/p17_koijen_levy_2026:live_vti_daily](../../dataframes/nick-bahier--p17_koijen_levy_2026/live_vti_daily.md)<br>  [nick-bahier/p17_koijen_levy_2026:lm_scores](../../dataframes/nick-bahier--p17_koijen_levy_2026/lm_scores.md)<br>  |


**Build Commands:**
```
doit
```

