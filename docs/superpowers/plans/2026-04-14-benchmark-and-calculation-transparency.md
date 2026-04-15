# Benchmark & Calculation Transparency Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Update the ROI calculator with verified evidence-based benchmarks, fix the FCOTS calculation to use published data, and overhaul the "How the Calculation Works" section for full transparency.

**Architecture:** Backend-first approach — update benchmarks.py (source of truth), then calculator.py (FCOTS fix), then schemas.py (cleanup), then tools/executor.py (chat agent), then frontend data/components. Each task produces a working commit.

**Tech Stack:** Python (FastAPI backend), React (Vite frontend), no new dependencies.

**Spec:** `docs/superpowers/specs/2026-04-14-benchmark-and-calculation-transparency-design.md`

---

### Task 1: Update benchmarks.py — Expand source citations

**Files:**
- Modify: `benchmarks.py:1-113`

- [ ] **Step 1: Update OR_COST_PER_MINUTE with structured sources**

Replace lines 7-11:
```python
OR_COST_PER_MINUTE = {
    "low": 36,
    "high": 62,
    "source": "JAMA Surgery 2018"
}
```

With:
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

- [ ] **Step 2: Update PRIME_TIME_UTILIZATION_TARGET**

Replace lines 14-17:
```python
PRIME_TIME_UTILIZATION_TARGET = {
    "value": 0.85,
    "source": "Surgical Directions"
}
```

With:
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

- [ ] **Step 3: Update FCOTS_TARGET**

Replace lines 20-23:
```python
FCOTS_TARGET = {
    "value": 0.90,
    "source": "Plante Moran"
}
```

With:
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

- [ ] **Step 4: Update TURNOVER_TARGET_MINUTES**

Replace lines 26-29:
```python
TURNOVER_TARGET_MINUTES = {
    "value": 25,
    "source": "31-hospital benchmark study"
}
```

With:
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

- [ ] **Step 5: Update CANCELLATION_RATE_TARGET — replace "OR Manager"**

Replace lines 32-35:
```python
CANCELLATION_RATE_TARGET = {
    "value": 0.05,
    "source": "OR Manager"
}
```

With:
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

- [ ] **Step 6: Update REVENUE_PER_CASE — expand range to $6,400**

Replace lines 38-42:
```python
REVENUE_PER_CASE = {
    "low": 2000,
    "high": 5000,
    "source": "HST Pathways 2024"
}
```

With:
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

- [ ] **Step 7: Add BLOCK_UTILIZATION_EVIDENCE and update ASSUMPTIONS**

Add after REVENUE_PER_CASE (around line 42), before the SCENARIOS block:
```python
# Block utilization evidence from published QI programs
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

- [ ] **Step 8: Update fill rate comment block and add fcots_median_delay_minutes to ASSUMPTIONS**

Replace the fill rate comment block (lines 85-90) and ASSUMPTIONS dict (lines 91-96):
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

ASSUMPTIONS = {
    "released_block_fill_rate": 0.15,       # Low end of 14-28% implied range (Lean Six Sigma 2014)
    "avg_case_duration_hours": 1.5,         # for calculating cases from unlocked hours
    "overtime_capture_rate": 0.10,          # Very conservative - most time savings don't reduce actual OT
    "prime_time_hours_per_or": 8,           # standard prime time hours
    "fcots_median_delay_minutes": 12,       # MetroHealth 2019: median delay per late first case (IQR 6-24 min)
}
```

- [ ] **Step 9: Add BLOCK_UTILIZATION_EVIDENCE to BENCHMARKS dict**

Update the BENCHMARKS dict at the bottom of the file. Replace:
```python
BENCHMARKS = {
    "or_cost_per_minute": OR_COST_PER_MINUTE,
    "prime_time_utilization_target": PRIME_TIME_UTILIZATION_TARGET,
    "fcots_target": FCOTS_TARGET,
    "turnover_target_minutes": TURNOVER_TARGET_MINUTES,
    "cancellation_rate_target": CANCELLATION_RATE_TARGET,
    "revenue_per_case": REVENUE_PER_CASE,
    "scenarios": SCENARIOS,
    "assumptions": ASSUMPTIONS,
    "insights_cost_per_or_per_year": INSIGHTS_COST_PER_OR_PER_YEAR,
}
```

With:
```python
BENCHMARKS = {
    "or_cost_per_minute": OR_COST_PER_MINUTE,
    "prime_time_utilization_target": PRIME_TIME_UTILIZATION_TARGET,
    "fcots_target": FCOTS_TARGET,
    "turnover_target_minutes": TURNOVER_TARGET_MINUTES,
    "cancellation_rate_target": CANCELLATION_RATE_TARGET,
    "revenue_per_case": REVENUE_PER_CASE,
    "block_utilization_evidence": BLOCK_UTILIZATION_EVIDENCE,
    "scenarios": SCENARIOS,
    "assumptions": ASSUMPTIONS,
    "insights_cost_per_or_per_year": INSIGHTS_COST_PER_OR_PER_YEAR,
}
```

- [ ] **Step 10: Commit**

```bash
git add benchmarks.py
git commit -m "feat: expand benchmark sources with verified peer-reviewed citations

Replace vague 'OR Manager' cancellation source with Penn 2013, IISE 2022,
and Academic Center 2023. Add URLs and years to all benchmarks. Expand
revenue range to $2,000-$6,400. Add block utilization evidence from
Lean Six Sigma and MedStar studies. Add fcots_median_delay_minutes
to ASSUMPTIONS for evidence-based FCOTS calculation."
```

---

### Task 2: Fix FCOTS calculator formula

**Files:**
- Modify: `calculator.py:319-354`

- [ ] **Step 1: Replace the FCOTS minutes calculation**

In `calculator.py`, replace lines 330-331:
```python
    # Estimate: each PP of FCOTS improvement saves ~2 min per OR per day
    fcots_minutes_saved_per_day = inputs.or_count * fcots_improvement_pp * 2
```

With:
```python
    # Evidence-based: each first case made on-time saves the median delay time
    # Source: MetroHealth 2019 - median 12-min delay per late first case (IQR 6-24 min)
    # https://www.sciencedirect.com/science/article/abs/pii/S000296101930947X
    annual_first_cases = inputs.or_count * inputs.or_days_per_year
    additional_on_time_cases = annual_first_cases * (fcots_improvement_pp / 100)
    fcots_minutes_saved_per_year = additional_on_time_cases * assumptions["fcots_median_delay_minutes"]
```

- [ ] **Step 2: Update the total minutes calculation**

Replace lines 343-347:
```python
    # Total time savings (but only a fraction actually reduces paid overtime)
    total_minutes_saved_per_year = (
        (fcots_minutes_saved_per_day + turnover_minutes_saved_per_day)
        * inputs.or_days_per_year
    )
```

With:
```python
    # Turnover is calculated per-day, so annualize it separately
    turnover_minutes_saved_per_year = turnover_minutes_saved_per_day * inputs.or_days_per_year

    # Total time savings (but only a fraction actually reduces paid overtime)
    total_minutes_saved_per_year = fcots_minutes_saved_per_year + turnover_minutes_saved_per_year
```

- [ ] **Step 3: Verify the change works with default inputs**

Run:
```bash
cd /Users/ceaton/insights-roi-generator
python -c "
from schemas import ROIInput
from calculator import calculate_roi

inputs = ROIInput(
    or_count=10, annual_cases=10000,
    or_cost_per_minute=50, revenue_per_case=2500,
    block_utilization_pct=55, prime_time_utilization_pct=65,
    fcots_pct=70, median_turnover_minutes=35,
    cancellation_rate_pct=8
)
result = calculate_roi(inputs)
r = result.scenarios['realistic']
print(f'Annual benefit: \${r.annual_benefit:,.0f}')
print(f'Overtime savings: \${r.breakdown.overtime_savings:,.0f}')
print(f'Net benefit: \${r.net_benefit:,.0f}')
print(f'ROI: {r.roi_percent}%')
"
```

Expected: Overtime savings significantly lower than before (was ~$20K for FCOTS portion, now ~$1.2K). Total annual benefit and ROI should still be positive, driven by unlocked capacity and cancellation protection.

- [ ] **Step 4: Verify edge case — high FCOTS (88%)**

Run:
```bash
python -c "
from schemas import ROIInput
from calculator import calculate_roi

inputs = ROIInput(
    or_count=10, annual_cases=10000,
    or_cost_per_minute=50, revenue_per_case=2500,
    block_utilization_pct=55, prime_time_utilization_pct=65,
    fcots_pct=88, median_turnover_minutes=35,
    cancellation_rate_pct=8
)
result = calculate_roi(inputs)
r = result.scenarios['realistic']
print(f'FCOTS improvement applied: {r.assumptions.fcots_improvement_pp_applied}pp')
print(f'Overtime savings: \${r.breakdown.overtime_savings:,.0f}')
"
```

Expected: FCOTS improvement scaled down (near 90% target), overtime savings very small.

- [ ] **Step 5: Verify edge case — 1 OR facility**

Run:
```bash
python -c "
from schemas import ROIInput
from calculator import calculate_roi

inputs = ROIInput(
    or_count=1, annual_cases=1000,
    or_cost_per_minute=50, revenue_per_case=2500,
    block_utilization_pct=55, prime_time_utilization_pct=65,
    fcots_pct=70, median_turnover_minutes=35,
    cancellation_rate_pct=8
)
result = calculate_roi(inputs)
r = result.scenarios['realistic']
print(f'Annual benefit: \${r.annual_benefit:,.0f}')
print(f'Overtime savings: \${r.breakdown.overtime_savings:,.0f}')
print(f'ROI: {r.roi_percent}%')
"
```

Expected: Numbers proportionally smaller but no errors. 1 OR × 250 days × 0.02 improvement × 12 min = 60 min/year FCOTS savings.

- [ ] **Step 6: Commit**

```bash
git add calculator.py
git commit -m "fix: replace arbitrary FCOTS formula with evidence-based calculation

Old model used a made-up '2 min per pp per OR per day' constant.
New model uses MetroHealth 2019 published data: median 12-min delay
per late first case (IQR 6-24 min, 3,604 cases analyzed).

Formula: additional_on_time_cases × 12 min median delay
This reduces stated FCOTS overtime savings but is evidence-based."
```

---

### Task 3: Clean up schemas.py

**Files:**
- Modify: `schemas.py:54-55,99-108`

- [ ] **Step 1: Remove dead capacity_to_cases_conversion field**

In `schemas.py`, delete line 55:
```python
    capacity_to_cases_conversion: float = Field(default=0.60, ge=0, le=1.0)
```

- [ ] **Step 2: Update revenue per case validator**

Replace lines 99-108:
```python
    @field_validator("revenue_per_case")
    @classmethod
    def warn_revenue_outside_benchmark(cls, v: float) -> float:
        if v < 2000 or v > 5000:
            warnings.warn(
                f"revenue_per_case={v} is outside typical range ($2,000-5,000, HST Pathways 2024). "
                "Verify this value is correct for your facility.",
                UserWarning
            )
        return v
```

With:
```python
    @field_validator("revenue_per_case")
    @classmethod
    def warn_revenue_outside_benchmark(cls, v: float) -> float:
        if v < 2000 or v > 6400:
            warnings.warn(
                f"revenue_per_case={v} is outside typical range ($2,000-$6,400, HST Pathways 2024, Becker's ASC 2025). "
                "Verify this value is correct for your facility.",
                UserWarning
            )
        return v
```

- [ ] **Step 3: Verify no code references capacity_to_cases_conversion**

Run:
```bash
grep -r "capacity_to_cases_conversion" /Users/ceaton/insights-roi-generator --include="*.py" --include="*.jsx" --include="*.js"
```

Expected: Only the schemas.py line (which we just deleted). If anything else references it, update those too.

- [ ] **Step 4: Verify revenue validator works**

Run:
```bash
python -c "
import warnings
warnings.simplefilter('always')
from schemas import ROIInput

# Should NOT warn
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter('always')
    ROIInput(or_count=10, or_cost_per_minute=50, revenue_per_case=6000,
             block_utilization_pct=55, prime_time_utilization_pct=65,
             fcots_pct=70, median_turnover_minutes=35, cancellation_rate_pct=8)
    print(f'Revenue \$6,000 warnings: {len(w)}')  # Expect 0

# Should warn
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter('always')
    ROIInput(or_count=10, or_cost_per_minute=50, revenue_per_case=7000,
             block_utilization_pct=55, prime_time_utilization_pct=65,
             fcots_pct=70, median_turnover_minutes=35, cancellation_rate_pct=8)
    print(f'Revenue \$7,000 warnings: {len(w)}')  # Expect 1
"
```

- [ ] **Step 5: Commit**

```bash
git add schemas.py
git commit -m "fix: update revenue validator to $6,400 and remove dead field

Revenue range updated from $2,000-$5,000 to $2,000-$6,400 per
Becker's ASC 2025 data. Removed unused capacity_to_cases_conversion
field that was never referenced in calculator.py."
```

---

### Task 4: Update tools/executor.py — get_benchmark and explain_assumption

**Files:**
- Modify: `tools/executor.py:195-326`

- [ ] **Step 1: Update get_benchmark to use new sources array format**

In `tools/executor.py`, replace the `_get_benchmark` function's benchmarks_map (around lines 195-238). For each entry that previously accessed `["source"]`, update to format from `["sources"]` array. Replace the entire benchmarks_map:

```python
    benchmarks_map = {
        "or_cost": {
            "metric": "OR Cost per Minute",
            "low": BENCHMARKS["or_cost_per_minute"]["low"],
            "high": BENCHMARKS["or_cost_per_minute"]["high"],
            "sources": BENCHMARKS["or_cost_per_minute"]["sources"],
            "interpretation": "Lower values are typical for community hospitals; higher values for academic medical centers with complex cases."
        },
        "revenue_per_case": {
            "metric": "Revenue per Case",
            "low": BENCHMARKS["revenue_per_case"]["low"],
            "high": BENCHMARKS["revenue_per_case"]["high"],
            "sources": BENCHMARKS["revenue_per_case"]["sources"],
            "interpretation": "Varies significantly by specialty ($1,634 ophthalmology to $6,419 orthopedics) and payer mix."
        },
        "block_utilization": {
            "metric": "Block Utilization",
            "target": "75-85%",
            "typical_range": "50-65%",
            "sources": BENCHMARKS["block_utilization_evidence"]["sources"],
            "interpretation": "Below 70% indicates significant opportunity. Above 85% may cause access issues. Published QI programs show +6-9pp improvements are achievable."
        },
        "prime_time_utilization": {
            "metric": "Prime Time Utilization",
            "target": f"{int(BENCHMARKS['prime_time_utilization_target']['value']*100)}%",
            "sources": BENCHMARKS["prime_time_utilization_target"]["sources"],
            "interpretation": "Measures actual surgical time vs available prime time. Best-in-class achieve 85%+."
        },
        "fcots": {
            "metric": "First Case On-Time Start",
            "target": f"{int(BENCHMARKS['fcots_target']['value']*100)}%",
            "sources": BENCHMARKS["fcots_target"]["sources"],
            "interpretation": "Late first cases create cascading delays. MetroHealth 2019 found 55% of first cases delayed with median 12-min delay, costing $312K/year in idle labor."
        },
        "turnover_time": {
            "metric": "Median Turnover Time",
            "target": f"{BENCHMARKS['turnover_target_minutes']['value']} minutes",
            "sources": BENCHMARKS["turnover_target_minutes"]["sources"],
            "interpretation": "Time from wheels out to wheels in. 25-30 min is achievable for most case types."
        },
        "cancellation_rate": {
            "metric": "Same-Day Cancellation Rate",
            "target": f"<{int(BENCHMARKS['cancellation_rate_target']['value']*100)}% best-in-class (national average 7-12%)",
            "sources": BENCHMARKS["cancellation_rate_target"]["sources"],
            "interpretation": "Penn 2013 found 59.2% of cancellations are preventable. Each cancellation wastes OR time and loses revenue."
        },
    }
```

- [ ] **Step 2: Update explain_assumption — released_block_fill_rate**

Replace the `"released_block_fill_rate"` entry in the explanations dict:
```python
        "released_block_fill_rate": {
            "assumption": "Released Block Fill Rate",
            "value": f"{int(ASSUMPTIONS['released_block_fill_rate']*100)}%",
            "explanation": "When block utilization improves, not all 'unlocked' time gets filled with new cases. Only 15% of freed capacity typically converts to actual new cases due to scheduling friction, slot size constraints, surgeon availability, and demand variability.",
            "evidence": "A peer-reviewed Lean Six Sigma QI program (American Journal of Surgery, 2014) achieving +6pp block utilization improvement reported a 9% case volume increase. Back-calculating with partial attribution to block utilization implies fill rates of 14-28%. Our 15% sits at the low end — deliberately conservative for an analytics-only product without scheduling optimization capabilities.",
            "why_conservative": "Many ROI calculators assume 50-100% of freed time becomes revenue. Our 15% rate reflects real-world operational constraints and sits at the low end of published evidence."
        },
```

- [ ] **Step 3: Update explain_assumption — overtime_capture_rate**

Replace the `"overtime_capture_rate"` entry:
```python
        "overtime_capture_rate": {
            "assumption": "Overtime Capture Rate",
            "value": f"{int(ASSUMPTIONS['overtime_capture_rate']*100)}%",
            "explanation": "Time saved from FCOTS and turnover improvements rarely translates to actual overtime reduction. Most time savings just mean finishing earlier within the scheduled block, not eliminating paid overtime. Only about 10% of saved minutes actually reduce OT costs.",
            "evidence": "No published benchmark exists for this specific conversion factor. MetroHealth 2019 data shows $79K nursing overtime out of $390K total delay costs (~20%), but our 10% accounts for the gap between time saved and actual OT labor cost reduction.",
            "why_conservative": "Conservative estimate — no published benchmark. Reality check: days ending earlier within scheduled time isn't the same as reducing overtime labor costs."
        },
```

- [ ] **Step 4: Update explain_assumption — cancellation_impact**

Replace the `"cancellation_impact"` entry:
```python
        "cancellation_impact": {
            "assumption": "Cancellation Reduction",
            "explanation": "Cancellation reduction is the SECONDARY driver. Analytics reveal patterns in preventable cancellations. Once visible, processes can be improved. Each avoided cancellation protects scheduled revenue.",
            "mechanism": "Pattern visibility -> Root cause analysis -> Process improvement -> Fewer cancellations",
            "evidence": "Penn 2013 (4,261 elective cases) found 7.5% general OR cancellation rate with 59.2% preventable — primarily inadequate preoperative preparation (29.4%) and scheduling issues (20.2%). A 2023 analysis of 34,561 cases at a large US academic center found a 12% cancellation rate. National benchmark is 7-8% (IISE 2022).",
            "preventability": "59.2% of cancellations are preventable (Penn 2013). Our Insights tier captures 45% of cancellation value (shows patterns), while Day-of Boards captures 95% through PreOp Board readiness checks — aligning with the preventable fraction."
        },
```

- [ ] **Step 5: Update explain_assumption — fcots_impact**

Replace the `"fcots_impact"` entry:
```python
        "fcots_impact": {
            "assumption": "FCOTS Improvement",
            "explanation": "First Case On-Time Start improvements contribute to overtime savings, not direct revenue. Late starts cascade through the day, but fixing them primarily helps finish on time rather than adding cases.",
            "impact_type": "Secondary - overtime savings only",
            "evidence": "MetroHealth 2019 found 55% of 3,604 first cases were delayed with median 12-min delay (IQR 6-24 min), resulting in $312K annual idle labor and $79K nursing overtime. Yale-New Haven 2020 achieved +15pp FCOTS improvement (62% to 77%), saving $4,023/week ($209K/year). Our calculator uses the 12-min median delay figure to estimate time savings per additional on-time case."
        },
```

- [ ] **Step 6: Update explain_assumption — block_utilization_impact**

Replace the `"block_utilization_impact"` entry:
```python
        "block_utilization_impact": {
            "assumption": "Block Utilization as Primary Driver",
            "explanation": "Block utilization improvement is the PRIMARY value driver because retrospective analytics enable governance conversations. When leaders can see exactly which blocks are underutilized, they can have data-driven conversations about block reallocation. This unlocks capacity without adding ORs. IMPORTANT: If OR utilization is already high but block utilization is low, this indicates the facility is already good at backfilling unused block time with add-on cases. In this scenario, the ROI from unlocking MORE capacity is discounted because the facility can't absorb much more volume - they're already filling available time.",
            "mechanism": "Visibility -> Governance -> Block reallocation -> Unlocked capacity -> New cases",
            "edge_case": "High OR util + Low block util = ROI discount applied (already backfilling well)",
            "evidence": "A Lean Six Sigma QI program (American Journal of Surgery, 2014) improved block utilization from 68% to 74% (+6pp) over 3 years with 9% case volume increase. MedStar Health improved from 51.5% to 60.2% (+8.7pp) across their system using a block utilization analytics tool. Our scenarios assume 2-6pp improvement — deliberately conservative compared to published results."
        },
```

- [ ] **Step 7: Update explain_assumption — utilization_gap_discount**

Add evidence note to existing entry. Replace:
```python
            "example": "A facility with 55% block util but 80% OR util is already filling ~25 percentage points of time through add-ons. Improving block util to 60% won't add 5% more cases - that time is already being used. The value is in WHO gets to use that time (block governance) not WHETHER it gets used."
```

With:
```python
            "example": "A facility with 55% block util but 80% OR util is already filling ~25 percentage points of time through add-ons. Improving block util to 60% won't add 5% more cases - that time is already being used. The value is in WHO gets to use that time (block governance) not WHETHER it gets used.",
            "evidence": "This is custom scaling logic without published methodology. The discount range (30-70%) is a conservative heuristic designed to prevent over-promising for facilities that are already effectively backfilling."
```

- [ ] **Step 8: Verify executor imports still work**

Run:
```bash
python -c "
from tools.executor import execute_tool

# Test get_benchmark with new format
result = execute_tool('get_benchmark', {'metric': 'cancellation_rate'}, {})
print('Cancellation benchmark:', result.get('target', 'N/A'))
print('Sources:', len(result.get('sources', [])))

# Test explain_assumption
result = execute_tool('explain_assumption', {'assumption': 'released_block_fill_rate'}, {})
print('Fill rate explanation has evidence:', 'evidence' in result)
"
```

Expected: Cancellation benchmark returns target with 3 sources. Fill rate explanation includes evidence field.

- [ ] **Step 9: Commit**

```bash
git add tools/executor.py
git commit -m "feat: update chat agent tools with evidence-based responses

get_benchmark now returns structured sources arrays instead of
single source strings. explain_assumption responses enriched with
peer-reviewed evidence for fill rate, cancellation impact, FCOTS
impact, and block utilization. Honest labeling where no published
benchmark exists."
```

---

### Task 5: Update frontend tooltips and benchmark sources

**Files:**
- Modify: `frontend/src/data/tooltips.js:1-106`

- [ ] **Step 1: Update TOOLTIPS.cancellation_rate_pct**

Replace line 5:
```javascript
  cancellation_rate_pct: "Percentage of scheduled cases cancelled. Industry benchmark: <5%. Source: OR Manager, IISE.",
```

With:
```javascript
  cancellation_rate_pct: "Percentage of scheduled cases cancelled. National average: 7-12%. Best-in-class: <5%. Sources: IISE 2022, Penn 2013, Academic Center Analysis 2023.",
```

- [ ] **Step 2: Update BENCHMARK_SOURCES.cancellation_rate**

Replace lines 91-96:
```javascript
  cancellation_rate: {
    target: "<5%",
    sources: [
      { name: "IISE Six Sigma Study", year: 2022, detail: "National benchmark 7-8%", url: "https://www.iise.org/SHS/Details.aspx?id=18724" },
      { name: "Macario/Anesthesiology", year: 2006, detail: "<5% best-in-class, 5-10% average", url: "https://enhancehc.com/wp-content/uploads/2018/12/OR-Efficiency-and-Throughput-Presentation.pdf" }
    ]
  },
```

With:
```javascript
  cancellation_rate: {
    target: "<5% best-in-class (national average 7-12%)",
    sources: [
      { name: "IISE Six Sigma Study", year: 2022, detail: "National benchmark 7-8%", url: "https://www.iise.org/SHS/Details.aspx?id=18724" },
      { name: "Penn Elective Case Cancellation Study", year: 2013, detail: "7.5% general OR; 59.2% preventable", url: "https://pmc.ncbi.nlm.nih.gov/articles/PMC3839960/" },
      { name: "Academic Center Cancellation Analysis", year: 2023, detail: "12% across 34,561 cases at large US academic center", url: "https://pmc.ncbi.nlm.nih.gov/articles/PMC9914780/" }
    ]
  },
```

- [ ] **Step 3: Add MetroHealth to BENCHMARK_SOURCES.fcots**

Add after the existing OR Benchmark Collaborative entry (line 82):
```javascript
      { name: "MetroHealth First Case Delay Study", year: 2019, detail: "45% on-time; median 12-min delay per late case; $312K annual idle labor cost", url: "https://www.sciencedirect.com/science/article/abs/pii/S000296101930947X" }
```

- [ ] **Step 4: Add evidence sources to BENCHMARK_SOURCES.block_utilization**

Add after the existing Impact Advisors entry (line 74):
```javascript
      { name: "Lean Six Sigma QI Program", year: 2014, detail: "+6pp over 3 years (68%→74%); 9% case increase", url: "https://www.sciencedirect.com/science/article/abs/pii/S0002961014006461" },
      { name: "MedStar Health", year: 2023, detail: "+8.7pp improvement (51.5%→60.2%)", url: "https://www.medstarhealth.org/innovation-and-research/medstar-institute-for-innovation/business-innovation-lab/inventor-services/available-technologies/or-block-tool" }
```

- [ ] **Step 5: Commit**

```bash
cd /Users/ceaton/insights-roi-generator
git add frontend/src/data/tooltips.js
git commit -m "feat: update frontend benchmark sources with verified evidence

Replace Macario 2006 cancellation source with Penn 2013 and Academic
Center 2023. Add MetroHealth FCOTS delay data. Add Lean Six Sigma
and MedStar block utilization evidence."
```

---

### Task 6: Overhaul CALCULATION_EXPLANATION in tooltips.js

**Files:**
- Modify: `frontend/src/data/tooltips.js:107-191`

- [ ] **Step 1: Replace the entire CALCULATION_EXPLANATION object**

Replace everything from line 107 (`export const CALCULATION_EXPLANATION = {`) through line 191 (`};`) with the new expanded version:

```javascript
export const CALCULATION_EXPLANATION = {
  overview: "This calculator estimates ROI using conservative, evidence-based assumptions. Primary value comes from block utilization governance and cancellation reduction. All improvement assumptions are deliberately conservative — published studies show significantly larger gains are achievable. Where no published benchmark exists, we label the assumption honestly.",

  primary_drivers: [
    {
      name: "Unlocked Capacity Revenue",
      explanation: "When block utilization improves through better governance (surgeon scorecards, block committee decisions), previously unused time becomes available. We apply a conservative 15% fill rate — only a small fraction of unlocked time actually converts to new cases due to scheduling friction, demand constraints, and slot size limitations. If your facility already has high OR utilization but low block utilization, we apply an additional discount (the facility is already backfilling effectively).",
      formula: "Hours Unlocked × 15% Fill Rate × Utilization Gap Discount ÷ 1.5 hr/case × Revenue per Case",
      evidence: [
        { study: "Lean Six Sigma QI Program", year: 2014, finding: "Block utilization improved +6pp (68%→74%) over 3 years with 9% case volume increase", url: "https://www.sciencedirect.com/science/article/abs/pii/S0002961014006461" },
        { study: "MedStar Health", year: 2023, finding: "Block utilization improved +8.7pp (51.5%→60.2%) across system hospitals", url: "https://www.medstarhealth.org/innovation-and-research/medstar-institute-for-innovation/business-innovation-lab/inventor-services/available-technologies/or-block-tool" }
      ]
    },
    {
      name: "Cancellation Protection",
      explanation: "Retrospective analytics reveal cancellation patterns (causes, timing, services). This enables process improvements that prevent cancellations. We reduce BY a percentage of your current rate (e.g., 25% reduction of an 8% rate = 6%), with a 2% floor representing best-in-class. Insights captures 45% of potential value (shows patterns but can't prevent same-day cancellations). Day-of Boards captures 95% through PreOp Board readiness checks.",
      formula: "Cancellations Avoided × Revenue per Case × Tier Capture Rate",
      evidence: [
        { study: "Penn Elective Case Cancellation Study", year: 2013, finding: "7.5% general OR cancellation rate; 59.2% preventable (inadequate prep 29.4%, scheduling 20.2%)", url: "https://pmc.ncbi.nlm.nih.gov/articles/PMC3839960/" },
        { study: "Academic Center Cancellation Analysis", year: 2023, finding: "12% cancellation rate across 34,561 cases at a large US academic center", url: "https://pmc.ncbi.nlm.nih.gov/articles/PMC9914780/" }
      ]
    }
  ],

  secondary_drivers: [
    {
      name: "Overtime Savings (FCOTS + Turnover)",
      explanation: "FCOTS and turnover improvements help the day finish closer to on-time. Each additional first case starting on time saves approximately 12 minutes of delay (MetroHealth 2019 published median). Turnover reductions save time between cases. However, only 10% of total time saved translates to actual overtime cost reduction — most savings just mean finishing earlier within the scheduled block. Additionally, Insights captures only 40% of this value (enables accountability but limited real-time impact).",
      formula: "(Additional On-Time Cases × 12 min + Turnover Savings) × OR Cost/Min × 10% OT Capture × Tier Capture Rate",
      evidence: [
        { study: "MetroHealth First Case Delay Study", year: 2019, finding: "55% of 3,604 first cases delayed; median 12-min delay; $312K annual idle labor + $79K nursing overtime", url: "https://www.sciencedirect.com/science/article/abs/pii/S000296101930947X" },
        { study: "Yale-New Haven FCOTS QI Study", year: 2020, finding: "+15pp FCOTS improvement (62%→77%); $4,023/week savings ($209K/year)", url: "https://pmc.ncbi.nlm.nih.gov/articles/PMC7339335/" }
      ]
    },
    {
      name: "Reporting Cost Savings",
      explanation: "Insights automates data collection and report generation, reducing the time staff spend on manual reporting. We assume 50% of reporting hours are captured (some manual work will always remain). This value is fully captured by Insights.",
      formula: "Weekly Reporting Hours × 52 weeks × Hourly Cost × 50%",
      evidence: []
    }
  ],

  tier_additional_value: [
    {
      name: "Data Accuracy (OR-Dashboard)",
      explanation: "The OR-Dashboard's nurse clicker captures surgical timestamps directly, replacing manual data entry from EHR systems. This saves approximately 0.5 hours per OR per week of staff time spent on data reconciliation and manual timestamp entry.",
      formula: "OR Count × 0.5 hrs/week × 52 weeks × $50/hr × 80% capture rate"
    },
    {
      name: "Compliance Documentation (OR-Dashboard)",
      explanation: "Active Time Out ensures surgical safety checklist compliance with real-time documentation. Value combines two benefits: time savings from automated compliance logging (~$5/case) and risk mitigation from improved checklist compliance (~$10/case). The default $15/case is adjustable based on your facility's documentation burden.",
      formula: "Annual Cases × $15/case × 75% capture rate"
    }
  ],

  edge_case_handling: {
    title: "When We Reduce Projections",
    description: "The calculator automatically scales down projections when your current metrics indicate less room for improvement. This prevents over-promising.",
    rules: [
      {
        name: "Utilization Gap Discount",
        trigger: "OR utilization is 15+ points higher than block utilization (e.g., 80% OR util vs 55% block util)",
        effect: "Fill rate discounted by 30-70%. Value shifts from 'add cases' to 'governance and fair allocation'.",
        rationale: "Your facility is already effectively backfilling unused block time with add-on cases. Improving block utilization won't generate as much new case revenue — the ORs are already being used, just not by block owners."
      },
      {
        name: "Diminishing Returns at High Block Utilization",
        trigger: "Current block utilization above 75%",
        effect: "Improvement reduced by 50%. Hard cap at 85% (access issues above this level).",
        rationale: "As utilization approaches the ceiling, each additional percentage point is harder to achieve and risks creating scheduling bottlenecks."
      },
      {
        name: "Near-Target FCOTS Scaling",
        trigger: "Current FCOTS within 10pp of 90% target",
        effect: "Within 10pp: improvement reduced 50%. Within 5pp: reduced 75%. At 90%+: no improvement projected.",
        rationale: "Facilities already near best-in-class have less room and less need for improvement."
      },
      {
        name: "Near-Target Turnover Scaling",
        trigger: "Current turnover within 10 min of 25-min benchmark",
        effect: "Same scaling as FCOTS — reduced proportionally as you approach the target.",
        rationale: "Same logic as FCOTS — diminishing returns near best-in-class performance."
      },
      {
        name: "Cancellation Rate Extremes",
        trigger: "Current rate below 4% or above 15%",
        effect: "Below 4%: improvement scaled by 50% (very little room). Above 15%: scaled by 70% (systemic issues need more than analytics).",
        rationale: "Very low rates have minimal room for improvement. Very high rates indicate deep systemic issues that analytics alone won't fully resolve."
      }
    ]
  },

  key_assumptions: [
    { name: "Released Block Fill Rate", value: "15%", rationale: "Low end of plausible range for analytics-only product", evidence: "Published QI programs imply 14-28% fill rates (Lean Six Sigma, American Journal of Surgery 2014)" },
    { name: "FCOTS Delay per Late Case", value: "12 min", rationale: "Median delay duration used in overtime calculation", evidence: "MetroHealth 2019: median 12 min (IQR 6-24 min), 3,604 first cases" },
    { name: "Overtime Capture Rate", value: "10%", rationale: "Most time savings don't reduce paid overtime", evidence: "Conservative estimate — no published benchmark" },
    { name: "Reporting Capture Rate", value: "50%", rationale: "Won't eliminate all manual reporting work", evidence: "Conservative estimate" },
    { name: "Benefit Retention (Years 2+)", value: "80%", rationale: "Data-driven governance sustains most gains", evidence: "Conservative estimate — no published benchmark" },
    { name: "Avg Case Duration", value: "1.5 hours", rationale: "Blended average across surgical specialties", evidence: "Conservative estimate" },
    { name: "Cancellation Floor", value: "2%", rationale: "Best-in-class minimum cancellation rate", evidence: "Penn 2013: <5% best-in-class" },
    { name: "Block Util Ceiling", value: "85%", rationale: "Access issues above this level", evidence: "Industry consensus (Surgical Directions 2017)" },
    { name: "FCOTS Target", value: "90%", rationale: "Best-in-class performance benchmark", evidence: "Plante Moran 2023" },
    { name: "Turnover Target", value: "25 min", rationale: "Best performers benchmark", evidence: "31-Hospital Study 2016, Plante Moran 2019" }
  ],

  scenario_methodology: {
    title: "Scenario Assumptions",
    description: "Each scenario represents a different level of organizational adoption. All improvement assumptions are deliberately conservative — published studies demonstrate significantly larger gains.",
    scenarios: [
      { name: "Conservative", block_util: "2pp", cancellation: "15%", fcots: "1pp", turnover: "1 min", timeline: "12 months", adoption: "Minimal adoption, limited governance engagement" },
      { name: "Realistic", block_util: "4pp", cancellation: "25%", fcots: "2pp", turnover: "2 min", timeline: "9 months", adoption: "Active governance meetings with regular scorecard reviews" },
      { name: "Optimistic", block_util: "6pp", cancellation: "35%", fcots: "4pp", turnover: "3 min", timeline: "6 months", adoption: "Strong executive sponsorship, surgeon engagement" }
    ],
    evidence_context: "Published studies show significantly larger improvements: +6-9pp block utilization (Lean Six Sigma 2014, MedStar 2023), +10.7-15pp FCOTS (Morel & Gonzaga Gomez 2021, Yale-New Haven 2020). Our scenarios assume far less — our optimistic scenario (6pp block util) is at the low end of what published QI programs have achieved.",
    cancellation_model: "Cancellation reduction uses a multiplicative model: we reduce BY a percentage of your current rate, not TO a fixed rate. For example, 25% reduction of an 8% rate yields 6% (not 8% - 25% = -17%). A floor of 2% prevents projecting below best-in-class."
  },

  tier_capture_rates: {
    title: "Why Value Differs by Product Tier",
    description: "Each product tier captures different percentages of potential value based on its capabilities:",
    tiers: [
      {
        name: "Insights Only",
        description: "Retrospective analytics & governance dashboards",
        rates: [
          { driver: "Block Utilization", rate: "100%", reason: "Governance-driven via surgeon scorecards" },
          { driver: "Cancellation Reduction", rate: "45%", reason: "Shows patterns, can't prevent same-day" },
          { driver: "FCOTS Improvement", rate: "40%", reason: "Enables accountability, limited real-time" },
          { driver: "Turnover Reduction", rate: "40%", reason: "In-room problem, analytics alone limited" },
          { driver: "Reporting Automation", rate: "100%", reason: "Full automation value" },
        ]
      },
      {
        name: "Insights + OR-Dashboard",
        description: "Adds in-room displays, nurse clicker, Active Time Out",
        rates: [
          { driver: "Block Utilization", rate: "100%", reason: "Same governance value" },
          { driver: "Cancellation Reduction", rate: "45%", reason: "In-room only, doesn't prevent cancellations" },
          { driver: "FCOTS Improvement", rate: "50%", reason: "In-room display helps team alignment" },
          { driver: "Turnover Reduction", rate: "50%", reason: "In-room visibility helps some" },
          { driver: "Data Accuracy", rate: "100%", reason: "Nurse clicker captures timestamps directly" },
          { driver: "Surgical Safety", rate: "100%", reason: "Active Time Out ensures checklist compliance" },
        ]
      },
      {
        name: "Insights + OR-Dashboard + Day-of Boards",
        description: "Adds PreOp, Schedule, PACU boards for perioperative coordination",
        rates: [
          { driver: "Block Utilization", rate: "100%", reason: "Same governance value" },
          { driver: "Cancellation Reduction", rate: "95%", reason: "PreOp Board catches missing prerequisites" },
          { driver: "FCOTS Improvement", rate: "90%", reason: "PreOp Board ensures patients arrive ready" },
          { driver: "Turnover Reduction", rate: "85%", reason: "Schedule Board shows real-time status" },
          { driver: "Data Accuracy", rate: "100%", reason: "Same as OR-Dashboard" },
          { driver: "Surgical Safety", rate: "100%", reason: "Same as OR-Dashboard" },
        ]
      }
    ]
  },

  what_this_tool_does: "LiveData Insights provides retrospective analytics with nightly data loads. It shows patterns and trends that enable governance conversations — surgeon scorecards, block committee decisions, cancellation root cause analysis. The tool does not intervene in real-time or automate scheduling. OR-Dashboard and Day-of Boards add real-time capabilities that capture more value.",

  what_drives_results: "Results require active engagement: regular scorecard reviews, block committee meetings, surgeon conversations backed by data. Improvements typically take 6-12 months as behavior change takes time. Published QI programs with strong organizational commitment achieve results at or above our optimistic scenario."
};
```

- [ ] **Step 2: Commit**

```bash
cd /Users/ceaton/insights-roi-generator
git add frontend/src/data/tooltips.js
git commit -m "feat: overhaul CALCULATION_EXPLANATION with evidence and new sections

Add evidence citations to all value drivers. Add new sections:
tier-specific additional value (data accuracy, compliance docs),
edge case handling transparency, scenario methodology with evidence
context. Expanded key assumptions table with evidence column.
Honestly labeled conservative estimates that lack published benchmarks."
```

---

### Task 7: Update HowItWorks.jsx to render new content

**Files:**
- Modify: `frontend/src/components/HowItWorks.jsx:1-121`

- [ ] **Step 1: Rewrite HowItWorks.jsx to render all new sections**

Replace the entire file:

```jsx
import { useState } from 'react'
import { CALCULATION_EXPLANATION } from '../data/tooltips'

function HowItWorks() {
  const [isExpanded, setIsExpanded] = useState(false)

  return (
    <div className="collapsible-section">
      <button
        className="collapsible-header"
        onClick={() => setIsExpanded(!isExpanded)}
      >
        <span>How the Calculation Works</span>
        <span className="collapse-icon">{isExpanded ? '−' : '+'}</span>
      </button>

      {isExpanded && (
        <div className="collapsible-content">
          <div className="explanation-section">
            <h3>Overview</h3>
            <p>{CALCULATION_EXPLANATION.overview}</p>
          </div>

          <div className="explanation-section">
            <h3>Primary Value Drivers</h3>
            {CALCULATION_EXPLANATION.primary_drivers.map((driver, index) => (
              <div key={index} className="driver-card">
                <h4>{driver.name}</h4>
                <p>{driver.explanation}</p>
                <div className="formula">
                  <strong>Formula:</strong> {driver.formula}
                </div>
                {driver.evidence && driver.evidence.length > 0 && (
                  <div className="evidence-block">
                    <strong>Supporting Evidence:</strong>
                    <ul>
                      {driver.evidence.map((e, i) => (
                        <li key={i}>
                          <a href={e.url} target="_blank" rel="noopener noreferrer">
                            {e.study} ({e.year})
                          </a>: {e.finding}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            ))}
          </div>

          <div className="explanation-section">
            <h3>Secondary Value Drivers</h3>
            {CALCULATION_EXPLANATION.secondary_drivers.map((driver, index) => (
              <div key={index} className="driver-card">
                <h4>{driver.name}</h4>
                <p>{driver.explanation}</p>
                <div className="formula">
                  <strong>Formula:</strong> {driver.formula}
                </div>
                {driver.evidence && driver.evidence.length > 0 && (
                  <div className="evidence-block">
                    <strong>Supporting Evidence:</strong>
                    <ul>
                      {driver.evidence.map((e, i) => (
                        <li key={i}>
                          <a href={e.url} target="_blank" rel="noopener noreferrer">
                            {e.study} ({e.year})
                          </a>: {e.finding}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            ))}
          </div>

          {/* Tier-Specific Additional Value */}
          {CALCULATION_EXPLANATION.tier_additional_value && (
            <div className="explanation-section">
              <h3>Tier-Specific Additional Value</h3>
              {CALCULATION_EXPLANATION.tier_additional_value.map((driver, index) => (
                <div key={index} className="driver-card">
                  <h4>{driver.name}</h4>
                  <p>{driver.explanation}</p>
                  <div className="formula">
                    <strong>Formula:</strong> {driver.formula}
                  </div>
                </div>
              ))}
            </div>
          )}

          {/* Edge Case Handling */}
          {CALCULATION_EXPLANATION.edge_case_handling && (
            <div className="explanation-section">
              <h3>{CALCULATION_EXPLANATION.edge_case_handling.title}</h3>
              <p>{CALCULATION_EXPLANATION.edge_case_handling.description}</p>
              <div className="edge-cases-list">
                {CALCULATION_EXPLANATION.edge_case_handling.rules.map((rule, index) => (
                  <div key={index} className="edge-case-card">
                    <h4>{rule.name}</h4>
                    <p><strong>When:</strong> {rule.trigger}</p>
                    <p><strong>Effect:</strong> {rule.effect}</p>
                    <p className="edge-case-rationale">{rule.rationale}</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          <div className="explanation-section">
            <h3>Key Assumptions</h3>
            <table className="assumptions-table">
              <thead>
                <tr>
                  <th>Assumption</th>
                  <th>Value</th>
                  <th>Rationale</th>
                  <th>Evidence</th>
                </tr>
              </thead>
              <tbody>
                {CALCULATION_EXPLANATION.key_assumptions.map((assumption, index) => (
                  <tr key={index}>
                    <td>{assumption.name}</td>
                    <td><strong>{assumption.value}</strong></td>
                    <td>{assumption.rationale}</td>
                    <td className="evidence-cell">{assumption.evidence}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Scenario Methodology */}
          {CALCULATION_EXPLANATION.scenario_methodology && (
            <div className="explanation-section">
              <h3>{CALCULATION_EXPLANATION.scenario_methodology.title}</h3>
              <p>{CALCULATION_EXPLANATION.scenario_methodology.description}</p>
              <table className="assumptions-table">
                <thead>
                  <tr>
                    <th>Scenario</th>
                    <th>Block Util</th>
                    <th>Cancellation</th>
                    <th>FCOTS</th>
                    <th>Turnover</th>
                    <th>Timeline</th>
                  </tr>
                </thead>
                <tbody>
                  {CALCULATION_EXPLANATION.scenario_methodology.scenarios.map((s, index) => (
                    <tr key={index}>
                      <td><strong>{s.name}</strong><br/><small>{s.adoption}</small></td>
                      <td>{s.block_util}</td>
                      <td>{s.cancellation}</td>
                      <td>{s.fcots}</td>
                      <td>{s.turnover}</td>
                      <td>{s.timeline}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
              <p className="evidence-context">{CALCULATION_EXPLANATION.scenario_methodology.evidence_context}</p>
              <p><strong>Cancellation model:</strong> {CALCULATION_EXPLANATION.scenario_methodology.cancellation_model}</p>
            </div>
          )}

          {/* Why Value Differs by Product Tier */}
          <div className="explanation-section">
            <h3>{CALCULATION_EXPLANATION.tier_capture_rates.title}</h3>
            <p>{CALCULATION_EXPLANATION.tier_capture_rates.description}</p>

            <div className="tier-capture-rates">
              {CALCULATION_EXPLANATION.tier_capture_rates.tiers.map((tier, tierIndex) => (
                <div key={tierIndex} className="tier-capture-card">
                  <h4>{tier.name}</h4>
                  <p className="tier-description">{tier.description}</p>
                  <table className="capture-rates-table">
                    <thead>
                      <tr>
                        <th>Value Driver</th>
                        <th>Capture Rate</th>
                        <th>Why</th>
                      </tr>
                    </thead>
                    <tbody>
                      {tier.rates.map((rate, rateIndex) => (
                        <tr key={rateIndex}>
                          <td>{rate.driver}</td>
                          <td><strong>{rate.rate}</strong></td>
                          <td>{rate.reason}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              ))}
            </div>
          </div>

          <div className="explanation-section">
            <h3>What This Tool Does</h3>
            <p>{CALCULATION_EXPLANATION.what_this_tool_does}</p>
          </div>

          <div className="explanation-section">
            <h3>What Drives Results</h3>
            <p>{CALCULATION_EXPLANATION.what_drives_results}</p>
          </div>
        </div>
      )}
    </div>
  )
}

export default HowItWorks
```

- [ ] **Step 2: Verify frontend builds**

Run:
```bash
cd /Users/ceaton/insights-roi-generator/frontend && npm run build
```

Expected: Build succeeds with no errors.

- [ ] **Step 3: Commit**

```bash
cd /Users/ceaton/insights-roi-generator
git add frontend/src/components/HowItWorks.jsx
git commit -m "feat: extend HowItWorks to render evidence, edge cases, and scenarios

Add rendering for evidence blocks on driver cards, tier-specific
additional value section, edge case handling rules, scenario
methodology table, and evidence column in assumptions table."
```

---

### Task 8: Add CSS for new sections

**Files:**
- Modify: `frontend/src/App.css` (find the existing `.collapsible-section` / `.driver-card` styles)

- [ ] **Step 1: Find existing styles location**

Run:
```bash
grep -n "driver-card\|evidence\|edge-case\|collapsible" /Users/ceaton/insights-roi-generator/frontend/src/App.css | head -20
```

- [ ] **Step 2: Add styles for new elements**

Add after the existing `.driver-card` styles:

```css
/* Evidence blocks on driver cards */
.evidence-block {
  margin-top: 0.75rem;
  padding: 0.75rem;
  background: rgba(59, 130, 246, 0.05);
  border-left: 3px solid #3b82f6;
  border-radius: 0 4px 4px 0;
  font-size: 0.85rem;
}

.evidence-block ul {
  margin: 0.5rem 0 0 0;
  padding-left: 1.25rem;
}

.evidence-block li {
  margin-bottom: 0.35rem;
  line-height: 1.4;
}

.evidence-block a {
  color: #3b82f6;
  text-decoration: none;
  font-weight: 500;
}

.evidence-block a:hover {
  text-decoration: underline;
}

/* Edge case cards */
.edge-cases-list {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.edge-case-card {
  padding: 1rem;
  background: rgba(245, 158, 11, 0.05);
  border-left: 3px solid #f59e0b;
  border-radius: 0 4px 4px 0;
}

.edge-case-card h4 {
  margin: 0 0 0.5rem 0;
  color: #92400e;
}

.edge-case-rationale {
  font-size: 0.85rem;
  color: #6b7280;
  font-style: italic;
}

/* Evidence column in assumptions table */
.evidence-cell {
  font-size: 0.85rem;
  color: #6b7280;
}

/* Evidence context paragraph in scenario methodology */
.evidence-context {
  margin-top: 0.75rem;
  padding: 0.75rem;
  background: rgba(59, 130, 246, 0.05);
  border-left: 3px solid #3b82f6;
  border-radius: 0 4px 4px 0;
  font-size: 0.9rem;
}
```

- [ ] **Step 3: Verify frontend builds with new styles**

Run:
```bash
cd /Users/ceaton/insights-roi-generator/frontend && npm run build
```

- [ ] **Step 4: Commit**

```bash
cd /Users/ceaton/insights-roi-generator
git add frontend/src/App.css
git commit -m "style: add CSS for evidence blocks, edge case cards, and methodology section"
```

---

### Task 9: Final integration verification

- [ ] **Step 1: Run the full backend with default inputs**

```bash
cd /Users/ceaton/insights-roi-generator
python -c "
from schemas import ROIInput
from calculator import calculate_roi

inputs = ROIInput(
    or_count=10, annual_cases=10000,
    or_cost_per_minute=50, revenue_per_case=2500,
    block_utilization_pct=55, prime_time_utilization_pct=65,
    fcots_pct=70, median_turnover_minutes=35,
    cancellation_rate_pct=8
)
result = calculate_roi(inputs)
for name, s in result.scenarios.items():
    print(f'{name}: benefit=\${s.annual_benefit:,.0f} OT=\${s.breakdown.overtime_savings:,.0f} ROI={s.roi_percent}%')
"
```

Expected: All three scenarios calculate without errors. Overtime savings are lower than before but all values positive.

- [ ] **Step 2: Verify chat agent tools work**

```bash
python -c "
from tools.executor import execute_tool

# Test all updated tools
for metric in ['or_cost', 'cancellation_rate', 'fcots', 'block_utilization']:
    result = execute_tool('get_benchmark', {'metric': metric}, {})
    sources_count = len(result.get('sources', []))
    print(f'{metric}: {sources_count} sources')

for assumption in ['released_block_fill_rate', 'cancellation_impact', 'fcots_impact', 'block_utilization_impact']:
    result = execute_tool('explain_assumption', {'assumption': assumption}, {})
    has_evidence = 'evidence' in result
    print(f'{assumption}: has_evidence={has_evidence}')
"
```

Expected: All benchmarks return multiple sources. All assumptions have evidence field.

- [ ] **Step 3: Verify frontend builds cleanly**

```bash
cd /Users/ceaton/insights-roi-generator/frontend && npm run build
```

Expected: Clean build, no errors or warnings related to our changes.

- [ ] **Step 4: Start dev server and test visually**

```bash
cd /Users/ceaton/insights-roi-generator/frontend && npm run dev
```

Open browser, enter default inputs, calculate, then expand "How the Calculation Works" section. Verify:
- Evidence blocks appear under each driver with clickable study links
- Edge case handling section renders with amber-styled cards
- Assumptions table has 4 columns (including Evidence)
- Scenario methodology table shows all 3 scenarios with evidence context
- Tier capture rates section still renders correctly
- No layout/styling issues on desktop
