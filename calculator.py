"""
Pure Python ROI calculation logic for LiveData Insights.
No LLM calls - just math.

Core Philosophy:
- Retrospective analytics enables governance, not real-time intervention
- Block utilization improvement is the PRIMARY value driver
- Cancellation reduction is the SECONDARY value driver
- FCOTS/turnover improvements contribute only to modest overtime savings

Edge Case Handling:
- High OR util + Low block util: Discount capacity value (already backfilling)
- High block util already: Apply diminishing returns, cap at 85%
- High FCOTS already: Scale down FCOTS savings
- Fast turnover already: Scale down turnover savings
- Extreme cancellation rates: Adjust reduction percentages
"""

from math import floor
from typing import Literal

from benchmarks import ASSUMPTIONS, BENCHMARKS, SCENARIOS
from schemas import (
    CalculateResponse,
    MetricsSnapshot,
    ROIInput,
    ScenarioAssumptions,
    ScenarioBreakdown,
    ScenarioDetail,
    ScenarioResult,
)

ScenarioType = Literal["conservative", "realistic", "optimistic"]

# ===== BENCHMARK TARGETS FOR SCALING =====
BLOCK_UTIL_CEILING = 85.0  # Don't project above this (access issues)
FCOTS_TARGET = 90.0  # Best-in-class FCOTS
TURNOVER_TARGET_MIN = 25.0  # Best-in-class turnover
CANCELLATION_FLOOR = 2.0  # Best-in-class cancellation rate


def _calculate_utilization_gap_discount(block_util: float, or_util: float) -> float:
    """
    Calculate discount factor for capacity value when OR utilization is high
    but block utilization is low (facility is already backfilling well).

    Returns a factor between 0.3 and 1.0 to apply to the fill rate.
    """
    utilization_gap = or_util - block_util

    if utilization_gap <= 10:
        # Small gap - no discount needed
        return 1.0
    elif or_util < 70:
        # OR util isn't high enough for concern
        return 1.0
    else:
        # High OR util with low block util = already backfilling
        # Scale discount based on how high OR util is
        # At 80% OR util with 55% block util (gap=25): discount ~50%
        # At 90% OR util with 55% block util (gap=35): discount ~70%
        discount = min(0.7, (utilization_gap - 10) / 35)  # 0 to 0.7
        return max(0.3, 1.0 - discount)


def _calculate_block_improvement_cap(current_block_util: float, base_improvement_pp: float) -> float:
    """
    Apply diminishing returns and ceiling cap for block utilization improvement.

    - Cap final utilization at 85% (above this causes access issues)
    - Apply diminishing returns as you approach the ceiling
    """
    # Hard cap: can't improve past 85%
    max_improvement = max(0, BLOCK_UTIL_CEILING - current_block_util)
    capped_improvement = min(base_improvement_pp, max_improvement)

    # Diminishing returns: harder to improve when already high
    if current_block_util >= 75:
        # Already high - reduce expected improvement by 50%
        capped_improvement *= 0.5
    elif current_block_util >= 70:
        # Approaching target - reduce by 25%
        capped_improvement *= 0.75

    return capped_improvement


def _calculate_fcots_scaling(current_fcots: float, base_improvement_pp: float) -> float:
    """
    Scale FCOTS improvement based on current performance.
    If already at/near target, minimal additional value.
    """
    gap_from_target = FCOTS_TARGET - current_fcots

    if gap_from_target <= 0:
        # Already at or above target - no improvement value
        return 0.0
    elif gap_from_target <= 5:
        # Very close to target - scale down significantly
        return base_improvement_pp * 0.25
    elif gap_from_target <= 10:
        # Close to target - scale down
        return base_improvement_pp * 0.5
    else:
        # Room to improve - full value
        return base_improvement_pp


def _calculate_turnover_scaling(current_turnover: float, base_reduction_min: float) -> float:
    """
    Scale turnover improvement based on distance from benchmark.
    If already fast, minimal additional value.
    """
    gap_from_target = current_turnover - TURNOVER_TARGET_MIN

    if gap_from_target <= 0:
        # Already at or below target - no improvement value
        return 0.0
    elif gap_from_target <= 5:
        # Very close to target - scale down significantly
        return base_reduction_min * 0.25
    elif gap_from_target <= 10:
        # Close to target - scale down
        return base_reduction_min * 0.5
    else:
        # Room to improve - full value
        return base_reduction_min


def _calculate_cancellation_reduction_scaling(
    current_rate: float, base_reduction_pct: float
) -> float:
    """
    Scale cancellation reduction based on current rate.

    - Very low rates (<4%): Less room to improve, scale down
    - Very high rates (>12%): Systemic issues, harder to fix, scale down
    - Middle range (5-10%): Full reduction potential
    """
    if current_rate <= CANCELLATION_FLOOR:
        # Already at best-in-class - no improvement possible
        return 0.0
    elif current_rate < 4:
        # Very low - limited room to improve
        return base_reduction_pct * 0.5
    elif current_rate <= 10:
        # Sweet spot - full reduction potential
        return base_reduction_pct
    elif current_rate <= 15:
        # High rate - some systemic issues, slightly harder
        return base_reduction_pct * 0.85
    else:
        # Very high rate - likely deep systemic issues
        return base_reduction_pct * 0.7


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

    base_improvement_pp = scenario["block_utilization_improvement_pp"]

    # Apply ceiling cap and diminishing returns
    improvement_pp = _calculate_block_improvement_cap(
        inputs.block_utilization_pct, base_improvement_pp
    )

    # Hours unlocked = total hours * improvement percentage points
    hours_unlocked = total_or_hours_per_year * (improvement_pp / 100)

    # Calculate fill rate with utilization gap discount
    base_fill_rate = assumptions["released_block_fill_rate"]
    util_gap_discount = _calculate_utilization_gap_discount(
        inputs.block_utilization_pct, inputs.prime_time_utilization_pct
    )
    effective_fill_rate = base_fill_rate * util_gap_discount

    # Only a portion of unlocked time actually gets filled
    fillable_hours = hours_unlocked * effective_fill_rate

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
    base_reduction_pct = scenario["cancellation_rate_reduction_pct"]

    # Scale reduction based on current rate (extremes are harder)
    scaled_reduction_pct = _calculate_cancellation_reduction_scaling(
        inputs.cancellation_rate_pct, base_reduction_pct
    )

    # Use multiplicative reduction (reduce BY X% of current rate)
    # with a floor of 2% cancellation rate (best-in-class)
    reduced_rate = inputs.cancellation_rate_pct * (1 - scaled_reduction_pct / 100)
    new_cancel_rate_pct = max(CANCELLATION_FLOOR, reduced_rate)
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

    # FCOTS improvement - scaled based on current performance
    base_fcots_improvement_pp = scenario["fcots_improvement_pp"]
    fcots_improvement_pp = _calculate_fcots_scaling(
        inputs.fcots_pct, base_fcots_improvement_pp
    )
    # Estimate: each PP of FCOTS improvement saves ~2 min per OR per day
    fcots_minutes_saved_per_day = inputs.or_count * fcots_improvement_pp * 2

    # Turnover improvement - scaled based on current performance
    base_turnover_reduction = scenario["turnover_reduction_min"]
    turnover_reduction = _calculate_turnover_scaling(
        inputs.median_turnover_minutes, base_turnover_reduction
    )
    turnovers_per_or_per_day = max(cases_per_or_per_day - 1, 0)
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
    implementation_cost = inputs.implementation_cost  # One-time Year 1 cost

    # Year 1 total cost includes implementation
    year_1_total_cost = annual_cost + implementation_cost

    # Net benefit for Year 1 (includes implementation cost)
    net_benefit = annual_benefit - year_1_total_cost

    # ROI based on Year 1 total cost
    roi_percent = (net_benefit / year_1_total_cost) * 100 if year_1_total_cost > 0 else 0

    # Payback considers total Year 1 cost
    payback_months = (year_1_total_cost / (annual_benefit / 12)) if annual_benefit > 0 else 999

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

    # Lifetime cost = annual cost * years + one-time implementation cost
    lifetime_cost = (annual_cost * contract_years) + implementation_cost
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
        block_utilization_pct=min(BLOCK_UTIL_CEILING, inputs.block_utilization_pct + improvement_pp),
        prime_time_utilization_pct=inputs.prime_time_utilization_pct,  # Not directly impacted
        fcots_pct=min(FCOTS_TARGET, inputs.fcots_pct + fcots_improvement_pp),
        median_turnover_minutes=max(TURNOVER_TARGET_MIN, inputs.median_turnover_minutes - turnover_reduction),
        cancellation_rate_pct=new_cancel_rate_pct,
    )

    # ===== BUILD SCENARIO ASSUMPTIONS (for transparency) =====
    assumption_notes = []

    # Note any caps or scaling applied
    if improvement_pp < base_improvement_pp:
        if inputs.block_utilization_pct >= 75:
            assumption_notes.append(
                f"Block util improvement reduced from {base_improvement_pp}pp to {improvement_pp:.1f}pp "
                f"(already at {inputs.block_utilization_pct}%, approaching 85% ceiling)"
            )
        elif inputs.block_utilization_pct + base_improvement_pp > BLOCK_UTIL_CEILING:
            assumption_notes.append(
                f"Block util improvement capped at {improvement_pp:.1f}pp to stay below 85% ceiling"
            )

    if util_gap_discount < 1.0:
        assumption_notes.append(
            f"Fill rate discounted to {util_gap_discount*100:.0f}% of base "
            f"(OR util {inputs.prime_time_utilization_pct}% vs block util {inputs.block_utilization_pct}% "
            f"suggests facility already backfilling well)"
        )

    if scaled_reduction_pct < base_reduction_pct:
        if inputs.cancellation_rate_pct <= CANCELLATION_FLOOR:
            assumption_notes.append(
                f"Cancellation reduction set to 0% (already at {inputs.cancellation_rate_pct}% best-in-class)"
            )
        elif inputs.cancellation_rate_pct < 4:
            assumption_notes.append(
                f"Cancellation reduction scaled to {scaled_reduction_pct:.0f}% "
                f"(limited room to improve from {inputs.cancellation_rate_pct}%)"
            )
        elif inputs.cancellation_rate_pct > 12:
            assumption_notes.append(
                f"Cancellation reduction scaled to {scaled_reduction_pct:.0f}% "
                f"(high rate of {inputs.cancellation_rate_pct}% suggests systemic issues)"
            )

    if fcots_improvement_pp < base_fcots_improvement_pp:
        assumption_notes.append(
            f"FCOTS improvement scaled from {base_fcots_improvement_pp}pp to {fcots_improvement_pp:.1f}pp "
            f"(already at {inputs.fcots_pct}%, near 90% target)"
        )

    if turnover_reduction < base_turnover_reduction:
        assumption_notes.append(
            f"Turnover reduction scaled from {base_turnover_reduction}min to {turnover_reduction:.1f}min "
            f"(already at {inputs.median_turnover_minutes}min, near 25min benchmark)"
        )

    scenario_assumptions = ScenarioAssumptions(
        # Base assumptions from scenario definition
        block_utilization_improvement_pp=base_improvement_pp,
        block_utilization_improvement_pp_applied=round(improvement_pp, 1),
        cancellation_rate_reduction_pct=base_reduction_pct,
        cancellation_rate_reduction_pct_applied=round(scaled_reduction_pct, 1),
        fcots_improvement_pp=base_fcots_improvement_pp,
        fcots_improvement_pp_applied=round(fcots_improvement_pp, 1),
        turnover_reduction_min=base_turnover_reduction,
        turnover_reduction_min_applied=round(turnover_reduction, 1),
        # Timeline and context
        timeline_months=scenario["timeline_months"],
        scenario_description=scenario["description"],
        # Scaling factors
        utilization_gap_discount=round(util_gap_discount, 2),
        notes=assumption_notes,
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
        # Scenario assumptions (for transparency)
        assumptions=scenario_assumptions,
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
        "implementation_cost": inputs.implementation_cost,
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
