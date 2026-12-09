# Dataframe: `nick-bahier/p17_koijen_levy_2026:extension_r2_by_week` - Extension: R² by return leg through the season


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-09T03:16:18+00:00" title="2026-12-09 03:16 UTC">2026-12-09</time></p>
```


Ranks are taken within the events seen so far, as a live tracker would. A model's rows appear once its prediction logs are committed. Weeks with fewer than 30 events so far are left out.


## DataFrame Glimpse

```text
Rows: 200
Columns: 8
$ season <str> '2025Q4', '2025Q4', '2025Q4', '2025Q4', '2025Q4'
$ week   <i64> 2, 2, 2, 2, 2
$ return <str> 'close to close', 'overnight', 'intraday', '5-day drift', 'close to close'
$ signal <str> 'surprise_pct', 'surprise_pct', 'surprise_pct', 'surprise_pct', 'gemini_full'
$ n      <i64> 90, 90, 90, 90, 90
$ r2     <f64> 0.01481426391413565, 0.0712273809240539, 0.021722485130158287, 0.011674040109891926, 0.025145966980426482
$ r2_lo  <f64> 1.1369671918176094e-05, 0.000304225801464717, 4.06040502378857e-06, 6.116155588459243e-07, 4.299546609645717e-06
$ r2_hi  <f64> 0.14196401525145053, 0.25116439122679146, 0.16742952596305735, 0.13457270439328722, 0.19552374371790976


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `nick-bahier/p17_koijen_levy_2026:extension_r2_by_week`, of pipeline `nick-bahier/p17_koijen_levy_2026`     |
| Where                          | `_data/extension_r2_by_week.parquet`                                                                 |
| Content                        | `sha256:8913c7388ac4c26417e95042938bee21c6cdebd875c548f1261af065efd6e054` · 10,560 bytes · 200 rows · 8 columns                                                               |
| Built by                       | `doit` in `nick-bahier/p17_koijen_levy_2026`                                 |
| Series                         | 8 columns documented                                             |



**Used by:** `nick-bahier/p17_koijen_levy_2026:chart/extension_r2_by_week`



## Dataframe Manifest

| Dataframe Name                 | Extension: R² by return leg through the season                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [extension_r2_by_week](../nick-bahier--p17_koijen_levy_2026/extension_r2_by_week.md)                                       |
| Sources                        | clean_events, predictions                                          |
| Providers                      | Derived                                        |
| How is data pulled?            | src/extension_by_week.py                                                   |
| Dataframe Path                 | `_data/extension_r2_by_week.parquet`                                                        |


**Linked Charts:**


- [nick-bahier/p17_koijen_levy_2026:chart/extension_r2_by_week](../../charts/nick-bahier--p17_koijen_levy_2026.extension_r2_by_week.md)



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

