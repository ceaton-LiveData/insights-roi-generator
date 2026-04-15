"""
Industry benchmarks for OR efficiency metrics.
All values include source citations for credibility.
"""

# Cost benchmarks
OR_COST_PER_MINUTE = {
    "low": 36,
    "high": 62,
    "sources": [
        {
            "name": "JAMA Surgery 2018",
            "year": 2018,
            "url": "https://jamanetwork.com/journals/jamasurgery/fullarticle/2673385",
            "key_finding": "OR cost ranges from $36-$37/min (low acuity) to higher for complex cases"
        },
        {
            "name": "Yale-New Haven FCOTS QI Study 2020",
            "year": 2020,
            "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC7339335/",
            "key_finding": "$62/min OR cost used in first-case on-time start quality improvement analysis"
        }
    ]
}

# Utilization targets
PRIME_TIME_UTILIZATION_TARGET = {
    "value": 0.85,
    "sources": [
        {
            "name": "Surgical Directions 2017",
            "year": 2017,
            "url": "https://www.surgicaldirections.com/insights/whitepaper/2017/10/03/whats-the-capacity-of-my-or-how-can-i-maximize-block-utilization/",
            "key_finding": "85% prime-time utilization is the industry benchmark target for OR capacity"
        }
    ]
}

# First Case On-Time Start
FCOTS_TARGET = {
    "value": 0.90,
    "sources": [
        {
            "name": "Plante Moran 2023",
            "year": 2023,
            "url": "https://www.plantemoran.com/explore-our-thinking/insight/2023/01/first-case-ontime-a-proven-strategy-to-improve-your-or-efficiency",
            "key_finding": "90% first-case on-time start is the top-quartile benchmark for OR efficiency"
        },
        {
            "name": "MetroHealth 2019",
            "year": 2019,
            "url": "https://www.sciencedirect.com/science/article/abs/pii/S000296101930947X",
            "key_finding": "45% on-time start rate with median 12-minute delay costing $312K in idle labor annually"
        }
    ]
}

# Turnover time
TURNOVER_TARGET_MINUTES = {
    "value": 25,
    "sources": [
        {
            "name": "31-Hospital Benchmark Study 2016",
            "year": 2016,
            "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC5256645/",
            "key_finding": "25-minute turnover time represents top-quartile performance across 31-hospital benchmark"
        },
        {
            "name": "Plante Moran 2019",
            "year": 2019,
            "url": "https://www.plantemoran.com/explore-our-thinking/insight/2019/10/have-you-compared-your-operating-room-performance-to-industry-benchmarks",
            "key_finding": "Industry benchmark for turnover time is 25 minutes; median facilities average 35-40 minutes"
        }
    ]
}

# Cancellation rate
CANCELLATION_RATE_TARGET = {
    "value": 0.05,
    "sources": [
        {
            "name": "IISE Six Sigma Study 2022",
            "year": 2022,
            "url": "https://www.iise.org/SHS/Details.aspx?id=18724",
            "key_finding": "7-8% same-day cancellation rate is typical; Six Sigma interventions reduce to under 5%"
        },
        {
            "name": "Penn Elective Case Cancellation Study 2013",
            "year": 2013,
            "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC3839960/",
            "key_finding": "7.5% cancellation rate in general OR; 59.2% of cancellations were preventable"
        },
        {
            "name": "Academic Center Cancellation Analysis 2023",
            "year": 2023,
            "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC9914780/",
            "key_finding": "12% cancellation rate across 34,561 cases; highlights significant improvement opportunity"
        }
    ]
}

# Revenue per case
REVENUE_PER_CASE = {
    "low": 2000,
    "high": 6400,
    "sources": [
        {
            "name": "HST Pathways 2024",
            "year": 2024,
            "url": "https://www.hstpathways.com/resources/surgery-center-industry-report/",
            "key_finding": "Average revenue per surgical case ranges from $2,000-$6,400 depending on specialty and setting"
        },
        {
            "name": "Becker's ASC 2025",
            "year": 2025,
            "url": "https://www.beckersasc.com/asc-transactions-and-valuation-issues/which-asc-specialty-has-the-highest-case-revenue/",
            "key_finding": "Orthopedics $6,419 per case; Ophthalmology $1,634 per case — wide specialty-driven variance"
        }
    ]
}

# Block utilization evidence
BLOCK_UTILIZATION_EVIDENCE = {
    "target": "75-85%",
    "typical_range": "50-65%",
    "sources": [
        {
            "name": "Surgical Directions 2017",
            "year": 2017,
            "url": "https://www.surgicaldirections.com/insights/whitepaper/2017/10/03/whats-the-capacity-of-my-or-how-can-i-maximize-block-utilization/",
            "key_finding": "Best-practice block utilization target is 75-85%; most facilities operate at 50-65%"
        },
        {
            "name": "Impact Advisors 2025",
            "year": 2025,
            "url": "https://www.impact-advisors.com/article/surgical-block-utilization/",
            "key_finding": "Block utilization improvement requires data transparency; typical gap is 15-20 percentage points from target"
        },
        {
            "name": "Lean Six Sigma QI Program 2014",
            "year": 2014,
            "url": "https://www.sciencedirect.com/science/article/abs/pii/S0002961014006461",
            "key_finding": "+6 percentage point improvement (68% to 74%) achieved through Lean Six Sigma block governance program"
        },
        {
            "name": "MedStar Health 2023",
            "year": 2023,
            "url": "https://www.medstarhealth.org/innovation-and-research/medstar-institute-for-innovation/business-innovation-lab/inventor-services/available-technologies/or-block-tool",
            "key_finding": "+8.7 percentage point improvement (51.5% to 60.2%) using OR block optimization tool"
        }
    ]
}

# Block utilization improvement is the primary driver - retrospective scorecards
# enable governance conversations that lead to block reallocation.
# Lean Six Sigma QI program evidence shows 14-28% implied range for released block
# fill rates, supporting conservative assumptions in this model.
#
# Cancellation reduction comes from pattern visibility - identifying preventable
# cancellation causes leads to process improvements.
#
# FCOTS and turnover improvements are secondary - visibility helps but these
# require operational changes that take longer to implement.

SCENARIOS = {
    "conservative": {
        # Primary drivers (where retrospective analytics has most impact)
        "block_utilization_improvement_pp": 2,      # percentage points
        "cancellation_rate_reduction_pct": 15,      # reduce BY 15% of current rate (e.g., 8% → 6.8%)

        # Secondary drivers (modest impact from visibility)
        "fcots_improvement_pp": 1,                  # percentage points
        "turnover_reduction_min": 1,                # minutes

        # Timeline and confidence
        "timeline_months": 12,
        "description": "Minimal adoption, limited governance engagement"
    },
    "realistic": {
        "block_utilization_improvement_pp": 4,
        "cancellation_rate_reduction_pct": 25,      # reduce BY 25% of current rate (e.g., 8% → 6%)
        "fcots_improvement_pp": 2,
        "turnover_reduction_min": 2,
        "timeline_months": 9,
        "description": "Active governance meetings with regular scorecard reviews"
    },
    "optimistic": {
        "block_utilization_improvement_pp": 6,
        "cancellation_rate_reduction_pct": 35,      # reduce BY 35% of current rate (e.g., 8% → 5.2%)
        "fcots_improvement_pp": 4,
        "turnover_reduction_min": 3,
        "timeline_months": 6,
        "description": "Strong executive sponsorship, surgeon engagement"
    }
}

# Fill rate of 15% reflects reality that unlocked block time faces:
# - Scheduling friction (can't always match supply to demand)
# - Slot size constraints (unlocked time may not fit a full case)
# - Surgeon availability
# - Demand variability
# Low end of 14-28% implied range (Lean Six Sigma 2014)

ASSUMPTIONS = {
    "released_block_fill_rate": 0.15,       # Low end of 14-28% implied range (Lean Six Sigma 2014)
    "avg_case_duration_hours": 1.5,         # for calculating cases from unlocked hours
    "overtime_capture_rate": 0.10,          # Very conservative - most time savings don't reduce actual OT
    "prime_time_hours_per_or": 8,           # standard prime time hours
    "fcots_median_delay_minutes": 12,       # Median FCOTS delay (MetroHealth 2019)
}

# LiveData Insights pricing
INSIGHTS_COST_PER_OR_PER_YEAR = 7500

# Consolidated benchmarks for API endpoint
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
