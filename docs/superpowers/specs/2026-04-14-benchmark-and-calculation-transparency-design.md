# Benchmark & Calculation Transparency Enhancements

## Summary

Update the ROI calculator's benchmark sources with verified evidence, fix the FCOTS overtime calculation to use published data instead of an arbitrary constant, update the "How the Calculation Works" section with full transparency including evidence citations, and clean up dead code.

## Goals

1. Replace vague or outdated benchmark sources with verified, peer-reviewed citations
2. Fix the FCOTS overtime calculation to use evidence-based delay data (MetroHealth 2019)
3. Make the "How the Calculation Works" section fully transparent — formulas, assumptions, edge cases, and supporting evidence all visible
4. Honestly label conservative estimates that lack published benchmarks
5. Reconcile frontend/backend inconsistencies (revenue range, block util target)
6. Clean up dead code (`capacity_to_cases_conversion`)

## Non-Goals

- No changes to primary calculation logic (unlocked capacity, cancellation protection formulas stay the same)
- No changes to tier capture rates
- No changes to scenario parameters (2-6pp block util, 15-35% cancellation reduction)
- No changes to product pricing
- No frontend structural overhaul (HowItWorks.jsx extends, doesn't restructure)
- No mention of LeanTaaS or other competitors in any user-facing content

---

## Change 1: Benchmark Source Updates

### File: `benchmarks.py`

Expand all source entries from flat strings to structured objects with name, year, URL, and key finding.

**Cancellation Rate Target** — Replace "OR Manager" (vague, no year, no URL):
```python
CANCELLATION_RATE_TARGET = {
    "value": 0.05,
    "sources": [
        {
            "name": "IISE Six Sigma Study",
            "year": 2022,
            "detail": "National benchmark 7-8%",
            "url": "https://www.iise.org/SHS/Details.aspx?id=18724"
        },
        {
            "name": "Penn Elective Case Cancellation Study",
            "year": 2013,
            "detail": "7.5% general OR cancellation rate, 59.2% preventable",
            "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC3839960/"
        },
        {
            "name": "Academic Center Cancellation Analysis",
            "year": 2023,
            "detail": "12% observed rate across 34,561 cases",
            "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC9914780/"
        }
    ]
}
```

**OR Cost Per Minute** — Add Yale-New Haven 2020:
```python
OR_COST_PER_MINUTE = {
    "low": 36,
    "high": 62,
    "sources": [
        {
            "name": "JAMA Surgery",
            "year": 2018,
            "detail": "California hospital financial data, mean $36-37/min",
            "url": "https://jamanetwork.com/journals/jamasurgery/fullarticle/2673385"
        },
        {
            "name": "Yale-New Haven FCOTS QI Study",
            "year": 2020,
            "detail": "$62/min cited as most widely accepted estimate (range $21-$133)",
            "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC7339335/"
        }
    ]
}
```

**FCOTS Target** — Add MetroHealth baseline data:
```python
FCOTS_TARGET = {
    "value": 0.90,
    "sources": [
        {
            "name": "Plante Moran",
            "year": 2023,
            "detail": "High-performing organizations achieve 90%+",
            "url": "https://www.plantemoran.com/explore-our-thinking/insight/2023/01/first-case-ontime-a-proven-strategy-to-improve-your-or-efficiency"
        },
        {
            "name": "MetroHealth First Case Delay Study",
            "year": 2019,
            "detail": "45% on-time rate at academic center; median 12-min delay per late case; $312K annual idle labor cost",
            "url": "https://www.sciencedirect.com/science/article/abs/pii/S000296101930947X"
        }
    ]
}
```

**Turnover Target** — Add year and URL to existing:
```python
TURNOVER_TARGET_MINUTES = {
    "value": 25,
    "sources": [
        {
            "name": "31-Hospital Benchmark Study",
            "year": 2016,
            "detail": "Best performers average <25 min",
            "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC5256645/"
        },
        {
            "name": "Plante Moran",
            "year": 2019,
            "detail": "High-performers average 20 min or less",
            "url": "https://www.plantemoran.com/explore-our-thinking/insight/2019/10/have-you-compared-your-operating-room-performance-to-industry-benchmarks"
        }
    ]
}
```

**Revenue Per Case** — Update range to $2,000-$6,400:
```python
REVENUE_PER_CASE = {
    "low": 2000,
    "high": 6400,
    "sources": [
        {
            "name": "HST Pathways",
            "year": 2024,
            "detail": "State of the Industry Report - varies by specialty",
            "url": "https://www.hstpathways.com/resources/surgery-center-industry-report/"
        },
        {
            "name": "Becker's ASC",
            "year": 2025,
            "detail": "Orthopedics $6,419; Ophthalmology $1,634",
            "url": "https://www.beckersasc.com/asc-transactions-and-valuation-issues/which-asc-specialty-has-the-highest-case-revenue/"
        }
    ]
}
```

**Prime Time Utilization** and **Block Utilization** — Add years and URLs to existing "Surgical Directions" citation. Add block utilization evidence sources:
```python
BLOCK_UTILIZATION_EVIDENCE = {
    "target": "75-85%",
    "typical_range": "50-65%",
    "sources": [
        {
            "name": "Surgical Directions",
            "year": 2017,
            "detail": "Industry benchmark for Pareto efficiency",
            "url": "https://www.surgicaldirections.com/insights/whitepaper/2017/10/03/whats-the-capacity-of-my-or-how-can-i-maximize-block-utilization/"
        },
        {
            "name": "Impact Advisors",
            "year": 2025,
            "detail": "Primary hour utilization benchmark",
            "url": "https://www.impact-advisors.com/article/surgical-block-utilization/"
        },
        {
            "name": "Lean Six Sigma QI Program",
            "year": 2014,
            "detail": "Block utilization improved from 68% to 74% (+6pp) over 3 years; cases increased 9%",
            "url": "https://www.sciencedirect.com/science/article/abs/pii/S0002961014006461"
        },
        {
            "name": "MedStar Health Block Utilization Tool",
            "year": 2023,
            "detail": "Block utilization improved from 51.5% to 60.2% (+8.7pp) across system hospitals",
            "url": "https://www.medstarhealth.org/innovation-and-research/medstar-institute-for-innovation/business-innovation-lab/inventor-services/available-technologies/or-block-tool"
        }
    ]
}
```

**Prime Time Utilization** — Add year and URL:
```python
PRIME_TIME_UTILIZATION_TARGET = {
    "value": 0.85,
    "sources": [
        {
            "name": "Surgical Directions",
            "year": 2017,
            "detail": "Industry benchmark for prime time utilization",
            "url": "https://www.surgicaldirections.com/insights/whitepaper/2017/10/03/whats-the-capacity-of-my-or-how-can-i-maximize-block-utilization/"
        }
    ]
}
```

Also add FCOTS delay evidence and block utilization evidence to the `ASSUMPTIONS` dict in `benchmarks.py`:
```python
ASSUMPTIONS = {
    "released_block_fill_rate": 0.15,
    "avg_case_duration_hours": 1.5,
    "overtime_capture_rate": 0.10,
    "prime_time_hours_per_or": 8,
    "fcots_median_delay_minutes": 12,  # MetroHealth 2019
}
```

Add `BLOCK_UTILIZATION_EVIDENCE` as a new top-level dict (alongside existing benchmark dicts) and include it in the `BENCHMARKS` dict:
```python
BENCHMARKS = {
    ...existing entries...,
    "block_utilization_evidence": BLOCK_UTILIZATION_EVIDENCE,
}
```

### Impact on existing code

The `BENCHMARKS` dict at the bottom of benchmarks.py currently references these objects. Any code that accesses `BENCHMARKS["cancellation_rate_target"]["source"]` (singular string) will need to be updated to handle `"sources"` (array). This affects:
- `tools/executor.py` — `get_benchmark` tool reads `["source"]`
- `main.py` — `/benchmarks` endpoint returns the dict directly

These references need to be updated to use the new structure.

### File: `frontend/src/data/tooltips.js`

**BENCHMARK_SOURCES.cancellation_rate** — Replace Macario 2006 (20 years old) with verified sources:
```javascript
cancellation_rate: {
    target: "<5% best-in-class (national average 7-12%)",
    sources: [
        { name: "IISE Six Sigma Study", year: 2022, detail: "National benchmark 7-8%", url: "https://www.iise.org/SHS/Details.aspx?id=18724" },
        { name: "Penn Elective Case Cancellation Study", year: 2013, detail: "7.5% general OR; 59.2% preventable", url: "https://pmc.ncbi.nlm.nih.gov/articles/PMC3839960/" },
        { name: "Academic Center Cancellation Analysis", year: 2023, detail: "12% across 34,561 cases at large US academic center", url: "https://pmc.ncbi.nlm.nih.gov/articles/PMC9914780/" }
    ]
}
```

**TOOLTIPS.cancellation_rate_pct** — Update:
```
"Percentage of scheduled cases cancelled. National average: 7-12%. Best-in-class: <5%. Sources: IISE 2022, Penn 2013, Academic Center Analysis 2023."
```

**BENCHMARK_SOURCES.fcots** — Add MetroHealth:
```javascript
{ name: "MetroHealth First Case Delay Study", year: 2019, detail: "45% on-time; median 12-min delay; $312K annual idle labor cost", url: "https://www.sciencedirect.com/science/article/abs/pii/S000296101930947X" }
```

**BENCHMARK_SOURCES.block_utilization** — Add evidence sources:
```javascript
{ name: "Lean Six Sigma QI Program", year: 2014, detail: "+6pp over 3 years (68%→74%); 9% case increase", url: "https://www.sciencedirect.com/science/article/abs/pii/S0002961014006461" },
{ name: "MedStar Health", year: 2023, detail: "+8.7pp improvement (51.5%→60.2%)", url: "https://www.medstarhealth.org/innovation-and-research/medstar-institute-for-innovation/business-innovation-lab/inventor-services/available-technologies/or-block-tool" }
```

### File: `schemas.py`

Update revenue per case validator warning from $2,000-$5,000 to $2,000-$6,400:
```python
@model_validator(mode='after')
def validate_revenue_per_case(self):
    if self.revenue_per_case < 2000 or self.revenue_per_case > 6400:
        import warnings
        warnings.warn(
            f"Revenue per case ${self.revenue_per_case} is outside the typical range "
            f"of $2,000-$6,400 (HST Pathways 2024, Becker's ASC 2025)"
        )
    return self
```

Remove the dead `capacity_to_cases_conversion` field (never used in calculator.py):
```python
# DELETE this line:
capacity_to_cases_conversion: float = Field(default=0.60, ge=0, le=1.0)
```

---

## Change 2: FCOTS Calculator Fix

### File: `calculator.py`

**Replace** (lines 330-331):
```python
# Estimate: each PP of FCOTS improvement saves ~2 min per OR per day
fcots_minutes_saved_per_day = inputs.or_count * fcots_improvement_pp * 2
```

**With:**
```python
# Evidence-based: each first case made on-time saves the median delay time
# Source: MetroHealth 2019 - median 12-min delay per late first case (IQR 6-24 min)
# https://www.sciencedirect.com/science/article/abs/pii/S000296101930947X
FCOTS_MEDIAN_DELAY_MINUTES = 12
annual_first_cases = inputs.or_count * inputs.or_days_per_year
additional_on_time_cases = annual_first_cases * (fcots_improvement_pp / 100)
fcots_minutes_saved_per_year = additional_on_time_cases * FCOTS_MEDIAN_DELAY_MINUTES
```

**Also update** the total minutes calculation (lines 344-347) to account for the FCOTS value now being annual instead of daily:
```python
# Turnover is still calculated per-day, so annualize it separately
turnover_minutes_saved_per_year = turnover_minutes_saved_per_day * inputs.or_days_per_year

total_minutes_saved_per_year = fcots_minutes_saved_per_year + turnover_minutes_saved_per_year
```

The `FCOTS_MEDIAN_DELAY_MINUTES` value comes from `ASSUMPTIONS["fcots_median_delay_minutes"]` in `benchmarks.py` (added in Change 1), keeping all evidence-backed constants in one place.

### Impact

For default inputs (10 ORs, 250 days, realistic 2pp, $50/min, 10% OT × 40% tier):
- Old: 10,000 min/year → $20,000 FCOTS overtime savings
- New: 600 min/year → $1,200 FCOTS overtime savings

This reduces stated FCOTS savings significantly, but the old number was inflated by an arbitrary assumption. FCOTS is a secondary driver — the primary value (unlocked capacity, cancellation protection) is unaffected.

---

## Change 3: Fill Rate Rationale Update

### No formula change — keep 15%

Update comments and explanations to cite evidence context:

**In `benchmarks.py`** — update the fill rate comment block:
```python
# Fill rate of 15% reflects that unlocked block time faces scheduling friction,
# slot constraints, surgeon availability, and demand variability.
#
# Evidence context: A peer-reviewed Lean Six Sigma QI program (American Journal
# of Surgery, 2014) achieving +6pp block utilization reported a 9% case volume
# increase across a comprehensive improvement program. Back-calculating with
# partial attribution to block utilization implies fill rates of 14-28%.
# Our 15% sits at the low end — deliberately conservative for an analytics-only
# product without scheduling optimization capabilities.
```

**In `tools/executor.py`** — update the `explain_assumption("released_block_fill_rate")` response to include this evidence framing.

**In `tooltips.js`** — update the key assumptions table rationale for Released Block Fill Rate.

---

## Change 4: CALCULATION_EXPLANATION Overhaul

### File: `frontend/src/data/tooltips.js`

Complete rewrite of the `CALCULATION_EXPLANATION` object. New structure:

#### 1. `overview`
Updated to frame the evidence-based approach. Mention conservative assumptions and sourced benchmarks.

#### 2. `primary_drivers` — Same 2 cards, each gets:
- `explanation` — updated to reflect actual calculator behavior
- `formula` — accurate formula including edge case factors (utilization gap discount for unlocked capacity)
- `evidence` — array of `{study, year, finding, url}`:
  - **Unlocked Capacity**: Lean Six Sigma 2014 (+6pp, 9% cases), MedStar 2023 (+8.7pp)
  - **Cancellation Protection**: Penn 2013 (59.2% preventable), Academic Center 2023 (12% rate)

#### 3. `secondary_drivers` — Same 2 cards with evidence:
- **Overtime Savings**: MetroHealth 2019 ($312K idle + $79K OT), Yale-New Haven 2020 ($4,023/week)
- **Reporting**: No new evidence (keep existing rationale)
- Update FCOTS formula description to reflect the new evidence-based calculation

#### 4. `tier_additional_value` — NEW section
Two driver cards for OR-Dashboard/Day-of-Boards add-on value:
- **Data Accuracy**: 0.5 hrs/OR/week × $50/hr × 80% capture. Explanation of what automated timestamp capture replaces.
- **Compliance Documentation**: $15/case default × 75% capture. Active Time Out value breakdown ($5 time savings + $10 risk mitigation).

#### 5. `edge_case_handling` — NEW section
List of scaling rules, framed as "transparency about when we reduce projections":
- **Utilization Gap Discount**: When OR utilization is high but block utilization is low (>10pp gap with OR util ≥70%), fill rate is discounted 30-70%. Facility is already backfilling effectively; value shifts from "add cases" to "governance and fairness."
- **Diminishing Returns at High Block Utilization**: Above 75%, improvements reduced by 50%. Hard cap at 85% (access issues above this level).
- **Near-Target FCOTS Scaling**: Within 5pp of 90% target → 75% reduction. Within 10pp → 50% reduction. At target → 0%.
- **Near-Target Turnover Scaling**: Same structure as FCOTS, relative to 25-min benchmark.
- **Cancellation Rate Extremes**: Below 4% → 50% scaling (very little room). Above 15% → 70% scaling (systemic issues need more than analytics).

#### 6. `key_assumptions` — Expanded table with evidence column

| Assumption | Value | Rationale | Evidence |
|-----------|-------|-----------|----------|
| Released Block Fill Rate | 15% | Low end of plausible range for analytics-only product | Published QI programs imply 14-28% fill rates (Lean Six Sigma 2014) |
| FCOTS Delay per Late Case | 12 min | Median delay duration | MetroHealth 2019: median 12 min (IQR 6-24), 3,604 cases |
| Overtime Capture Rate | 10% | Most time savings don't reduce paid overtime | Conservative estimate — no published benchmark |
| Reporting Capture Rate | 50% | Won't eliminate all manual work | Conservative estimate |
| Benefit Retention (Years 2+) | 80% | Data-driven governance sustains most gains | Conservative estimate — no published benchmark |
| Avg Case Duration | 1.5 hours | Blended across specialties | Conservative estimate |
| Cancellation Floor | 2% | Best-in-class minimum | Penn 2013: <5% best-in-class |
| Block Util Ceiling | 85% | Access issues above this level | Industry consensus (Surgical Directions 2017) |
| FCOTS Target | 90% | Best-in-class performance | Plante Moran 2023 |
| Turnover Target | 25 min | Best performers | 31-Hospital Study 2016, Plante Moran 2019 |

#### 7. `scenario_methodology` — NEW section
- Table of scenario parameters (block util pp, cancellation %, FCOTS pp, turnover min, timeline)
- Evidence context: published studies show +6-15pp FCOTS improvements and +6-9pp block utilization improvements — our scenarios assume far less, deliberately conservative
- Explains the multiplicative cancellation model (reduce BY X% of current rate, not TO a fixed rate)
- References: Yale-New Haven 2020 (+15pp FCOTS), Lean Six Sigma 2014 (+6pp block util)

#### 8. `tier_capture_rates` — Existing section, unchanged

#### 9. `what_this_tool_does` / `what_drives_results` — Existing sections, minor wording updates for consistency

### File: `frontend/src/components/HowItWorks.jsx`

Extend to render new data:
- **Evidence blocks on driver cards**: Under each formula, render the `evidence` array as a small list of "(Study Name, Year): key finding"
- **New "Tier-Specific Additional Value" section**: Render `tier_additional_value` as driver cards (same pattern as primary/secondary)
- **New "Edge Case Handling" section**: Render `edge_case_handling` as a list of rules with name, trigger condition, and effect
- **New "Scenario Methodology" section**: Render `scenario_methodology` as a table with evidence context paragraph
- **Updated assumptions table**: Add "Evidence" column

No structural overhaul — same collapsible pattern, same CSS classes, just more sections.

---

## Change 5: Chat Agent Evidence Updates

### File: `tools/executor.py`

Update `explain_assumption` tool responses to include verified evidence:

- `released_block_fill_rate` — Add: "Published QI programs achieving +6-9pp block util improvements report case volume increases implying fill rates of 14-28%. Our 15% sits at the low end for an analytics-only product."
- `overtime_capture_rate` — Honest: "Conservative estimate. No published benchmark exists for this specific conversion factor. MetroHealth 2019 data shows $79K nursing OT out of $390K total delay costs (~20%), but our 10% accounts for the gap between time saved and actual OT reduction."
- `cancellation_impact` — Add Penn study (59.2% preventable: inadequate prep 29.4%, scheduling 20.2%) and 2023 analysis (12% at large academic center)
- `fcots_impact` — Add MetroHealth ($312K idle labor + $79K OT) and Yale-New Haven (+15pp improvement, $4,023/week savings)
- `block_utilization_impact` — Add Lean Six Sigma (+6pp over 3 years) and MedStar (+8.7pp)
- `utilization_gap_discount` — Note this is custom logic without published methodology

Update `get_benchmark` tool to handle the new `"sources"` array format instead of the old `"source"` string.

---

## Files Changed

| File | Type of Change |
|------|---------------|
| `benchmarks.py` | Source citations expanded, FCOTS_DELAY_MINUTES added, fill rate comment updated |
| `calculator.py` | FCOTS formula replaced with evidence-based model |
| `schemas.py` | Revenue validator updated to $6,400, dead `capacity_to_cases_conversion` removed |
| `frontend/src/data/tooltips.js` | BENCHMARK_SOURCES updated, CALCULATION_EXPLANATION overhauled |
| `frontend/src/components/HowItWorks.jsx` | Extended to render evidence, edge cases, tier value, scenarios |
| `tools/executor.py` | explain_assumption and get_benchmark updated with evidence |

## Files NOT Changed

| File | Why |
|------|-----|
| `calculator.py` (primary formulas) | Unlocked capacity, cancellation, reporting formulas unchanged |
| `calculator.py` (tier capture rates) | All capture rates unchanged |
| `calculator.py` (edge case scaling) | All scaling functions unchanged |
| `ExportView.jsx` | Export views have their own assumptions display, not in scope |
| `agents/chat_agent.py` | System prompt unchanged |
| `agents/pitch_agent.py` | Pitch generation unchanged |
| `main.py` | API endpoints unchanged (benchmarks endpoint returns updated dict automatically) |

## Testing

After implementation, verify with these scenarios:
- **Default inputs**: Confirm FCOTS overtime savings decreased (old model was inflated)
- **High FCOTS (88%)**: Confirm near-target scaling still works with new formula
- **Low FCOTS (45%)**: Confirm large improvements calculate correctly
- **Revenue at $6,000**: Confirm no validator warning (was incorrectly warning before)
- **Revenue at $7,000**: Confirm validator warning fires
- **1 OR facility**: Edge case — verify FCOTS formula works with 1 first case/day
- **Chat agent**: Test `explain_assumption("released_block_fill_rate")` returns evidence-enriched response
- **Chat agent**: Test `get_benchmark("cancellation")` returns new source array format without error
