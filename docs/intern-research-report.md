# Intern Research Report: What We Used, What We Didn't, and Why

**Date:** 2026-04-15
**Context:** Review of intern research documents for benchmark enhancements to the LiveData Insights ROI Calculator.

**Source documents reviewed:**
- `docs/New Evidence Table for ROI Calculator Copy - Sheet1.csv`
- `docs/Estimating Financial Impact of OR Perioperative Workflow Improvements.md`
- `docs/Estimating the Financial Impact of OR Perioperative Workflow Improvements in Rural Hospitals.md`

**Verification methodology:** Each cited URL was fetched and the intern's claims were independently verified against the actual source content. Sources that failed verification, were misapplied, or were non-representative for our use case were rejected.

---

## USED — Verified and Incorporated

The following sources passed verification and were incorporated into the calculator, tooltips, benchmark sources, and chat agent responses.

| Source | What We Took | Where It Went |
|--------|-------------|---------------|
| **Penn Elective Case Cancellation Study (2013)** — [PMC3839960](https://pmc.ncbi.nlm.nih.gov/articles/PMC3839960/) | 7.5% general OR rate, 59.2% preventable (inadequate prep 29.4%, scheduling 20.2%) | `benchmarks.py`, `tooltips.js`, `tools/executor.py` |
| **Academic Center Cancellation Analysis (2023)** — [PMC9914780](https://pmc.ncbi.nlm.nih.gov/articles/PMC9914780/) | 12% observed rate across 34,561 cases at a large US academic center | `benchmarks.py`, `tooltips.js`, `tools/executor.py` |
| **MetroHealth First Case Delay Study (2019)** — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S000296101930947X) | Median 12-min delay per late case; $312K idle labor + $79K nursing overtime annually | **FCOTS calculator formula** (replaces arbitrary constant), `benchmarks.py`, `tooltips.js` |
| **Yale-New Haven FCOTS QI Study (2020)** — [PMC7339335](https://pmc.ncbi.nlm.nih.gov/articles/PMC7339335/) | +15pp FCOTS improvement (62%→77%), $4,023/week savings, $62/min OR cost as most widely accepted estimate | FCOTS evidence in `tooltips.js`/`executor.py`, OR cost source |
| **Lean Six Sigma QI Program (2014)** — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0002961014006461) | +6pp block utilization (68%→74%), 9% case volume increase over 3 years | Block utilization evidence, fill rate rationale (14-28% implied range) |
| **MedStar Health Block Utilization Tool (2023)** — [MedStar Innovation](https://www.medstarhealth.org/innovation-and-research/medstar-institute-for-innovation/business-innovation-lab/inventor-services/available-technologies/or-block-tool) | +8.7pp improvement (51.5%→60.2%) across system hospitals | Block utilization evidence in `tooltips.js`/`executor.py` |
| **Turnover benchmark (2024 military hospital study)** | 25-minute target confirmed as current benchmark | Validates existing turnover target |

---

## NOT USED — and Why

The following sources were rejected after verification. Each is documented with the specific reason so the decision is defensible and the intern can understand what to look for next time.

### Geographic or Population Mismatch

| Source | Intern's Claim | Why Rejected |
|--------|---------------|-------------|
| **Global systematic review (2020)** — 18% cancellation rate | "Global prevalence of case cancellation" | Driven by developing countries (40% in low-income settings, 34% in Sub-Saharan Africa). Same review puts US rates at 2-10%. Using 18% for a US-focused tool would be misleading. |
| **India orthopedic center (2025)** — 6.2% cancellation, 42% FCOTS, 32 min turnover | Baseline metrics from block room study | Different healthcare system — Indian tertiary center, not comparable to US hospital settings. |

### Scope Too Narrow

| Source | Intern's Claim | Why Rejected |
|--------|---------------|-------------|
| **UPMC East study (2025)** — 10.4% cancellation | Single surgeon cancellation rate | Too narrow — single orthopedic shoulder surgeon at single surgery center. Not a general OR benchmark. |

### Wrong Metric (Most Consequential Category)

| Source | Intern's Claim | Why Rejected |
|--------|---------------|-------------|
| **ASC average revenue $2,531** (2024 ASC Data PDF) | "Average case revenue" | **Methodologically flawed** — unweighted average of 9 specialties, missing high-volume low-revenue categories (gastroenterology, pain management). Also measures ASC revenue, not hospital OR revenue. |
| **NASHP hospital dataset (2025)** — $19,092 avg / $14,172 median net patient revenue per adjusted discharge | "Revenue per case" | **Completely different metric** — measures entire hospital admission (room, board, drugs, imaging, recovery), not per-surgical-case revenue. Using this would overstate the value of filling one OR block slot by 3-5x. |
| **Revenue per inpatient admission $15,000** (MD Clarity, undated) | Average inpatient revenue | Measures admission revenue, not surgical case revenue. Also has no publication date. |

### Weak Evidence or Source Quality

| Source | Intern's Claim | Why Rejected |
|--------|---------------|-------------|
| **"83.3% national FCOTS target"** (Morel & Gonzaga Gomez, 2021) | Called it a "national target" | Not a widely recognized national standard — appears only in this one paper. Extensive search found no independent corroboration. Our existing 90% (Plante Moran) is better supported by industry consensus. |
| **TeamSTEPPS 6-min turnover reduction** (2024) | Turnover improvement data | Low evidence level — DNP scholarly project, not peer-reviewed journal. Also ambiguous: intern's rural hospital doc says "6.4 min/day" which is fundamentally different from "6 min per case." |

### Cannot Verify / Cannot Cite

| Source | Intern's Claim | Why Rejected |
|--------|---------------|-------------|
| **Vizient $38.21-$43.40/min** (2022) | OR cost per minute | Cannot verify — proprietary members-only Vizient report, no public URL. Cannot cite what cannot be independently verified. |
| **LeanTaaS/Dignity Health 56% block utilization** (2024) | "Industry benchmark" | Mischaracterized — the 56% was a maintenance metric during a challenging period (likely COVID-impacted), not an industry benchmark. Also: LeanTaaS is a competitor and should not be cited in our calculator. |

### Over-Extrapolation

| Source | Intern's Claim | Why Rejected |
|--------|---------------|-------------|
| **Rural hospital extrapolations** (various, in rural hospital doc) | $748K savings per CAH, $1B nationally | Intern explicitly acknowledged these are rough estimates with multiple caveats. Based on applying large-hospital data (academic center $1,200/case savings) to rural settings with fundamentally different economics (median 1-3% margins, 624 cases/year). Not ready for customer-facing use. |

---

## Things to Watch For Next Time

A few small things surfaced during verification that are worth noting for future research work — nothing major, just helpful things to double-check:

- **Penn cancellation preventability** — The "49.6% addressable" figure came from adding two sub-categories (29.4% inadequate prep + 20.2% scheduling). The paper itself reports **59.2% preventable** as its own classification. When a paper already has a category that covers what you need, it's usually cleaner to use that directly rather than combining sub-categories.

- **Yale-New Haven FCOTS result** — The study was cited as "62%-75%" but they actually **achieved 77%**, exceeding their 75% target. When citing study outcomes, the achieved result is the more compelling number.

- **Revenue per discharge ≠ revenue per case** — This is the big one to watch. Hospital discharge revenue ($14K-$19K) covers an entire admission (inpatient days, diagnostics, medications, recovery), while surgical case revenue ($2K-$5K) is just the surgical encounter. They look like similar metrics but measure very different things.

- **Global benchmarks for US-focused tools** — The 18% global cancellation figure is accurate globally, but the same paper notes US rates are 2-10%. Good instinct to find a comprehensive source; next time we'd want to pull the US-specific subset.

---

## Notes for Future Research

This was a solid foundation to build on. A few observations for next time:

**What worked really well:**
- The evidence table format (source, year, setting, key finding) made verification easy and should become our standard template.
- The rural hospital doc openly flagged where extrapolations got rough — that transparency is exactly what we want.
- Pulling multiple sources per benchmark gave us triangulation and credibility.

**A few things to keep in mind:**
- When citing QI study results, the achieved outcome is usually more useful than the proposed target.
- "Per case" vs "per discharge" vs "per admission" are the trickiest to keep straight — worth calling out the metric type explicitly in the evidence table.
- For customer-facing content, we need a public URL we can link to, so proprietary reports (e.g., Vizient members-only) are hard to use even when the data is solid.
- US general-hospital data is usually the best fit for our tool. Specialty-specific, single-provider, or international sources can still be useful context, but we'd want to note the setting limitation.
- Worth a quick check for competitor-sourced data (LeanTaaS, etc.) — we can usually find equivalent data from a neutral source.

---

## Summary

Of the intern's ~20 distinct source citations:

- **7 were verified and incorporated** — providing peer-reviewed evidence for cancellation rates, FCOTS delays, block utilization improvements, and the FCOTS calculator formula replacement
- **13 were rejected** — primarily due to wrong metric, scope mismatch, weak evidence, inability to verify, or geographic mismatch
- **5 factual errors were caught** — specific misrepresentations of what the source papers actually said

The intern's work provided the foundation for significantly improving our benchmark credibility. The primary value came from the cancellation evidence (Penn 2013, Academic Center 2023) and the MetroHealth 2019 FCOTS delay data, which enabled us to replace an arbitrary calculator constant with evidence-based published data.
