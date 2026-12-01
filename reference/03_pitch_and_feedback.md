# P17 extension pitch

**FINM 32800 consultation, November 17, 2026**

Koijen and Levy (2026), *Assessing the Benefits of Optimized Agentic AI Systems for Asset Pricing*

Ujan Banerjee, Apollinaire Abi, Nicolas Bahier, Marco Sukhatme • repository `p17_koijen_levy_2026`

---

## 1. What does the paper claim?

A language model that reads the earnings call, with its prompt optimized on earlier calls, explains 17 percent of the cross-section of earnings-day returns out of sample (Table 7, interval 12 to 24 percent), against 5 percent for the earnings surprise and about 8 percent for the best earlier work.

## 2. What does the paper not do that someone would want?

It scores every system on the close-to-close return, and most calls happen outside trading hours, before the open or after the close, and thus a large part of that move happens overnight, before anyone who read the transcript could trade. The authors say they set out to explain prices rather than to trade them. The paper therefore does not tell us how much of the model’s edge survives to the next open, which is the part an investor can actually use.

## 3. What will we build?

We split each announcement return into its overnight and intraday legs using CRSP open prices,

$$
1 + r^{cc}_{i,t} = \left(1 + r^{on}_{i,t}\right)\left(1 + r^{id}_{i,t}\right), \qquad
r^{on}_{i,t} = \frac{P^{open}_{i,t}}{P^{close}_{i,t-1}} - 1, \qquad
r^{id}_{i,t} = \frac{P^{close}_{i,t}}{P^{open}_{i,t}} - 1,
$$

and rerun Tables 2, 5 and 6 or 7 on each leg, plus the drift over the following five days. Calls made during trading hours are reported separately, since for them the open comes before the news. The update already runs our pipeline live on Q3 2026, and the extension adds a page to our ChartBook site that tracks the overnight and intraday R² through the season as returns come in.

## 4. Who would clone it, and what would they do with it?

A quantitative researcher at a fund deciding whether an LLM transcript signal is worth paying for, who needs the part of the R² that can be traded rather than the headline number. Also teams entering the authors’ explainingmarkets.ai competition, who can use our frozen, timestamped pipeline to score their own prompts on both legs.

## 5. How will we know it worked?

The replication keeps the paper’s ordering of systems and the complementarity with the surprise inside its 99 percent bootstrap intervals, with tolerances fixed before we see results. A test checks that every live prediction is timestamped before the open of its event day. The overnight and intraday R² are each reported with a bootstrap interval. Either answer is useful, since a large intraday R² means the model sees something the market misses at the open, and a small one means the market has priced the call by then.

## Revisions after consultation feedback

The professor asked us to keep the proposal above and make two changes.

**1. Add a classical sentiment baseline and compare it with the paper.** We score each earnings call transcript with a classical, dictionary-based sentiment measure, the Loughran–McDonald (2011) finance word lists. Tone is defined as (positive − negative) / (positive + negative), computed on the full call and separately on the prepared remarks and the Q&A. This measure sits alongside the earnings surprise and the language model as a third system in Tables 2, 5 and 6 or 7. For each one we report the R² alone, jointly with the surprise, and jointly with the language-model prediction. Each is scored on the close-to-close, overnight and intraday returns, with the same 99 percent bootstrap intervals. The question is how much of the paper's LLM edge a classical text measure already captures, and whether that share survives to the next open. If any sentiment weights are fitted, they are fitted on the early weeks only, keeping the Table 5 split.

**2. Skip the Opus model and use the older models.** We drop Claude Opus 4.5 from the replication and the live run. All language-model results use the older, cheaper models the paper reports, starting with Gemini 2.5 Flash-Lite. The comparison with the paper therefore runs against its results for those same models, not against the Opus 4.5 headline (10.9 percent standalone, interval 8 to 15 percent). The success criterion in section 5 applies to the systems we actually run.

## What our data validation will check

- The event count matches Table 1, that is, 1,849 in total, 850 in week 5, and 361, 319 and 300 in Business Equipment, Health and Finance.
- I/B/E/S actual EPS reconciles with Compustat EPS.
- The overnight and intraday returns compound to the close-to-close return within a fixed tolerance.
- Every event day has a CRSP open price, and our CRSP returns match the live price source on the days they overlap.
- We also measure and report how long each transcript takes to reach WRDS.
