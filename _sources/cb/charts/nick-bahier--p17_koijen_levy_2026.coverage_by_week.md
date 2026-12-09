---
date: "2026-12-07 23:55:23"
tags: "I/B/E/S, Capital IQ Transcripts"
---

# Chart: Coverage through time
Announcements per week at each linking step, for both seasons, to show where coverage drops and where the data ends.


```{raw} html
<p class="cb-freshness">Chart updated <time class="cb-relative-time" datetime="2026-12-08T05:55:23+00:00" title="2026-12-08 05:55 UTC">2026-12-08</time> · Data updated <time class="cb-relative-time" datetime="2026-12-08T05:54:06+00:00" title="2026-12-08 05:54 UTC">2026-12-08</time></p>
```


## Chart
```{raw} html
<iframe src="../../_static/nick-bahier--p17_koijen_levy_2026/coverage_by_week.html" height="500px" width="100%"></iframe>

<p style="text-align: center;">Sources: I/B/E/S, Capital IQ Transcripts</p>
```
[Full Screen Chart](../download_chart/nick-bahier--p17_koijen_levy_2026/coverage_by_week.html)




Weekly counts of I/B/E/S announcements that have a consensus, a CRSP permno and a Capital IQ earnings call. The Capital IQ line sits below the others because many firms hold no call, and every line stops where the source data ends (I/B/E/S on 2026-08-20).



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Chart `nick-bahier/p17_koijen_levy_2026:chart/coverage_by_week`, of pipeline `nick-bahier/p17_koijen_levy_2026`     |
| Where                          | `./_output/coverage_by_week.html`                                                                 |
| Content                        | `sha256:fea35dfa95f415f9504257f2dfa9e06a29df56a59707a8a370efd5810e282c07` · 4,831,110 bytes                                                               |
| Built by                       | `doit` in `nick-bahier/p17_koijen_levy_2026`                                 |


**Made from:**

- `nick-bahier/p17_koijen_levy_2026:clean_events_funnel`: now at `sha256:a0a051ff1ac2…`





## Chart Specs

| Chart Name             | Coverage through time                                                   |
|------------------------|------------------------------------------------------------|
| Chart ID               | coverage_by_week                                               |
| HTML Chart             | [HTML](../download_chart/nick-bahier--p17_koijen_levy_2026/coverage_by_week.html)    |


## Dataframe Manifest

| Dataframe Name                 | Cleaning funnel                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [clean_events_funnel](../dataframes/nick-bahier--p17_koijen_levy_2026/clean_events_funnel.md)                                       |
| Sources                        | I/B/E/S, Capital IQ Transcripts                                          |
| Providers                      | WRDS                                        |
| How is data pulled?            | src/clean_events.py                                                   |
| Dataframe Path                 | `_data/clean_events_funnel.parquet`                                                        |


**Linked Charts:**


- [nick-bahier/p17_koijen_levy_2026:chart/coverage_by_week](../charts/nick-bahier--p17_koijen_levy_2026.coverage_by_week.md)



## Pipeline Manifest

| Pipeline Name                   | P17 Koijen Levy 2026                       |
|---------------------------------|--------------------------------------------------------|
| Pipeline ID                     | [nick-bahier/p17_koijen_levy_2026](../../index.md)              |
| Maintainer                      | Ujan Banerjee, Apollinaire Abi, Nicolas Bahier, Marco Sukhatme               |
| Contributors                    | Ujan Banerjee, Apollinaire Abi, Nicolas Bahier, Marco Sukhatme |
| Repository                     | https://github.com/nick-bahier/p17_koijen_levy_2026                  |
| Pipeline Web Page               | <a href="https://nick-bahier.github.io/p17_koijen_levy_2026/">Pipeline Web Page</a> |
| OS Compatibility                | Windows, Linux, macOS |
| Linked Dataframes               |  [nick-bahier/p17_koijen_levy_2026:ciq_transcript_events](../dataframes/nick-bahier--p17_koijen_levy_2026/ciq_transcript_events.md)<br>  [nick-bahier/p17_koijen_levy_2026:clean_events](../dataframes/nick-bahier--p17_koijen_levy_2026/clean_events.md)<br>  [nick-bahier/p17_koijen_levy_2026:clean_events_funnel](../dataframes/nick-bahier--p17_koijen_levy_2026/clean_events_funnel.md)<br>  [nick-bahier/p17_koijen_levy_2026:compustat_eps](../dataframes/nick-bahier--p17_koijen_levy_2026/compustat_eps.md)<br>  [nick-bahier/p17_koijen_levy_2026:compustat_sic](../dataframes/nick-bahier--p17_koijen_levy_2026/compustat_sic.md)<br>  [nick-bahier/p17_koijen_levy_2026:crsp_daily](../dataframes/nick-bahier--p17_koijen_levy_2026/crsp_daily.md)<br>  [nick-bahier/p17_koijen_levy_2026:crsp_vti_daily](../dataframes/nick-bahier--p17_koijen_levy_2026/crsp_vti_daily.md)<br>  [nick-bahier/p17_koijen_levy_2026:extension_r2_by_week](../dataframes/nick-bahier--p17_koijen_levy_2026/extension_r2_by_week.md)<br>  [nick-bahier/p17_koijen_levy_2026:ibes_statsum_quarterly](../dataframes/nick-bahier--p17_koijen_levy_2026/ibes_statsum_quarterly.md)<br>  [nick-bahier/p17_koijen_levy_2026:link_ccm_link](../dataframes/nick-bahier--p17_koijen_levy_2026/link_ccm_link.md)<br>  [nick-bahier/p17_koijen_levy_2026:link_ciq_gvkey](../dataframes/nick-bahier--p17_koijen_levy_2026/link_ciq_gvkey.md)<br>  [nick-bahier/p17_koijen_levy_2026:link_ibes_crsp_link](../dataframes/nick-bahier--p17_koijen_levy_2026/link_ibes_crsp_link.md)<br>  [nick-bahier/p17_koijen_levy_2026:live_prices](../dataframes/nick-bahier--p17_koijen_levy_2026/live_prices.md)<br>  [nick-bahier/p17_koijen_levy_2026:live_vti_daily](../dataframes/nick-bahier--p17_koijen_levy_2026/live_vti_daily.md)<br>  [nick-bahier/p17_koijen_levy_2026:lm_scores](../dataframes/nick-bahier--p17_koijen_levy_2026/lm_scores.md)<br>  |


**Build Commands:**
```
doit
```
