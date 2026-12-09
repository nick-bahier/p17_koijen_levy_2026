# Dataframe: `nick-bahier/p17_koijen_levy_2026:clean_events` - Clean earnings events


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-08T05:54:06+00:00" title="2026-12-08 05:54 UTC">2026-12-08</time></p>
```


Cleaning only, no analysis. Built by src/clean_events.py; each filter's counts are in clean_events_funnel. Prices and the return legs (close to close, overnight, intraday, VTI-adjusted, 5-day drift) come from src/event_returns.py.


## DataFrame Glimpse

```text
Rows: 5373
Columns: 37
$ event_id                                                <str> '85272_20250831', '69796_20250831', '52090_20250831', '16710_20250831', '91858_20250831'
$ permno                                                  <i64> 85272, 69796, 52090, 16710, 91858
$ gvkey                                                   <str> '065286', '002710', '007146', '031494', '176999'
$ ticker                                                  <str> 'AEHR', 'STZ', 'MKC', 'PENG', 'SAR'
$ ibes_ticker                                             <str> 'AEHR', 'CDG2', 'MCCR', '01MJ', 'GSIC'
$ keydevid                                                <i64> 1962408965, 1958585655, 1960022996, 1960764170, 1962093141
$ companyid                                               <i64> 24413, 258589, 181176, 429150870, 29730115
$ call_time_et                 <datetime[ns, America/New_York]> 2025-10-06 17:00:00-04:00, 2025-10-07 08:00:00-04:00, 2025-10-07 08:00:00-04:00, 2025-10-07 16:30:00-04:00, 2025-10-08 10:00:00-04:00
$ call_utc                                  <datetime[ns, UTC]> 2025-10-06 21:00:00+00:00, 2025-10-07 12:00:00+00:00, 2025-10-07 12:00:00+00:00, 2025-10-07 20:30:00+00:00, 2025-10-08 14:00:00+00:00
$ transcript_available_at_utc               <datetime[ns, UTC]> 2025-10-06 23:15:48+00:00, 2025-10-07 13:03:21+00:00, 2025-10-07 13:17:29+00:00, 2025-10-07 21:32:56+00:00, 2025-10-08 15:36:13+00:00
$ event_date                                     <datetime[ns]> 2025-10-07 00:00:00, 2025-10-07 00:00:00, 2025-10-07 00:00:00, 2025-10-08 00:00:00, 2025-10-08 00:00:00
$ session                                                 <str> 'post_close', 'pre_open', 'pre_open', 'post_close', 'intraday'
$ next_open_et                 <datetime[ns, America/New_York]> 2025-10-07 09:30:00-04:00, 2025-10-07 09:30:00-04:00, 2025-10-07 09:30:00-04:00, 2025-10-08 09:30:00-04:00, 2025-10-09 09:30:00-04:00
$ transcript_lag_hours                                    <f64> 2.263333333333333, 1.0558333333333334, 1.291388888888889, 1.048888888888889, 1.603611111111111
$ transcript_ready_before_open                           <bool> True, True, True, True, True
$ season                                                  <str> '2025Q4', '2025Q4', '2025Q4', '2025Q4', '2025Q4'
$ week                                                    <i64> 1, 1, 1, 1, 1
$ half                                                    <str> 'early', 'early', 'early', 'early', 'early'
$ fpedats                                        <datetime[ns]> 2025-08-31 00:00:00, 2025-08-31 00:00:00, 2025-08-31 00:00:00, 2025-08-31 00:00:00, 2025-08-31 00:00:00
$ anndats_act                                    <datetime[ns]> 2025-10-06 00:00:00, 2025-10-06 00:00:00, 2025-10-07 00:00:00, 2025-10-07 00:00:00, 2025-10-07 00:00:00
$ eps_actual                                              <f64> 0.01, 3.63, 0.85, 0.43, 0.84
$ eps_consensus                                           <f64> 0.0, 3.44, 0.82, 0.38, 0.68
$ coverage                                                <f64> 3.0, 18.0, 10.0, 8.0, 8.0
$ dispersion                                              <f64> 0.04, 0.24, 0.02, 0.04, 0.05
$ price_pre                                               <f64> 31.65, 138.71, 68.29, 27.0, 23.35
$ surprise_pct                                            <f64> 0.0315955766192733, 0.1369764256362194, 0.04393029726167817, 0.18518518518518515, 0.685224839400428
$ ff12                                                    <str> 'BusEq', 'NoDur', 'NoDur', 'BusEq', 'Fin'
$ r_cc                                                    <f64> -0.173776, 0.010309, -0.039098, -0.160185, -0.047109
$ r_on                                                    <f64> -0.19273333843212237, 0.04174147638076198, -0.012300519658640652, -0.1781479669239251, 0.0021415460674156783
$ r_id                                                    <f64> 0.023483365949119372, -0.030173010380622922, -0.0271312083024462, 0.02185669220369535, -0.04914529914529908
$ r_m                                                     <f64> -0.004801, -0.004801, -0.004801, 0.006644, 0.006644
$ r_m_on                                                  <f64> 0.0015393855955343483, 0.0015393855955343483, 0.0015393855955343483, 0.00270006461529193, 0.00270006461529193
$ r_m_id                                                  <f64> -0.0063306402990475075, -0.0063306402990475075, -0.0063306402990475075, 0.003933315179571073, 0.003933315179571073
$ r_abn                                                   <f64> -0.168975, 0.01511, -0.034297, -0.166829, -0.053753
$ r_abn_on                                                <f64> -0.19427272402765672, 0.04020209078522763, -0.013839905254175, -0.180848031539217, -0.000558518547876252
$ r_abn_id                                                <f64> 0.02981400624816688, -0.023842370081575415, -0.02080056800339869, 0.017923377024124276, -0.053078614324870155
$ drift_5d                                                <f64> 0.052059400668333256, 0.01631362583570506, 0.018064568584339247, 0.00923461533194514, 0.006740853522786527


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `nick-bahier/p17_koijen_levy_2026:clean_events`, of pipeline `nick-bahier/p17_koijen_levy_2026`     |
| Where                          | `_data/clean_events.parquet`                                                                 |
| Content                        | `sha256:164d64ad8942f594292344c360c044ea033357eaa1a4e7f481e00473b62ebdf2` · 802,692 bytes · 5,373 rows · 37 columns                                                               |
| Built by                       | `doit` in `nick-bahier/p17_koijen_levy_2026`                                 |
| Series                         | 36 columns documented                                             |





## Dataframe Manifest

| Dataframe Name                 | Clean earnings events                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [clean_events](../nick-bahier--p17_koijen_levy_2026/clean_events.md)                                       |
| Sources                        | ibes_statsum_quarterly, ciq_transcript_events, link_ibes_crsp_link, link_ciq_gvkey, link_ccm_link, crsp_daily, crsp_vti_daily, live_prices, live_vti_daily, compustat_sic                                          |
| Providers                      | WRDS                                        |
| How is data pulled?            | src/clean_events.py, built from the raw pulls above                                                   |
| Data available up to (min)     | 2026-08-14 00:00:00                                                             |
| Data available up to (max)     | 2026-08-14 00:00:00                                                             |
| Dataframe Path                 | `_data/clean_events.parquet`                                                        |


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

