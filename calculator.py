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
    CaptureRates,
    MetricsSnapshot,
    ProductTier,
    ROIInput,
    ScenarioAssumptions,
    ScenarioBreakdown,
    ScenarioDetail,
    ScenarioResult,
    TieredComparison,
    TieredROIResult,
    TieredScenarioBreakdown,
    TieredScenarioResult,
    TierPricing,
)

ScenarioType = Literal["conservative", "realistic", "optimistic"]

# ===== BENCHMARK TARGETS FOR SCALING =====
BLOCK_UTIL_CEILING = 85.0  # Don't project above this (access issues)
FCOTS_TARGET = 90.0  # Best-in-class FCOTS
TURNOVER_TARGET_MIN = 25.0  # Best-in-class turnover
CANCELLATION_FLOOR = 2.0  # Best-in-class cancellation rate

# ===== TIERED PRODUCT CONFIGURATION =====
# Capture rates: percentage of potential value realized at each tier
# Based on actual product capabilities:
# - Insights: Retrospective analytics, governance dashboards, reporting automation
# - OR-Dashboard: In-room display, nurse clicker for timestamps, Active Time Out safety
# - Day-of Boards: PreOp Board (readiness), Schedule Board (coordination), Family Board
DEFAULT_CAPTURE_RATES: dict[ProductTier, CaptureRates] = {
    ProductTier.INSIGHTS_ONLY: CaptureRates(
        block_utilization=1.0,       # Governance-driven, analytics delivers full value
        cancellation_reduction=0.45,  # Shows patterns, but can't prevent day-of
        fcots_improvement=0.40,       # Enables accountability, limited real-time impact
        turnover_reduction=0.40,      # In-room problem, analytics alone limited
        reporting_automation=1.0,     # Full automation value
        data_accuracy=0.0,            # No timestamp capture tool
        surgical_safety=0.0,          # No in-room safety tools
    ),
    ProductTier.WITH_OR_DASHBOARD: CaptureRates(
        block_utilization=1.0,       # Same governance value
        cancellation_reduction=0.45,  # OR-Dashboard is in-room only, doesn't prevent cancellations
        fcots_improvement=0.50,       # In-room display helps team stay aligned
        turnover_reduction=0.50,      # In-room visibility helps, but Schedule Board needed for coordination
        reporting_automation=1.0,     # Same automation value
        data_accuracy=1.0,            # Nurse clicker captures timestamps directly into EHR
        surgical_safety=1.0,          # Active Time Out ensures checklist compliance, reduces Never Events
    ),
    ProductTier.WITH_DAY_OF_BOARDS: CaptureRates(
        block_utilization=1.0,       # Same governance value
        cancellation_reduction=0.95,  # PreOp Board catches missing prerequisites hours before surgery
        fcots_improvement=0.90,       # PreOp Board ensures patients arrive ready
        turnover_reduction=0.85,      # Schedule Board shows real-time status to all staff
        reporting_automation=1.0,     # Same automation value
        data_accuracy=1.0,            # Same as OR-Dashboard
        surgical_safety=1.0,          # Same as OR-Dashboard
    ),
}

# Implementation delays (days before benefits begin)
IMPLEMENTATION_DELAYS = {
    "insights": 45,       # Nightly data loads, governance conversations begin
    "or_dashboard": 90,   # In-room hardware, training, workflow adoption
    "day_of_boards": 90,  # Integration, training across departments
}

# Data accuracy value assumptions
DATA_ACCURACY_HOURS_PER_OR_PER_WEEK = 0.5  # Hours saved per OR per week
DATA_ACCURACY_HOURLY_COST = 50.0           # Default hourly cost for data entry staff
DATA_ACCURACY_CAPTURE_RATE = 0.80          # 80% of time savings realized

# Compliance documentation value (Active Time Out)
# Active Time Out displays the surgical safety checklist for the whole team,
# providing two types of value:
# 1. TIME SAVINGS: Real-time documentation eliminates manual compliance logging
#    - Circulating nurses typically spend 5-10 min per case on compliance documentation
#    - Active Time Out captures checklist completion automatically
#    - Estimated: 5 min/case × $1/min nursing time = ~$5/case in direct time savings
# 2. RISK MITIGATION: Improved checklist compliance reduces Never Events
#    - AHRQ estimates Never Events cost $17K-$200K+ per incident
#    - Baseline rate: ~1 in 10,000-20,000 surgeries
#    - Active Time Out makes compliance visible, reducing risk
#    - Hard to quantify directly, but industry estimates $5-15/case in risk-adjusted value
# Combined: $5 time savings + $10 risk mitigation = $15/case (conservative estimate)
# This value is configurable via compliance_documentation_value_per_case input
DEFAULT_COMPLIANCE_DOC_VALUE_PER_CASE = 15.0  # Default risk-adjusted value per case
COMPLIANCE_DOC_CAPTURE_RATE = 0.75            # 75% of potential value realized

# Tier display labels
TIER_LABELS = {
    ProductTier.INSIGHTS_ONLY: "Insights Only",
    ProductTier.WITH_OR_DASHBOARD: "Insights + OR-Dashboard",
    ProductTier.WITH_DAY_OF_BOARDS: "Insights + OR-Dashboard + Day-of Boards",
}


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
    # Apply Insights-only capture rate (45%) since main cards show Insights pricing
    insights_cancel_capture = DEFAULT_CAPTURE_RATES[ProductTier.INSIGHTS_ONLY].cancellation_reduction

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
            * insights_cancel_capture
        )
    else:
        cancellation_protection = cancellations_avoided * inputs.revenue_per_case * insights_cancel_capture

    # ===== SECONDARY DRIVERS: FCOTS + TURNOVER → OVERTIME SAVINGS =====
    # Apply Insights-only capture rates since main cards show Insights pricing
    insights_fcots_capture = DEFAULT_CAPTURE_RATES[ProductTier.INSIGHTS_ONLY].fcots_improvement
    insights_turnover_capture = DEFAULT_CAPTURE_RATES[ProductTier.INSIGHTS_ONLY].turnover_reduction
    insights_overtime_capture = (insights_fcots_capture + insights_turnover_capture) / 2

    # FCOTS improvement - scaled based on current performance
    base_fcots_improvement_pp = scenario["fcots_improvement_pp"]
    fcots_improvement_pp = _calculate_fcots_scaling(
        inputs.fcots_pct, base_fcots_improvement_pp
    )
    # Evidence-based: each first case made on-time saves the median delay time
    # Source: MetroHealth 2019 - median 12-min delay per late first case (IQR 6-24 min)
    # https://www.sciencedirect.com/science/article/abs/pii/S000296101930947X
    annual_first_cases = inputs.or_count * inputs.or_days_per_year
    additional_on_time_cases = annual_first_cases * (fcots_improvement_pp / 100)
    fcots_minutes_saved_per_year = additional_on_time_cases * assumptions["fcots_median_delay_minutes"]

    # Turnover improvement - scaled based on current performance
    base_turnover_reduction = scenario["turnover_reduction_min"]
    turnover_reduction = _calculate_turnover_scaling(
        inputs.median_turnover_minutes, base_turnover_reduction
    )
    turnovers_per_or_per_day = max(cases_per_or_per_day - 1, 0)
    turnover_minutes_saved_per_day = (
        inputs.or_count * turnovers_per_or_per_day * turnover_reduction
    )

    # Turnover is calculated per-day, so annualize it separately
    turnover_minutes_saved_per_year = turnover_minutes_saved_per_day * inputs.or_days_per_year

    # Total time savings (but only a fraction actually reduces paid overtime)
    total_minutes_saved_per_year = fcots_minutes_saved_per_year + turnover_minutes_saved_per_year

    overtime_savings = (
        total_minutes_saved_per_year
        * inputs.or_cost_per_minute
        * assumptions["overtime_capture_rate"]
        * insights_overtime_capture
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

    # Payback considers total Year 1 cost + implementation delay
    # Benefits don't start until after implementation period (45 days for Insights)
    implementation_delay_months = IMPLEMENTATION_DELAYS["insights"] / 30
    if annual_benefit > 0:
        months_to_recover = year_1_total_cost / (annual_benefit / 12)
        payback_months = implementation_delay_months + months_to_recover
    else:
        payback_months = 999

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


def _calculate_data_accuracy_value(or_count: int) -> float:
    """
    Calculate annual value from automated timestamp capture (OR-Dashboard feature).

    OR-Dashboard captures milestones (wheels in, incision, close) in real-time,
    eliminating manual data entry errors and saving staff time.

    Formula: or_count × hours_saved_per_or_per_week × 52 weeks × hourly_cost × capture_rate
    """
    return (
        or_count
        * DATA_ACCURACY_HOURS_PER_OR_PER_WEEK
        * 52  # weeks per year
        * DATA_ACCURACY_HOURLY_COST
        * DATA_ACCURACY_CAPTURE_RATE
    )


def _calculate_compliance_documentation_value(
    annual_cases: int,
    value_per_case: float | None = None
) -> float:
    """
    Calculate annual value from compliance documentation (Active Time Out).

    Active Time Out displays the surgical safety checklist for the entire team,
    providing two types of value:

    1. TIME SAVINGS: Real-time documentation eliminates manual compliance logging
       - Circulating nurses typically spend 5-10 min per case on compliance documentation
       - Active Time Out captures checklist completion automatically
       - Estimated: 5 min/case × $1/min nursing time = ~$5/case

    2. RISK MITIGATION: Improved checklist compliance reduces Never Events
       - AHRQ estimates Never Events cost $17K-$200K+ per incident
       - Baseline rate: ~1 in 10,000-20,000 surgeries
       - Industry estimates $5-15/case in risk-adjusted value

    Default: $15/case (combined time savings + risk mitigation)
    This value is configurable to allow facilities to adjust based on their situation.

    Formula: annual_cases × value_per_case × capture_rate
    """
    effective_value = value_per_case if value_per_case is not None else DEFAULT_COMPLIANCE_DOC_VALUE_PER_CASE
    return (
        annual_cases
        * effective_value
        * COMPLIANCE_DOC_CAPTURE_RATE
    )


def _calculate_tier_cost(or_count: int, tier: ProductTier, pricing: TierPricing) -> float:
    """Calculate annual cost for a given product tier."""
    base_cost = or_count * pricing.insights_per_or

    if tier == ProductTier.INSIGHTS_ONLY:
        return base_cost
    elif tier == ProductTier.WITH_OR_DASHBOARD:
        return base_cost + (or_count * pricing.or_dashboard_per_or)
    else:  # WITH_DAY_OF_BOARDS
        return base_cost + (or_count * pricing.or_dashboard_per_or) + (or_count * pricing.day_of_boards_per_or)


def _calculate_year1_factor(tier: ProductTier) -> float:
    """
    Calculate the fraction of Year 1 that benefits accrue based on implementation delay.

    Insights benefits start after 45 days, OR-Dashboard/Day-of Boards after 90 days.
    For combined tiers, we use a weighted approach based on value contribution.
    """
    insights_factor = (365 - IMPLEMENTATION_DELAYS["insights"]) / 365  # ~0.877

    if tier == ProductTier.INSIGHTS_ONLY:
        return insights_factor
    else:
        # For tiers with add-ons, the incremental value from add-ons has longer delay
        # We return factors for each component separately in the tiered calculation
        return insights_factor  # Base Insights factor; add-on factors applied separately


def _calculate_tiered_scenario(
    inputs: ROIInput,
    scenario_name: ScenarioType,
    tier: ProductTier,
    base_result: ScenarioResult,
    pricing: TierPricing,
) -> TieredScenarioResult:
    """
    Calculate ROI for a single scenario at a specific product tier.

    The base_result already has Insights capture rates applied. For the Insights tier,
    we use those values directly. For higher tiers, we need to scale up from Insights
    capture to the tier's capture rate.
    """
    capture_rates = DEFAULT_CAPTURE_RATES[tier]
    insights_rates = DEFAULT_CAPTURE_RATES[ProductTier.INSIGHTS_ONLY]

    # Get base values (these already have Insights capture rates applied)
    base_breakdown = base_result.breakdown

    # Calculate OR-Dashboard specific values (not in base calculation)
    full_data_accuracy_value = _calculate_data_accuracy_value(inputs.or_count)
    full_compliance_doc_value = _calculate_compliance_documentation_value(
        inputs.annual_cases,
        inputs.compliance_documentation_value_per_case
    )

    # For Insights tier, use values directly (they already have correct capture rates)
    # For higher tiers, scale from Insights capture to tier capture
    if tier == ProductTier.INSIGHTS_ONLY:
        captured_unlocked_capacity = base_breakdown.unlocked_capacity_revenue
        captured_cancellation = base_breakdown.cancellation_protection
        captured_overtime = base_breakdown.overtime_savings
        captured_reporting = base_breakdown.reporting_cost_savings
    else:
        # Scale up from Insights capture to tier capture
        # Formula: (value / insights_rate) * tier_rate
        captured_unlocked_capacity = base_breakdown.unlocked_capacity_revenue  # 100% for all tiers
        captured_cancellation = (
            base_breakdown.cancellation_protection / insights_rates.cancellation_reduction
            * capture_rates.cancellation_reduction
        )
        insights_overtime_rate = (insights_rates.fcots_improvement + insights_rates.turnover_reduction) / 2
        tier_overtime_rate = (capture_rates.fcots_improvement + capture_rates.turnover_reduction) / 2
        captured_overtime = (
            base_breakdown.overtime_savings / insights_overtime_rate * tier_overtime_rate
        )
        captured_reporting = base_breakdown.reporting_cost_savings  # 100% for all tiers

    captured_data_accuracy = full_data_accuracy_value * capture_rates.data_accuracy
    captured_compliance_doc = full_compliance_doc_value * capture_rates.surgical_safety

    # Total annual benefit after capture rates
    annual_benefit = (
        captured_unlocked_capacity
        + captured_cancellation
        + captured_overtime
        + captured_reporting
        + captured_data_accuracy
        + captured_compliance_doc
    )

    # Calculate costs
    annual_cost = _calculate_tier_cost(inputs.or_count, tier, pricing)

    # Calculate Year 1 values with implementation delay
    # Insights portion uses 45-day delay factor
    insights_year1_factor = (365 - IMPLEMENTATION_DELAYS["insights"]) / 365
    addon_year1_factor = (365 - IMPLEMENTATION_DELAYS["or_dashboard"]) / 365

    # Determine which benefits come from Insights vs add-ons
    insights_benefit = (
        captured_unlocked_capacity  # Block util is Insights-driven
        + captured_reporting        # Reporting automation is Insights
    )

    # For tiers with add-ons, attribute incremental benefit to add-ons
    if tier == ProductTier.INSIGHTS_ONLY:
        year1_benefit = annual_benefit * insights_year1_factor
    else:
        # Insights-driven benefits use 45-day delay
        # Add-on driven benefits use 90-day delay
        addon_benefit = annual_benefit - insights_benefit
        year1_benefit = (insights_benefit * insights_year1_factor) + (addon_benefit * addon_year1_factor)

    # Year 1 cost includes implementation cost from inputs
    implementation_cost = inputs.implementation_cost
    year1_total_cost = annual_cost + implementation_cost

    # ROI and payback calculations - NOW INCLUDING IMPLEMENTATION COST
    # Net benefit for Year 1 (includes implementation cost)
    net_benefit = annual_benefit - year1_total_cost

    # ROI based on Year 1 total cost (including implementation)
    roi_percent = (net_benefit / year1_total_cost) * 100 if year1_total_cost > 0 else 0

    # Payback includes implementation delay before benefits start
    # Insights: 45 days, OR-Dashboard/Day-of Boards: 90 days
    if tier == ProductTier.INSIGHTS_ONLY:
        implementation_delay_months = IMPLEMENTATION_DELAYS["insights"] / 30
    else:
        # For tiers with add-ons, use the longer delay since full benefits require add-ons
        implementation_delay_months = IMPLEMENTATION_DELAYS["or_dashboard"] / 30

    # Payback considers total Year 1 cost including implementation
    if annual_benefit > 0:
        months_to_recover = year1_total_cost / (annual_benefit / 12)
        payback_months = implementation_delay_months + months_to_recover
    else:
        payback_months = 999

    # ===== LIFETIME VALUE CALCULATIONS =====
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

    # Build notes for transparency
    notes = []
    if implementation_cost > 0:
        notes.append(f"Year 1 includes ${implementation_cost:,.0f} implementation cost")
    if tier != ProductTier.INSIGHTS_ONLY:
        notes.append(f"Insights benefits begin after {IMPLEMENTATION_DELAYS['insights']} days")
        notes.append(f"Add-on benefits begin after {IMPLEMENTATION_DELAYS['or_dashboard']} days")

    return TieredScenarioResult(
        tier=tier,
        tier_label=TIER_LABELS[tier],
        annual_benefit=round(annual_benefit, 2),
        annual_cost=round(annual_cost, 2),
        net_benefit=round(net_benefit, 2),
        roi_percent=round(roi_percent, 1),
        payback_months=round(payback_months, 1),
        breakdown=TieredScenarioBreakdown(
            unlocked_capacity_revenue=round(captured_unlocked_capacity, 2),
            cancellation_protection=round(captured_cancellation, 2),
            overtime_savings=round(captured_overtime, 2),
            reporting_cost_savings=round(captured_reporting, 2),
            data_accuracy=round(captured_data_accuracy, 2),
            surgical_safety=round(captured_compliance_doc, 2),  # Now compliance documentation value
        ),
        capture_rates_applied=capture_rates,
        year1_benefit=round(year1_benefit, 2),
        year1_cost=round(year1_total_cost, 2),
        year1_net_benefit=round(year1_benefit - year1_total_cost, 2),
        # Lifetime value fields
        lifetime_benefit=round(lifetime_benefit, 2),
        lifetime_cost=round(lifetime_cost, 2),
        lifetime_net_benefit=round(lifetime_net_benefit, 2),
        lifetime_roi_percent=round(lifetime_roi_percent, 1),
        notes=notes,
    )


def _calculate_incremental_value(
    lower_tier_result: TieredScenarioResult,
    higher_tier_result: TieredScenarioResult,
    pricing: TierPricing,
    or_count: int,
) -> dict:
    """Calculate the incremental value of upgrading from one tier to the next."""
    incremental_benefit = higher_tier_result.annual_benefit - lower_tier_result.annual_benefit
    incremental_cost = higher_tier_result.annual_cost - lower_tier_result.annual_cost

    return {
        "incremental_annual_benefit": round(incremental_benefit, 2),
        "incremental_annual_cost": round(incremental_cost, 2),
        "incremental_net_benefit": round(incremental_benefit - incremental_cost, 2),
        "incremental_roi_percent": round((incremental_benefit - incremental_cost) / incremental_cost * 100, 1) if incremental_cost > 0 else 0,
    }


def calculate_tiered_roi(
    inputs: ROIInput,
    pricing: TierPricing | None = None,
) -> TieredROIResult:
    """
    Calculate ROI across all product tiers for all scenarios.

    This function:
    1. Calculates base (full potential) values using existing logic
    2. Applies capture rates for each tier
    3. Returns comparison across all tiers and scenarios

    Args:
        inputs: Validated ROI input parameters
        pricing: Optional custom pricing (uses defaults if not provided)

    Returns:
        TieredROIResult with results for all scenarios and tiers
    """
    if pricing is None:
        pricing = TierPricing()

    scenarios: dict[ScenarioType, TieredComparison] = {}

    for scenario_name in ["conservative", "realistic", "optimistic"]:
        # Get base calculation (full potential value)
        base_result = _calculate_single_scenario(inputs, scenario_name)

        # Calculate for each tier
        tier_results: dict[str, TieredScenarioResult] = {}
        for tier in ProductTier:
            tier_results[tier.value] = _calculate_tiered_scenario(
                inputs, scenario_name, tier, base_result, pricing
            )

        # Calculate incremental values
        incremental = {
            "or_dashboard": _calculate_incremental_value(
                tier_results[ProductTier.INSIGHTS_ONLY.value],
                tier_results[ProductTier.WITH_OR_DASHBOARD.value],
                pricing,
                inputs.or_count,
            ),
            "day_of_boards": _calculate_incremental_value(
                tier_results[ProductTier.WITH_OR_DASHBOARD.value],
                tier_results[ProductTier.WITH_DAY_OF_BOARDS.value],
                pricing,
                inputs.or_count,
            ),
        }

        scenarios[scenario_name] = TieredComparison(
            scenario_name=scenario_name,
            tiers=tier_results,
            incremental_value=incremental,
        )

    # Build summary across all tiers (using realistic scenario as reference)
    realistic = scenarios["realistic"]
    summary = {
        "realistic_scenario": {
            "insights_only_net": realistic.tiers[ProductTier.INSIGHTS_ONLY.value].net_benefit,
            "with_or_dashboard_net": realistic.tiers[ProductTier.WITH_OR_DASHBOARD.value].net_benefit,
            "with_day_of_boards_net": realistic.tiers[ProductTier.WITH_DAY_OF_BOARDS.value].net_benefit,
            "or_dashboard_incremental_value": realistic.incremental_value["or_dashboard"]["incremental_net_benefit"],
            "day_of_boards_incremental_value": realistic.incremental_value["day_of_boards"]["incremental_net_benefit"],
        },
        "or_count": inputs.or_count,
        "annual_costs": {
            "insights_only": inputs.or_count * pricing.insights_per_or,
            "with_or_dashboard": inputs.or_count * (pricing.insights_per_or + pricing.or_dashboard_per_or),
            "with_day_of_boards": inputs.or_count * (pricing.insights_per_or + pricing.or_dashboard_per_or + pricing.day_of_boards_per_or),
        },
    }

    return TieredROIResult(
        scenarios=scenarios,
        pricing=pricing,
        summary=summary,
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
