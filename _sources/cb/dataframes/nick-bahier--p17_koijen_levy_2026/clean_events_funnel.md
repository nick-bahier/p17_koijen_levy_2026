# Dataframe: `nick-bahier/p17_koijen_levy_2026:clean_events_funnel` - Cleaning funnel


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-08T05:54:06+00:00" title="2026-12-08 05:54 UTC">2026-12-08</time></p>
```


Counts only. Used for the filter table and the coverage-through-time figure.


## DataFrame Glimpse

```text
Rows: 175
Columns: 4
$ step             <str> 'I/B/E/S announcements in a season window', 'I/B/E/S announcements in a season window', 'I/B/E/S announcements in a season window', 'I/B/E/S announcements in a season window', 'I/B/E/S announcements in a season window'
$ season           <str> '2025Q4', '2025Q4', '2025Q4', '2025Q4', '2025Q4'
$ week_of <datetime[ns]> 2025-09-29 00:00:00, 2025-10-06 00:00:00, 2025-10-13 00:00:00, 2025-10-20 00:00:00, 2025-10-27 00:00:00
$ n                <i64> 18, 22, 93, 382, 845


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `nick-bahier/p17_koijen_levy_2026:clean_events_funnel`, of pipeline `nick-bahier/p17_koijen_levy_2026`     |
| Where                          | `_data/clean_events_funnel.parquet`                                                                 |
| Content                        | `sha256:a0a051ff1ac2f147f3fe32e121d98c7fc8e569895f6cc6809fa6172df99aad8f` · 4,433 bytes · 175 rows · 4 columns                                                               |
| Built by                       | `doit` in `nick-bahier/p17_koijen_levy_2026`                                 |
| Series                         | 3 columns documented                                             |



**Used by:** `nick-bahier/p17_koijen_levy_2026:chart/coverage_by_week`



## Dataframe Manifest

| Dataframe Name                 | Cleaning funnel                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [clean_events_funnel](../nick-bahier--p17_koijen_levy_2026/clean_events_funnel.md)                                       |
| Sources                        | I/B/E/S, Capital IQ Transcripts                                          |
| Providers                      | WRDS                                        |
| How is data pulled?            | src/clean_events.py                                                   |
| Data available up to (min)     | 2026-08-17 00:00:00                                                             |
| Data available up to (max)     | 2026-08-17 00:00:00                                                             |
| Dataframe Path                 | `_data/clean_events_funnel.parquet`                                                        |


**Linked Charts:**


- [nick-bahier/p17_koijen_levy_2026:chart/coverage_by_week](../../charts/nick-bahier--p17_koijen_levy_2026.coverage_by_week.md)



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

