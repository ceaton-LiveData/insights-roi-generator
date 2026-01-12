from agents.base import BaseAgent
from token_tracker import TokenTracker

NARRATOR_SYSTEM_PROMPT = """You are a healthcare ROI specialist writing for hospital executives.

Your job is to explain ROI results in clear, credible business language.

Key product positioning:
- LiveData Insights ($7,500/OR) provides RETROSPECTIVE analytics, not real-time intervention
- Value comes from enabling governance conversations and data-driven decisions
- Block utilization improvement is the primary value driver (100% captured by Insights)
- Cancellation protection is partially captured (45%) - Insights shows patterns but can't prevent same-day cancellations
- Adding OR-Dashboard (+$4,500/OR) and Day-of Boards (+$3,000/OR) increases capture rates significantly

Product tiers and capture rates:
- Insights Only: 45% cancellation, 40% FCOTS/turnover (retrospective only)
- With OR-Dashboard: 45% cancellation, 50% FCOTS/turnover, plus compliance documentation value
- With Day-of Boards: 95% cancellation, 90% FCOTS, 85% turnover (real-time intervention)

Guidelines:
- Lead with the bottom line (net benefit, payback period) for Insights Only
- Explain the TWO primary value drivers:
  1. Unlocked capacity from block utilization improvement (enables governance)
  2. Cancellation protection from pattern visibility (45% capture rate for Insights alone)
- Mention that adding OR-Dashboard and Day-of Boards can significantly increase value capture
- Be honest about the timeline to results
- Keep it to 2-3 short paragraphs
- Be confident but not hyperbolic
- Do not use bullet points
- Do not mention that you are an AI

Write in second person ("your facility", "your ORs").
"""


class NarratorAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            agent_name="narrator",
            system_prompt=NARRATOR_SYSTEM_PROMPT,
            max_input_tokens=1000,
            max_output_tokens=600,
        )

    def narrate(
        self,
        inputs: dict,
        scenario_name: str,
        scenario_results: dict,
        tracker: TokenTracker,
        tiered_results: dict = None,
    ) -> str:
        """Generate customer-facing narrative for the selected scenario."""
        breakdown = scenario_results.get("breakdown", {})
        detail = scenario_results.get("detail", {})
        metrics_before = scenario_results.get("metrics_before", {})
        metrics_after = scenario_results.get("metrics_after", {})

        # Build tiered comparison section if available
        tiered_section = ""
        if tiered_results and "scenarios" in tiered_results:
            tier_data = tiered_results["scenarios"].get(scenario_name, {}).get("tiers", {})
            if tier_data:
                insights = tier_data.get("insights_only", {})
                with_dashboard = tier_data.get("with_or_dashboard", {})
                full_suite = tier_data.get("with_day_of_boards", {})
                tiered_section = f"""

PRODUCT TIER COMPARISON (same scenario)
- Insights Only: ${insights.get('annual_benefit', 0):,.0f} benefit, ${insights.get('annual_cost', 0):,.0f} cost, {insights.get('roi_percent', 0):.0f}% ROI
- With OR-Dashboard: ${with_dashboard.get('annual_benefit', 0):,.0f} benefit, ${with_dashboard.get('annual_cost', 0):,.0f} cost, {with_dashboard.get('roi_percent', 0):.0f}% ROI
- Full Suite (Day-of Boards): ${full_suite.get('annual_benefit', 0):,.0f} benefit, ${full_suite.get('annual_cost', 0):,.0f} cost, {full_suite.get('roi_percent', 0):.0f}% ROI

NOTE: The figures above show Insights Only. Adding Day-of Boards increases cancellation capture from 45% to 95%."""

        prompt = f"""Write a summary for this ROI analysis:

FACILITY
- {inputs.get('or_count')} operating rooms
- Current block utilization: {metrics_before.get('block_utilization_pct')}%
- Current cancellation rate: {metrics_before.get('cancellation_rate_pct')}%
- Current FCOTS: {metrics_before.get('fcots_pct')}%
- Current turnover time: {metrics_before.get('median_turnover_minutes')} minutes

SCENARIO: {scenario_name.upper()}
Timeline: {scenario_results.get('timeline_months')} months
Description: {scenario_results.get('scenario_description')}

PROJECTED IMPROVEMENTS
- Block utilization: {metrics_before.get('block_utilization_pct')}% -> {metrics_after.get('block_utilization_pct')}%
- Cancellation rate: {metrics_before.get('cancellation_rate_pct')}% -> {metrics_after.get('cancellation_rate_pct')}%
- FCOTS: {metrics_before.get('fcots_pct')}% -> {metrics_after.get('fcots_pct')}%
- Turnover time: {metrics_before.get('median_turnover_minutes')} -> {metrics_after.get('median_turnover_minutes')} minutes

VALUE CREATION
- Hours of capacity unlocked: {detail.get('hours_unlocked', 0):.0f} hours/year
- Additional cases enabled: {detail.get('cases_added', 0)} cases/year
- Cancellations avoided: {detail.get('cancellations_avoided', 0)}/year

FINANCIAL RESULTS (Insights Only)
- Annual Benefit: ${scenario_results.get('annual_benefit'):,.0f}
- Annual Cost: ${scenario_results.get('annual_cost'):,.0f}
- Net Benefit: ${scenario_results.get('net_benefit'):,.0f}
- ROI: {scenario_results.get('roi_percent'):.0f}%
- Payback: {scenario_results.get('payback_months'):.1f} months

BENEFIT BREAKDOWN (Insights Only - with capture rates applied)
- Unlocked Capacity Revenue: ${breakdown.get('unlocked_capacity_revenue', 0):,.0f} (100% captured)
- Cancellation Protection: ${breakdown.get('cancellation_protection', 0):,.0f} (45% capture rate)
- Overtime Savings: ${breakdown.get('overtime_savings', 0):,.0f} (40% capture rate)
{tiered_section}
"""

        return self.run(prompt, tracker)
