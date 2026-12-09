# Dataframe: `nick-bahier/p17_koijen_levy_2026:ciq_transcript_events` - Capital IQ earnings calls


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-08T05:52:05+00:00" title="2026-12-08 05:52 UTC">2026-12-08</time></p>
```


Raw pull keeping Capital IQ identifiers (keydevid, companyid). Timestamps are UTC. The earliest creation time across transcript versions is the first time a transcript was usable.


## DataFrame Glimpse

```text
Rows: 36529
Columns: 6
$ keydevid                               <i64> 1958826805, 1959326177, 1958341360, 1957727193, 1957521368
$ companyid                              <i64> 593574192, 639004385, 698296560, 771286, 104432338
$ companyname                            <str> 'Atomos Limited', 'JS Global Lifestyle Company Limited', 'Pentanet Limited', 'China Merchants Bank Co., Ltd.', 'Verbrec Limited'
$ call_utc                 <datetime[ns, UTC]> 2025-09-01 00:00:00+00:00, 2025-09-01 00:00:00+00:00, 2025-09-01 01:00:00+00:00, 2025-09-01 01:30:00+00:00, 2025-09-01 04:00:00+00:00
$ transcript_available_utc <datetime[ns, UTC]> 2025-09-01 05:01:49+00:00, 2025-09-04 23:37:42+00:00, 2025-09-01 01:32:08+00:00, 2025-09-01 04:12:27+00:00, 2025-09-01 05:15:00+00:00
$ n_transcript_versions                  <i64> 2, 2, 2, 2, 2


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `nick-bahier/p17_koijen_levy_2026:ciq_transcript_events`, of pipeline `nick-bahier/p17_koijen_levy_2026`     |
| Where                          | `_data/ciq_transcript_events.parquet`                                                                 |
| Content                        | `sha256:a138480573559fbbb78302ef7da0e5c85d2bd47b04df31b881d47f3fdf2cc57c` · 1,030,818 bytes · 36,529 rows · 6 columns                                                               |
| Built by                       | `doit` in `nick-bahier/p17_koijen_levy_2026`                                 |
| Series                         | 5 columns documented                                             |





## Dataframe Manifest

| Dataframe Name                 | Capital IQ earnings calls                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [ciq_transcript_events](../nick-bahier--p17_koijen_levy_2026/ciq_transcript_events.md)                                       |
| Sources                        | Capital IQ Transcripts (ciq_transcripts.wrds_transcript_detail)                                          |
| Providers                      | WRDS                                        |
| How is data pulled?            | src/pull_ciq_transcripts.py, WRDS SQL query, filtered to event type Earnings Calls                                                   |
| Data available up to (min)     | 2026-11-14 09:30:00                                                             |
| Data available up to (max)     | 2026-11-14 09:30:00                                                             |
| Dataframe Path                 | `_data/ciq_transcript_events.parquet`                                                        |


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

