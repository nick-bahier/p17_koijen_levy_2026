---
date: "2026-12-08 21:16:19"
tags: "clean_events, predictions"
category: "Extension, Overnight, Intraday"
---

# Chart: Overnight and intraday R² through the season
How much of each return leg the earnings surprise and the models explain as the season's reporting weeks come in.


```{raw} html
<p class="cb-freshness">Chart updated <time class="cb-relative-time" datetime="2026-12-09T03:16:19+00:00" title="2026-12-09 03:16 UTC">2026-12-09</time> · Data updated <time class="cb-relative-time" datetime="2026-12-09T03:16:18+00:00" title="2026-12-09 03:16 UTC">2026-12-09</time></p>
```


## Chart
```{raw} html
<iframe src="../../_static/nick-bahier--p17_koijen_levy_2026/extension_r2_by_week.html" height="500px" width="100%"></iframe>

<p style="text-align: center;">Sources: clean_events, predictions</p>
```
[Full Screen Chart](../download_chart/nick-bahier--p17_koijen_levy_2026/extension_r2_by_week.html)




One panel per season, one line per return leg, with 99% bootstrap intervals. If a signal explains the overnight return but not the intraday one, the market has priced the call by the open, and a reader who trades after the open gains little from it.



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Chart `nick-bahier/p17_koijen_levy_2026:chart/extension_r2_by_week`, of pipeline `nick-bahier/p17_koijen_levy_2026`     |
| Where                          | `./_output/extension_r2_by_week.html`                                                                 |
| Content                        | `sha256:0556879e5f3d167bed16cc63a46120746e311d63dc43076b2874af057ae70ae9` · 40,782 bytes                                                               |
| Built by                       | `doit` in `nick-bahier/p17_koijen_levy_2026`                                 |


**Made from:**

- `nick-bahier/p17_koijen_levy_2026:extension_r2_by_week`: now at `sha256:8913c7388ac4…`





## Chart Specs

| Chart Name             | Overnight and intraday R² through the season                                                   |
|------------------------|------------------------------------------------------------|
| Chart ID               | extension_r2_by_week                                               |
| Tags                   | Extension, Overnight, Intraday                                      |
| HTML Chart             | [HTML](../download_chart/nick-bahier--p17_koijen_levy_2026/extension_r2_by_week.html)    |


## Dataframe Manifest

| Dataframe Name                 | Extension: R² by return leg through the season                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [extension_r2_by_week](../dataframes/nick-bahier--p17_koijen_levy_2026/extension_r2_by_week.md)                                       |
| Sources                        | clean_events, predictions                                          |
| Providers                      | Derived                                        |
| How is data pulled?            | src/extension_by_week.py                                                   |
| Dataframe Path                 | `_data/extension_r2_by_week.parquet`                                                        |


**Linked Charts:**


- [nick-bahier/p17_koijen_levy_2026:chart/extension_r2_by_week](../charts/nick-bahier--p17_koijen_levy_2026.extension_r2_by_week.md)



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
