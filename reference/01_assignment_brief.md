# 17. Assessing the Benefits of Optimized Agentic AI Systems for Asset Pricing

Any backtest of a language model is contaminated twice over: “analyses using historical data suffer from look-ahead bias and markets are reflexive, which may erode the patterns the AI system was trained to exploit.” This paper sidesteps both with “a real-time, out-of-sample benchmark” that “measures how well AI systems explain contemporaneous stock returns around earnings announcements using only information available at announcement time.” On the Q4 2025 earnings season the earnings surprise alone explains 5% of the cross-section of announcement returns, off-the-shelf models reach 7% to 11%, and after prompt optimization “the best-optimized systems more than double the explained variation in returns relative to standard benchmarks (R2 rising from 8% to close to 20%).”

The benchmark is a pipeline with a clock in it: an earnings calendar with consensus and actuals, the call transcript as soon as it is published, a one-day market-adjusted return on the trading day the news becomes actionable, and a prediction logged before that return is known. Everything the paper used for Q4 2025 is now historical and on WRDS, so that season can be rebuilt as the replication; the Q3 2026 season, which reports from mid-October to early December, is the update, run live. This is a working paper (June 2026 version), also an NBER working paper, and the authors are opening it as a public competition at explainingmarkets.ai.

## Tasks

1. **Build the Q4 2025 benchmark dataset:** 1,849 announcements across the 12 Fama–French industries and six reporting weeks, with the paper’s event-date rule (calls after 4:00 pm ET map to the next trading day), the market-adjusted one-day abnormal return, the surprise as a percent of price, and Table 1’s summary statistics by week and industry (this is the data-cleaning deliverable)
2. **Replicate Table 2 (full transcripts):** the surprise-only R² of 5.0%, then a cheap model’s predictions alone and jointly with the surprise; the result to reproduce is that the two are complementary, not a number
3. **Replicate Tables 3 and 4 (transcript summaries):** summaries roughly 28 times shorter than the call preserve the signal at a fraction of the cost
4. **Replicate Table 5 (early versus late announcers),** the train and test split that the optimization step depends on
5. **Replicate Table 6 or Table 7 (GEPA or ACE optimization)**—the crux: optimized prompts or context evaluated out of sample on the late weeks
6. **Update:** run the frozen pipeline live through the Q3 2026 earnings season, logging each prediction with a timestamp before the return is realized, and report the same tables; register the system with the competition if it has opened

## Data sources

- Capital IQ transcripts on WRDS (`ciq_transcripts`, which runs through late September 2026) in place of the paper’s real-time feed
- I/B/E/S on WRDS (`tr_ibes`) for consensus and actuals, which the paper’s appendix shows gives results “not significantly different” from its Benzinga feed
- CRSP daily for returns and the market proxy for the historical season, and a free daily price API for the live one, since CRSP lags
- Compustat SIC codes for the Fama–French 12 industries
- An API key for a commercial language model—the paper’s Gemini 2.5 Flash-Lite runs cost “much less than $10 for an entire earnings season”

## Notes

- Language-model output is stochastic and models are retired within a year. The standard is the ordering of systems and the complementarity with the surprise, inside the paper’s 99% bootstrap intervals (Opus 4.5 standalone: 10.9%, interval 8% to 15%), not the point estimates. Log model identifiers, prompts, temperature, and timestamps with every prediction.
- Look-ahead bias is the paper’s whole point. The Q4 2025 results were produced in real time; by the time you rebuild them, current models may have seen those returns. Treat the replication as a test of the pipeline and the live Q3 2026 run as the test of the models.
- Measure how long Capital IQ transcripts take to appear on WRDS before you promise a live pipeline. If the lag is days, the live run needs another transcript source.
- Keep the training and evaluation weeks separate exactly as Table 5 does. Optimizing a prompt on the weeks you evaluate is the look-ahead bias you were hired to avoid.

## Citation

Koijen, Ralph S. J., and Bradford Levy. “Assessing the Benefits of Optimized Agentic AI Systems for Asset Pricing.” Working paper, June 2026. https://ssrn.com/abstract=6474601. Also NBER Working Paper 35431, https://www.nber.org/papers/w35431, and Becker Friedman Institute Working Paper 2026-100

**Paper PDF:** `KoijenLevy2026OptimizedAgenticAISystems.pdf` (June 30, 2026 SSRN version)
