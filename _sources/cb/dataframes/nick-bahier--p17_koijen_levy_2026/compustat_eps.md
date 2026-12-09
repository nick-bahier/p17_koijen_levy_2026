# Dataframe: `nick-bahier/p17_koijen_levy_2026:compustat_eps` - Compustat quarterly EPS


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-08T05:55:14+00:00" title="2026-12-08 05:55 UTC">2026-12-08</time></p>
```


Raw pull with standard industrial, standardized, domestic, consolidated filters.


## DataFrame Glimpse

```text
Rows: 93127
Columns: 5
$ gvkey             <str> '001004', '001004', '001004', '001004', '001004'
$ datadate <datetime[ns]> 2025-02-28 00:00:00, 2025-05-31 00:00:00, 2025-08-31 00:00:00, 2025-11-30 00:00:00, 2026-02-28 00:00:00
$ rdq      <datetime[ns]> 2025-03-27 00:00:00, 2025-07-16 00:00:00, 2025-09-23 00:00:00, 2026-01-06 00:00:00, 2026-03-24 00:00:00
$ epspxq            <f64> -0.25, 0.95, 0.96, 0.91, 1.72
$ epsfxq            <f64> -0.25, 0.95, 0.95, 0.9, 1.71


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `nick-bahier/p17_koijen_levy_2026:compustat_eps`, of pipeline `nick-bahier/p17_koijen_levy_2026`     |
| Where                          | `_data/compustat_eps.parquet`                                                                 |
| Content                        | `sha256:0252290eecb911ea76ab4b804e6d74cd7860972391e53b759ec810f612af9a14` · 419,181 bytes · 93,127 rows · 5 columns                                                               |
| Built by                       | `doit` in `nick-bahier/p17_koijen_levy_2026`                                 |
| Series                         | 4 columns documented                                             |





## Dataframe Manifest

| Dataframe Name                 | Compustat quarterly EPS                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [compustat_eps](../nick-bahier--p17_koijen_levy_2026/compustat_eps.md)                                       |
| Sources                        | Compustat Fundamentals Quarterly (comp.fundq)                                          |
| Providers                      | S&P Global via WRDS                                        |
| How is data pulled?            | src/pull_compustat_eps.py, WRDS SQL query                                                   |
| Data available up to (min)     | 2026-10-31 00:00:00                                                             |
| Data available up to (max)     | 2026-11-30 00:00:00                                                             |
| Dataframe Path                 | `_data/compustat_eps.parquet`                                                        |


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

