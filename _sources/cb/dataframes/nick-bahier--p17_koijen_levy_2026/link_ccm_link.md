# Dataframe: `nick-bahier/p17_koijen_levy_2026:link_ccm_link` - CRSP/Compustat merged link


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-08T05:52:24+00:00" title="2026-12-08 05:52 UTC">2026-12-08</time></p>
```


Raw table. Only link types LC and LU are used, preferring primary links.


## DataFrame Glimpse

```text
Rows: 92711
Columns: 9
$ gvkey     <str> '001000', '001000', '001000', '001001', '001001'
$ linkprim  <str> 'C', 'P', 'P', 'C', 'P'
$ liid      <str> '00X', '01', '01', '00X', '01'
$ linktype  <str> 'NU', 'NU', 'LU', 'NU', 'LU'
$ lpermno   <f64> null, null, 25881.0, null, 10015.0
$ lpermco   <f64> null, null, 23369.0, null, 6398.0
$ usedflag  <f64> -1.0, -1.0, 1.0, -1.0, 1.0
$ linkdt    <str> '1961-01-01', '1970-09-30', '1970-11-13', '1978-01-01', '1983-09-20'
$ linkenddt <str> '1970-09-29', '1970-11-12', '1978-06-30', '1983-09-19', '1986-07-31'


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `nick-bahier/p17_koijen_levy_2026:link_ccm_link`, of pipeline `nick-bahier/p17_koijen_levy_2026`     |
| Where                          | `_data/link_ccm_link.parquet`                                                                 |
| Content                        | `sha256:f68239d3f30fc8669848f61f40bb2758c721150912b1460bef2d02404d3b6f84` · 1,356,099 bytes · 92,711 rows · 9 columns                                                               |
| Built by                       | `doit` in `nick-bahier/p17_koijen_levy_2026`                                 |
| Series                         | 9 columns documented                                             |





## Dataframe Manifest

| Dataframe Name                 | CRSP/Compustat merged link                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [link_ccm_link](../nick-bahier--p17_koijen_levy_2026/link_ccm_link.md)                                       |
| Sources                        | CRSP/Compustat Merged (crsp.ccmxpf_linktable)                                          |
| Providers                      | WRDS                                        |
| How is data pulled?            | src/pull_links.py, WRDS SQL query                                                   |
| Dataframe Path                 | `_data/link_ccm_link.parquet`                                                        |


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

