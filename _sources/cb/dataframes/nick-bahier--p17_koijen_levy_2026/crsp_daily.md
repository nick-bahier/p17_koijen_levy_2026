# Dataframe: `nick-bahier/p17_koijen_levy_2026:crsp_daily` - CRSP daily stock file


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-08T05:52:52+00:00" title="2026-12-08 05:52 UTC">2026-12-08</time></p>
```


Raw pull with CIZ columns renamed to SIZ names (openprc, prc, ret, retx, cfacpr). A negative prc is a bid/ask midpoint. src/event_returns.py splits each event-day return into overnight and intraday legs.


## DataFrame Glimpse

```text
Rows: 891133
Columns: 7
$ permno           <i64> 10026, 10026, 10026, 10026, 10026
$ date    <datetime[ns]> 2025-09-02 00:00:00, 2025-09-03 00:00:00, 2025-09-04 00:00:00, 2025-09-05 00:00:00, 2025-09-08 00:00:00
$ openprc          <f64> 111.43, 108.5, 108.83, 108.3, 108.94
$ prc              <f64> 109.32, 108.85, 108.3, 109.0, 108.34
$ ret              <f64> -0.020167, -0.004299, -0.005053, 0.006464, -0.006055
$ retx             <f64> -0.020167, -0.004299, -0.005053, 0.006464, -0.006055
$ cfacpr           <f64> 1.0, 1.0, 1.0, 1.0, 1.0


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `nick-bahier/p17_koijen_levy_2026:crsp_daily`, of pipeline `nick-bahier/p17_koijen_levy_2026`     |
| Where                          | `_data/crsp_daily.parquet`                                                                 |
| Content                        | `sha256:8b35fd6568ce614cb4cee78693e30291576b6dc9b734d0c36a2044964a55873a` · 12,457,583 bytes · 891,133 rows · 7 columns                                                               |
| Built by                       | `doit` in `nick-bahier/p17_koijen_levy_2026`                                 |
| Series                         | 6 columns documented                                             |





## Dataframe Manifest

| Dataframe Name                 | CRSP daily stock file                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [crsp_daily](../nick-bahier--p17_koijen_levy_2026/crsp_daily.md)                                       |
| Sources                        | CRSP daily stock file, CIZ format (crsp.dsf_v2)                                          |
| Providers                      | CRSP via WRDS                                        |
| How is data pulled?            | src/pull_crsp_daily.py, WRDS SQL query                                                   |
| Data available up to (min)     | 2025-12-31 00:00:00                                                             |
| Data available up to (max)     | 2025-12-31 00:00:00                                                             |
| Dataframe Path                 | `_data/crsp_daily.parquet`                                                        |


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

