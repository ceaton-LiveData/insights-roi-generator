"""
Pydantic models for ROI calculator input/output validation.
"""

import warnings
from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator


# --- Product Tier Models ---

class ProductTier(str, Enum):
    """Valid product configurations for tiered ROI calculations."""
    INSIGHTS_ONLY = "insights_only"
    WITH_OR_DASHBOARD = "with_or_dashboard"
    WITH_DAY_OF_BOARDS = "with_day_of_boards"


class TierPricing(BaseModel):
    """Pricing per OR per year for each product component."""
    insights_per_or: float = Field(default=7500, description="Insights cost per OR per year ($)")
    or_dashboard_per_or: float = Field(default=4500, description="OR-Dashboard cost per OR per year ($)")
    day_of_boards_per_or: float = Field(default=3000, description="Day-of Boards cost per OR per year ($)")


class CaptureRates(BaseModel):
    """Capture rates for each value driver at a given product tier."""
    block_utilization: float = Field(..., ge=0, le=1, description="Capture rate for block utilization value")
    cancellation_reduction: float = Field(..., ge=0, le=1, description="Capture rate for cancellation reduction value")
    fcots_improvement: float = Field(..., ge=0, le=1, description="Capture rate for FCOTS improvement value")
    turnover_reduction: float = Field(..., ge=0, le=1, description="Capture rate for turnover reduction value")
    reporting_automation: float = Field(..., ge=0, le=1, description="Capture rate for reporting automation value")
    data_accuracy: float = Field(..., ge=0, le=1, description="Capture rate for data accuracy value")
    surgical_safety: float = Field(default=0, ge=0, le=1, description="Capture rate for surgical safety value (Active Time Out)")


# --- Input Model ---

class ROIInput(BaseModel):
    """Input parameters for ROI calculation."""

    # Facility inputs
    or_count: int = Field(..., gt=0, description="Number of operating rooms")
    or_days_per_year: int = Field(default=250, gt=0, le=365)
    prime_time_minutes_per_or_per_day: int = Field(default=480, gt=0, le=1440)
    avg_case_total_minutes: int = Field(default=100, gt=0)
    annual_cases: int = Field(default=10000, gt=0, description="Total surgical cases per year")

    # Financial inputs
    or_cost_per_minute: float = Field(..., gt=0, description="OR cost per minute ($)")
    revenue_per_case: float = Field(..., gt=0, description="Revenue per surgical case ($)")
    overtime_capture_rate: float = Field(default=0.10, ge=0, le=1.0)  # Reduced from 30% - most time savings don't reduce actual OT
    capacity_to_cases_conversion: float = Field(default=0.60, ge=0, le=1.0)
    use_contribution_margin: bool = Field(default=False)
    contribution_margin_pct: float | None = Field(default=None, ge=0, le=100)

    # Baseline metrics (all required, percentages as 0-100)
    block_utilization_pct: float = Field(..., ge=0, le=100, description="Current block utilization %")
    prime_time_utilization_pct: float = Field(..., ge=0, le=100, description="Current prime time utilization %")
    fcots_pct: float = Field(..., ge=0, le=100, description="First Case On-Time Start %")
    median_turnover_minutes: float = Field(..., ge=0, description="Median turnover time in minutes")
    cancellation_rate_pct: float = Field(..., ge=0, le=100, description="Same-day cancellation rate %")

    # FTE/Reporting cost savings inputs
    reporting_hours_per_week: float = Field(default=5, ge=0, le=80, description="Hours per week spent on manual OR reporting")
    reporting_hourly_cost: float = Field(default=45, ge=0, description="Hourly cost of reporting staff ($)")

    # Contract and projection inputs
    contract_length_years: int = Field(default=3, ge=1, le=10, description="Contract length in years")
    benefit_retention_pct: float = Field(default=80, ge=0, le=100, description="Percentage of Year 1 benefits retained in subsequent years")
    implementation_cost: float = Field(default=0, ge=0, description="One-time Year 1 implementation costs ($)")

    # OR-Dashboard specific inputs
    compliance_documentation_value_per_case: float | None = Field(
        default=None,
        ge=0,
        le=50,
        description="Value per case from compliance documentation (Active Time Out). Combines time savings from automated documentation + risk mitigation from improved checklist compliance. Default: $15/case if not specified."
    )

    # Tier pricing (allows sales to adjust per-facility)
    insights_price_per_or: float = Field(default=7500, ge=0, description="Insights cost per OR per year ($)")
    or_dashboard_price_per_or: float = Field(default=4500, ge=0, description="OR-Dashboard add-on cost per OR per year ($)")
    day_of_boards_price_per_or: float = Field(default=3000, ge=0, description="Day-of Boards add-on cost per OR per year ($)")

    @field_validator("or_cost_per_minute")
    @classmethod
    def warn_or_cost_outside_benchmark(cls, v: float) -> float:
        if v < 36 or v > 62:
            warnings.warn(
                f"or_cost_per_minute={v} is outside typical range ($36-62, JAMA Surgery 2018). "
                "Verify this value is correct for your facility.",
                UserWarning
            )
        return v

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

    @model_validator(mode="after")
    def validate_contribution_margin(self):
        if self.use_contribution_margin and self.contribution_margin_pct is None:
            raise ValueError(
                "contribution_margin_pct is required when use_contribution_margin is True"
            )
        return self


# --- Output Models ---

class ScenarioBreakdown(BaseModel):
    """Breakdown of benefit sources for a scenario."""
    unlocked_capacity_revenue: float = Field(..., description="Revenue from cases added via unlocked capacity ($)")
    cancellation_protection: float = Field(..., description="Protected revenue from reduced cancellations ($)")
    overtime_savings: float = Field(..., description="Savings from reduced overtime ($)")
    reporting_cost_savings: float = Field(default=0, description="Savings from reduced manual reporting ($)")
    data_accuracy: float = Field(default=0, description="Savings from automated timestamp capture ($)")


class ScenarioDetail(BaseModel):
    """Detailed metrics for a scenario."""
    hours_unlocked: float = Field(..., description="Hours of capacity unlocked per year")
    cases_added: int = Field(..., description="Number of additional cases per year")
    cancellations_avoided: int = Field(..., description="Number of cancellations avoided per year")


class ScenarioAssumptions(BaseModel):
    """Assumptions used for a specific scenario - explains what differs between scenarios."""
    # Primary drivers
    block_utilization_improvement_pp: float = Field(..., description="Block utilization improvement in percentage points")
    block_utilization_improvement_pp_applied: float = Field(..., description="Actual improvement after caps/scaling")
    cancellation_rate_reduction_pct: float = Field(..., description="Cancellation rate reduction as % of current rate")
    cancellation_rate_reduction_pct_applied: float = Field(..., description="Actual reduction after scaling")

    # Secondary drivers
    fcots_improvement_pp: float = Field(..., description="FCOTS improvement in percentage points")
    fcots_improvement_pp_applied: float = Field(..., description="Actual improvement after scaling")
    turnover_reduction_min: float = Field(..., description="Turnover time reduction in minutes")
    turnover_reduction_min_applied: float = Field(..., description="Actual reduction after scaling")

    # Timeline and context
    timeline_months: int = Field(..., description="Expected months to achieve these results")
    scenario_description: str = Field(..., description="What drives this scenario's assumptions")

    # Scaling factors applied (for transparency)
    utilization_gap_discount: float = Field(default=1.0, description="Discount applied due to OR/block util gap (1.0 = no discount)")
    notes: list[str] = Field(default_factory=list, description="Explanations of any caps or scaling applied")


class MetricsSnapshot(BaseModel):
    """Metrics values at a point in time."""
    block_utilization_pct: float
    prime_time_utilization_pct: float
    fcots_pct: float
    median_turnover_minutes: float
    cancellation_rate_pct: float


class ScenarioResult(BaseModel):
    """Results for a single scenario (conservative/realistic/optimistic)."""
    annual_benefit: float = Field(..., description="Total annual benefit ($)")
    annual_cost: float = Field(..., description="Annual LiveData Insights cost ($)")
    net_benefit: float = Field(..., description="Annual benefit minus cost ($)")
    roi_percent: float = Field(..., description="Return on investment %")
    payback_months: float = Field(..., description="Months to recoup investment")
    timeline_months: int = Field(..., description="Expected months to achieve results")
    scenario_description: str = Field(..., description="Description of scenario assumptions")
    breakdown: ScenarioBreakdown
    detail: ScenarioDetail
    metrics_before: MetricsSnapshot
    metrics_after: MetricsSnapshot
    # Scenario assumptions - explains what differs between scenarios
    assumptions: "ScenarioAssumptions" = Field(..., description="Assumptions and scaling applied for this scenario")
    # Lifetime value fields
    lifetime_benefit: float = Field(default=0, description="Total benefit over contract length ($)")
    lifetime_cost: float = Field(default=0, description="Total cost over contract length ($)")
    lifetime_net_benefit: float = Field(default=0, description="Net benefit over contract length ($)")
    lifetime_roi_percent: float = Field(default=0, description="ROI over contract length %")


class CalculateResponse(BaseModel):
    """Response from /calculate endpoint."""
    scenarios: dict[Literal["conservative", "realistic", "optimistic"], ScenarioResult]
    inputs_used: dict = Field(..., description="Echo of key input values")
    benchmarks_used: dict = Field(..., description="Benchmark values applied")
    tiered_results: "TieredROIResult | None" = Field(default=None, description="Tiered product comparison if requested")


class AgentTokenUsage(BaseModel):
    """Token usage for a single agent."""
    input_tokens: int
    output_tokens: int


class TokenUsage(BaseModel):
    """Token usage summary for /analyze endpoint."""
    total_input: int
    total_output: int
    cost_usd: float
    by_agent: dict[str, AgentTokenUsage]


class AnalysisResult(BaseModel):
    """Analysis output from analyst agent."""
    input_quality: Literal["good", "warning", "poor"]
    flags: list[str] = Field(default_factory=list)
    recommended_scenario: Literal["conservative", "realistic", "optimistic"]


class AnalyzeResponse(BaseModel):
    """Response from /analyze endpoint."""
    analysis: AnalysisResult
    narrative: str = Field(..., description="Customer-facing summary")
    talking_points: list[str] = Field(..., description="Sales talking points")
    token_usage: TokenUsage


# --- Tiered Product Models ---

class TieredScenarioBreakdown(BaseModel):
    """Breakdown of benefit sources for a tier, showing base and captured values."""
    unlocked_capacity_revenue: float = Field(..., description="Captured revenue from unlocked capacity ($)")
    cancellation_protection: float = Field(..., description="Captured revenue from reduced cancellations ($)")
    overtime_savings: float = Field(..., description="Captured savings from reduced overtime ($)")
    reporting_cost_savings: float = Field(default=0, description="Captured savings from reduced manual reporting ($)")
    data_accuracy: float = Field(default=0, description="Captured savings from automated timestamp capture ($)")
    surgical_safety: float = Field(default=0, description="Compliance documentation value from Active Time Out: time savings + risk mitigation ($)")


class TieredScenarioResult(BaseModel):
    """Results for one product tier within a scenario."""
    tier: ProductTier
    tier_label: str = Field(..., description="Human-readable tier name")
    annual_benefit: float = Field(..., description="Total annual benefit after capture rates ($)")
    annual_cost: float = Field(..., description="Annual product cost for this tier ($)")
    net_benefit: float = Field(..., description="Year 1 net benefit (annual benefit - annual cost - implementation cost) ($)")
    roi_percent: float = Field(..., description="Year 1 return on investment % (based on total Year 1 cost)")
    payback_months: float = Field(..., description="Months to recoup Year 1 investment (includes implementation)")
    breakdown: TieredScenarioBreakdown
    capture_rates_applied: CaptureRates
    year1_benefit: float = Field(..., description="Year 1 benefit after implementation delay ($)")
    year1_cost: float = Field(..., description="Year 1 cost including implementation ($)")
    year1_net_benefit: float = Field(..., description="Year 1 net benefit ($)")
    # Lifetime value fields
    lifetime_benefit: float = Field(default=0, description="Total benefit over contract period ($)")
    lifetime_cost: float = Field(default=0, description="Total cost over contract period including implementation ($)")
    lifetime_net_benefit: float = Field(default=0, description="Net benefit over contract period ($)")
    lifetime_roi_percent: float = Field(default=0, description="ROI over contract period (%)")
    notes: list[str] = Field(default_factory=list, description="Implementation timing and other notes")


class TieredComparison(BaseModel):
    """Comparison across all product tiers for a single scenario."""
    scenario_name: Literal["conservative", "realistic", "optimistic"]
    tiers: dict[str, TieredScenarioResult] = Field(..., description="Results by tier (insights_only, with_or_dashboard, with_day_of_boards)")
    incremental_value: dict[str, dict] = Field(..., description="Incremental value of each add-on product")


class TieredROIResult(BaseModel):
    """Full tiered ROI results across all scenarios."""
    scenarios: dict[Literal["conservative", "realistic", "optimistic"], TieredComparison]
    pricing: TierPricing
    summary: dict = Field(..., description="Summary stats across tiers")
