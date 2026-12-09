# Dataframe: `nick-bahier/p17_koijen_levy_2026:link_ibes_crsp_link` - I/B/E/S to CRSP link


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-08T05:52:24+00:00" title="2026-12-08 05:52 UTC">2026-12-08</time></p>
```


Raw table. Links still active at the table's refresh end on that date and are treated as open-ended in clean_events.py.


## DataFrame Glimpse

```text
Rows: 37662
Columns: 6
$ ticker <str> '0000', '0001', '0001', '0004', '000R'
$ permno <i64> 14471, 14392, null, 14418, 14378
$ ncusip <str> '87482X10', '26878510', null, '02504D10', '14163310'
$ sdate  <str> '2014-02-20', '2014-02-20', '2019-06-20', '2014-02-20', '2014-02-20'
$ edate  <str> '2016-08-31', '2019-05-22', '2023-12-31', '2018-08-24', '2020-02-10'
$ score  <f64> 1.0, 1.0, 6.0, 1.0, 1.0


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `nick-bahier/p17_koijen_levy_2026:link_ibes_crsp_link`, of pipeline `nick-bahier/p17_koijen_levy_2026`     |
| Where                          | `_data/link_ibes_crsp_link.parquet`                                                                 |
| Content                        | `sha256:865bf84a8372689e8603d72d6c0a0c3b90ae1f331dfe46c6e5165add2c90d7f1` · 777,993 bytes · 37,662 rows · 6 columns                                                               |
| Built by                       | `doit` in `nick-bahier/p17_koijen_levy_2026`                                 |
| Series                         | 6 columns documented                                             |





## Dataframe Manifest

| Dataframe Name                 | I/B/E/S to CRSP link                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [link_ibes_crsp_link](../nick-bahier--p17_koijen_levy_2026/link_ibes_crsp_link.md)                                       |
| Sources                        | WRDS (wrdsapps.ibcrsphist)                                          |
| Providers                      | WRDS                                        |
| How is data pulled?            | src/pull_links.py, WRDS SQL query                                                   |
| Dataframe Path                 | `_data/link_ibes_crsp_link.parquet`                                                        |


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

