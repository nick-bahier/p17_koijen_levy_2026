# Dataframe: `nick-bahier/p17_koijen_levy_2026:live_vti_daily` - Live market proxy (VTI) daily (2026Q3)


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-08T05:54:02+00:00" title="2026-12-08 05:54 UTC">2026-12-08</time></p>
```


ret is the change in the adjusted close. Used only on days that CRSP has not released.


## DataFrame Glimpse

```text
Rows: 224
Columns: 6
$ permno           <i64> 0, 0, 0, 0, 0
$ date    <datetime[ns]> 2025-12-01 00:00:00, 2025-12-02 00:00:00, 2025-12-03 00:00:00, 2025-12-04 00:00:00, 2025-12-05 00:00:00
$ openprc          <f64> 333.959991455078, 335.6499938964844, 334.760009765625, 337.239990234375, 337.57000732421875
$ prc              <f64> 334.6600036621094, 335.05999755859375, 336.55999755859375, 337.0899963378906, 337.55999755859375
$ ret              <f64> null, 0.0011952216956856443, 0.004476799763875716, 0.0015746665228648649, 0.0013942778113418264
$ symbol           <str> 'VTI', 'VTI', 'VTI', 'VTI', 'VTI'


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `nick-bahier/p17_koijen_levy_2026:live_vti_daily`, of pipeline `nick-bahier/p17_koijen_levy_2026`     |
| Where                          | `_data/live_vti_daily.parquet`                                                                 |
| Content                        | `sha256:32ffc3b2093ac0af8a7fb7fad99dae88a144eb50432bbd2cee7b3f5f2c3fa3dd` · 11,193 bytes · 224 rows · 6 columns                                                               |
| Built by                       | `doit` in `nick-bahier/p17_koijen_levy_2026`                                 |
| Series                         | 5 columns documented                                             |





## Dataframe Manifest

| Dataframe Name                 | Live market proxy (VTI) daily (2026Q3)                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [live_vti_daily](../nick-bahier--p17_koijen_levy_2026/live_vti_daily.md)                                       |
| Sources                        | Yahoo Finance via yfinance                                          |
| Providers                      | Yahoo Finance                                        |
| How is data pulled?            | src/pull_live_prices.py, yfinance download                                                   |
| Data available up to (min)     | 2026-10-21 00:00:00                                                             |
| Data available up to (max)     | 2026-10-21 00:00:00                                                             |
| Dataframe Path                 | `_data/live_vti_daily.parquet`                                                        |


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

