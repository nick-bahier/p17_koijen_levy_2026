# Dataframe: `nick-bahier/p17_koijen_levy_2026:live_prices` - Live daily prices (2026Q3)


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-08T05:54:02+00:00" title="2026-12-08 05:54 UTC">2026-12-08</time></p>
```


Used only on security-days that CRSP has not released. ret is the change in the adjusted close; prc and openprc are split-adjusted. The wrds tests compare it with CRSP on shared days.


## DataFrame Glimpse

```text
Rows: 738359
Columns: 6
$ permno           <i64> 10026, 10026, 10026, 10026, 10026
$ date    <datetime[ns]> 2025-12-01 00:00:00, 2025-12-02 00:00:00, 2025-12-03 00:00:00, 2025-12-04 00:00:00, 2025-12-05 00:00:00
$ openprc          <f64> 92.1500015258789, 93.54000091552734, 91.6699981689453, 91.86000061035156, 90.7799987792969
$ prc              <f64> 94.0299987792969, 91.63999938964844, 92.45999908447266, 91.1999969482422, 90.9700012207031
$ ret              <f64> null, -0.02541742390780255, 0.00894798665975527, -0.013627501583561519, -0.002521859096065948
$ symbol           <str> 'JJSF', 'JJSF', 'JJSF', 'JJSF', 'JJSF'


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `nick-bahier/p17_koijen_levy_2026:live_prices`, of pipeline `nick-bahier/p17_koijen_levy_2026`     |
| Where                          | `_data/live_prices.parquet`                                                                 |
| Content                        | `sha256:988bfd1229d5879b6759e48b117bfef023b2b0440fa213d5c7a3724572e741f0` · 9,738,298 bytes · 738,359 rows · 6 columns                                                               |
| Built by                       | `doit` in `nick-bahier/p17_koijen_levy_2026`                                 |
| Series                         | 5 columns documented                                             |





## Dataframe Manifest

| Dataframe Name                 | Live daily prices (2026Q3)                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [live_prices](../nick-bahier--p17_koijen_levy_2026/live_prices.md)                                       |
| Sources                        | Yahoo Finance via yfinance                                          |
| Providers                      | Yahoo Finance                                        |
| How is data pulled?            | src/pull_live_prices.py, yfinance download                                                   |
| Data available up to (min)     | 2026-10-21 00:00:00                                                             |
| Data available up to (max)     | 2026-10-21 00:00:00                                                             |
| Dataframe Path                 | `_data/live_prices.parquet`                                                        |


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

