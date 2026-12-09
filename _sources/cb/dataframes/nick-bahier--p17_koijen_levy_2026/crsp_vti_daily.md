# Dataframe: `nick-bahier/p17_koijen_levy_2026:crsp_vti_daily` - Market proxy (VTI) daily


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-08T05:52:52+00:00" title="2026-12-08 05:52 UTC">2026-12-08</time></p>
```


Raw pull. Market-adjusted returns subtract the same leg of this series.


## DataFrame Glimpse

```text
Rows: 85
Columns: 7
$ permno           <i64> 90878, 90878, 90878, 90878, 90878
$ date    <datetime[ns]> 2025-09-02 00:00:00, 2025-09-03 00:00:00, 2025-09-04 00:00:00, 2025-09-05 00:00:00, 2025-09-08 00:00:00
$ openprc          <f64> 314.52, 317.04, 317.84, 321.61, 320.44
$ prc              <f64> 315.99, 317.33, 320.14, 319.55, 320.57
$ ret              <f64> -0.006945, 0.004241, 0.008855, -0.001843, 0.003192
$ retx             <f64> -0.006945, 0.004241, 0.008855, -0.001843, 0.003192
$ cfacpr           <f64> 1.0, 1.0, 1.0, 1.0, 1.0


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `nick-bahier/p17_koijen_levy_2026:crsp_vti_daily`, of pipeline `nick-bahier/p17_koijen_levy_2026`     |
| Where                          | `_data/crsp_vti_daily.parquet`                                                                 |
| Content                        | `sha256:a78e90c74e172f9067988666f77ebbb0302a6f51c7fd686ffc7237aa38ebba71` · 8,177 bytes · 85 rows · 7 columns                                                               |
| Built by                       | `doit` in `nick-bahier/p17_koijen_levy_2026`                                 |
| Series                         | 6 columns documented                                             |





## Dataframe Manifest

| Dataframe Name                 | Market proxy (VTI) daily                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [crsp_vti_daily](../nick-bahier--p17_koijen_levy_2026/crsp_vti_daily.md)                                       |
| Sources                        | CRSP daily stock file, CIZ format (crsp.dsf_v2)                                          |
| Providers                      | CRSP via WRDS                                        |
| How is data pulled?            | src/pull_crsp_daily.py, WRDS SQL query on the VTI permno                                                   |
| Data available up to (min)     | 2025-12-31 00:00:00                                                             |
| Data available up to (max)     | 2025-12-31 00:00:00                                                             |
| Dataframe Path                 | `_data/crsp_vti_daily.parquet`                                                        |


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

