"""
Industry benchmarks for OR efficiency metrics.
All values include source citations for credibility.
"""

# Cost benchmarks
OR_COST_PER_MINUTE = {
    "low": 36,
    "high": 62,
    "source": "JAMA Surgery 2018"
}

# Utilization targets
PRIME_TIME_UTILIZATION_TARGET = {
    "value": 0.85,
    "source": "Surgical Directions"
}

# First Case On-Time Start
FCOTS_TARGET = {
    "value": 0.90,
    "source": "Plante Moran"
}

# Turnover time
TURNOVER_TARGET_MINUTES = {
    "value": 25,
    "source": "31-hospital benchmark study"
}

# Cancellation rate
CANCELLATION_RATE_TARGET = {
    "value": 0.05,
    "source": "OR Manager"
}

# Revenue per case
REVENUE_PER_CASE = {
    "low": 2000,
    "high": 5000,
    "source": "HST Pathways 2024"
}

# Block utilization improvement is the primary driver - retrospective scorecards
# enable governance conversations that lead to block reallocation.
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

ASSUMPTIONS = {
    "released_block_fill_rate": 0.15,       # Reduced - only 15% of unlocked time actually becomes cases
    "avg_case_duration_hours": 1.5,         # for calculating cases from unlocked hours
    "overtime_capture_rate": 0.10,          # Very conservative - most time savings don't reduce actual OT
    "prime_time_hours_per_or": 8,           # standard prime time hours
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
    "scenarios": SCENARIOS,
    "assumptions": ASSUMPTIONS,
    "insights_cost_per_or_per_year": INSIGHTS_COST_PER_OR_PER_YEAR,
}
