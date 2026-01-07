"""
Pure Python ROI calculation logic for LiveData Insights.
No LLM calls - just math.

Core Philosophy:
- Retrospective analytics enables governance, not real-time intervention
- Block utilization improvement is the PRIMARY value driver
- Cancellation reduction is the SECONDARY value driver
- FCOTS/turnover improvements contribute only to modest overtime savings
"""

from math import floor
from typing import Literal

from benchmarks import ASSUMPTIONS, BENCHMARKS, SCENARIOS
from schemas import (
    CalculateResponse,
    MetricsSnapshot,
    ROIInput,
    ScenarioBreakdown,
    ScenarioDetail,
    ScenarioResult,
)

ScenarioType = Literal["conservative", "realistic", "optimistic"]


def _calculate_single_scenario(
    inputs: ROIInput,
    scenario_name: ScenarioType,
) -> ScenarioResult:
    """Calculate ROI for a single scenario."""
    scenario = SCENARIOS[scenario_name]
    assumptions = ASSUMPTIONS

    # ===== ANNUAL VOLUMES =====
    total_or_hours_per_year = (
        inputs.or_count
        * assumptions["prime_time_hours_per_or"]
        * inputs.or_days_per_year
    )
    scheduled_cases_per_year = inputs.annual_cases

    # Derive cases per OR per day for turnover calculations
    cases_per_or_per_day = inputs.annual_cases / (inputs.or_count * inputs.or_days_per_year)

    # ===== PRIMARY DRIVER 1: BLOCK UTILIZATION → UNLOCKED CAPACITY =====
    # When block utilization improves, previously wasted time becomes available

    improvement_pp = scenario["block_utilization_improvement_pp"]

    # Hours unlocked = total hours * improvement percentage points
    hours_unlocked = total_or_hours_per_year * (improvement_pp / 100)

    # Only a portion of unlocked time actually gets filled
    fillable_hours = hours_unlocked * assumptions["released_block_fill_rate"]

    # Convert to whole cases only
    cases_added = floor(fillable_hours / assumptions["avg_case_duration_hours"])

    # Revenue from additional cases
    if inputs.use_contribution_margin and inputs.contribution_margin_pct:
        unlocked_capacity_revenue = (
            cases_added * inputs.revenue_per_case * (inputs.contribution_margin_pct / 100)
        )
    else:
        unlocked_capacity_revenue = cases_added * inputs.revenue_per_case

    # ===== PRIMARY DRIVER 2: CANCELLATION REDUCTION → PROTECTED REVENUE =====
    current_cancel_rate = inputs.cancellation_rate_pct / 100
    reduction_pct = scenario["cancellation_rate_reduction_pct"]  # e.g., 25% = reduce by 25% of current

    # Use multiplicative reduction (reduce BY X% of current rate)
    # with a floor of 2% cancellation rate (best-in-class)
    MIN_CANCELLATION_RATE = 2.0  # Best-in-class floor
    reduced_rate = inputs.cancellation_rate_pct * (1 - reduction_pct / 100)
    new_cancel_rate_pct = max(MIN_CANCELLATION_RATE, reduced_rate)
    new_cancel_rate = new_cancel_rate_pct / 100

    cancellations_avoided = floor(
        scheduled_cases_per_year * (current_cancel_rate - new_cancel_rate)
    )

    if inputs.use_contribution_margin and inputs.contribution_margin_pct:
        cancellation_protection = (
            cancellations_avoided * inputs.revenue_per_case * (inputs.contribution_margin_pct / 100)
        )
    else:
        cancellation_protection = cancellations_avoided * inputs.revenue_per_case

    # ===== SECONDARY DRIVERS: FCOTS + TURNOVER → OVERTIME SAVINGS =====
    # These improvements help finish the day on time, reducing overtime

    # FCOTS improvement - reduces morning delay cascade
    fcots_improvement_pp = scenario["fcots_improvement_pp"]
    # Estimate: each PP of FCOTS improvement saves ~2 min per OR per day
    fcots_minutes_saved_per_day = inputs.or_count * fcots_improvement_pp * 2

    # Turnover improvement
    turnovers_per_or_per_day = max(cases_per_or_per_day - 1, 0)
    turnover_reduction = scenario["turnover_reduction_min"]
    turnover_minutes_saved_per_day = (
        inputs.or_count * turnovers_per_or_per_day * turnover_reduction
    )

    # Total time savings (but only a fraction actually reduces paid overtime)
    total_minutes_saved_per_year = (
        (fcots_minutes_saved_per_day + turnover_minutes_saved_per_day)
        * inputs.or_days_per_year
    )

    overtime_savings = (
        total_minutes_saved_per_year
        * inputs.or_cost_per_minute
        * assumptions["overtime_capture_rate"]
    )

    # ===== REPORTING COST SAVINGS =====
    # Insights automates manual reporting, saving staff time
    # Assume 50% capture rate (Insights won't eliminate ALL manual work)
    REPORTING_CAPTURE_RATE = 0.50
    weeks_per_year = 52
    annual_reporting_hours = inputs.reporting_hours_per_week * weeks_per_year
    reporting_cost_savings = (
        annual_reporting_hours
        * inputs.reporting_hourly_cost
        * REPORTING_CAPTURE_RATE
    )

    # ===== TOTAL BENEFIT =====
    annual_benefit = (
        unlocked_capacity_revenue
        + cancellation_protection
        + overtime_savings
        + reporting_cost_savings
    )

    # ===== ROI METRICS =====
    annual_cost = inputs.or_count * BENCHMARKS["insights_cost_per_or_per_year"]
    net_benefit = annual_benefit - annual_cost
    roi_percent = (net_benefit / annual_cost) * 100 if annual_cost > 0 else 0
    payback_months = (annual_cost / (annual_benefit / 12)) if annual_benefit > 0 else 999

    # ===== LIFETIME VALUE =====
    # Year 1: Full annual benefit
    # Years 2+: Benefit * retention rate (some regression expected)
    contract_years = inputs.contract_length_years
    retention_rate = inputs.benefit_retention_pct / 100

    if contract_years == 1:
        lifetime_benefit = annual_benefit
    else:
        # Year 1 full benefit + Years 2+ at retention rate
        years_after_first = contract_years - 1
        lifetime_benefit = annual_benefit + (annual_benefit * retention_rate * years_after_first)

    lifetime_cost = annual_cost * contract_years
    lifetime_net_benefit = lifetime_benefit - lifetime_cost
    lifetime_roi_percent = (lifetime_net_benefit / lifetime_cost) * 100 if lifetime_cost > 0 else 0

    # ===== METRICS BEFORE/AFTER =====
    metrics_before = MetricsSnapshot(
        block_utilization_pct=inputs.block_utilization_pct,
        prime_time_utilization_pct=inputs.prime_time_utilization_pct,
        fcots_pct=inputs.fcots_pct,
        median_turnover_minutes=inputs.median_turnover_minutes,
        cancellation_rate_pct=inputs.cancellation_rate_pct,
    )

    metrics_after = MetricsSnapshot(
        block_utilization_pct=min(100, inputs.block_utilization_pct + improvement_pp),
        prime_time_utilization_pct=inputs.prime_time_utilization_pct,  # Not directly impacted
        fcots_pct=min(100, inputs.fcots_pct + fcots_improvement_pp),
        median_turnover_minutes=max(15, inputs.median_turnover_minutes - turnover_reduction),
        cancellation_rate_pct=new_cancel_rate_pct,
    )

    return ScenarioResult(
        annual_benefit=round(annual_benefit, 2),
        annual_cost=annual_cost,
        net_benefit=round(net_benefit, 2),
        roi_percent=round(roi_percent, 1),
        payback_months=round(payback_months, 1),
        timeline_months=scenario["timeline_months"],
        scenario_description=scenario["description"],
        breakdown=ScenarioBreakdown(
            unlocked_capacity_revenue=round(unlocked_capacity_revenue, 2),
            cancellation_protection=round(cancellation_protection, 2),
            overtime_savings=round(overtime_savings, 2),
            reporting_cost_savings=round(reporting_cost_savings, 2),
        ),
        detail=ScenarioDetail(
            hours_unlocked=round(hours_unlocked, 1),
            cases_added=cases_added,
            cancellations_avoided=cancellations_avoided,
        ),
        metrics_before=metrics_before,
        metrics_after=metrics_after,
        # Lifetime value fields
        lifetime_benefit=round(lifetime_benefit, 2),
        lifetime_cost=round(lifetime_cost, 2),
        lifetime_net_benefit=round(lifetime_net_benefit, 2),
        lifetime_roi_percent=round(lifetime_roi_percent, 1),
    )


def _build_inputs_used(inputs: ROIInput) -> dict:
    """Build summary of key inputs used in calculation."""
    return {
        "or_count": inputs.or_count,
        "or_days_per_year": inputs.or_days_per_year,
        "annual_cases": inputs.annual_cases,
        "or_cost_per_minute": inputs.or_cost_per_minute,
        "revenue_per_case": inputs.revenue_per_case,
        "block_utilization_pct": inputs.block_utilization_pct,
        "cancellation_rate_pct": inputs.cancellation_rate_pct,
        "fcots_pct": inputs.fcots_pct,
        "median_turnover_minutes": inputs.median_turnover_minutes,
        "use_contribution_margin": inputs.use_contribution_margin,
        "contribution_margin_pct": inputs.contribution_margin_pct,
        "reporting_hours_per_week": inputs.reporting_hours_per_week,
        "reporting_hourly_cost": inputs.reporting_hourly_cost,
        "contract_length_years": inputs.contract_length_years,
        "benefit_retention_pct": inputs.benefit_retention_pct,
    }


def _build_benchmarks_used() -> dict:
    """Build summary of benchmarks and assumptions used."""
    return {
        "insights_cost_per_or_per_year": BENCHMARKS["insights_cost_per_or_per_year"],
        "assumptions": ASSUMPTIONS,
        "scenarios": SCENARIOS,
    }


def calculate_roi(inputs: ROIInput) -> CalculateResponse:
    """
    Calculate ROI for all 3 scenarios (conservative, realistic, optimistic).

    Args:
        inputs: Validated ROI input parameters

    Returns:
        CalculateResponse with results for all scenarios
    """
    scenarios: dict[ScenarioType, ScenarioResult] = {
        "conservative": _calculate_single_scenario(inputs, "conservative"),
        "realistic": _calculate_single_scenario(inputs, "realistic"),
        "optimistic": _calculate_single_scenario(inputs, "optimistic"),
    }

    return CalculateResponse(
        scenarios=scenarios,
        inputs_used=_build_inputs_used(inputs),
        benchmarks_used=_build_benchmarks_used(),
    )
