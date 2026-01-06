from agents.base import BaseAgent
from token_tracker import TokenTracker

NARRATOR_SYSTEM_PROMPT = """You are a healthcare ROI specialist writing for hospital executives.

Your job is to explain ROI results in clear, credible business language.

Key product positioning:
- LiveData Insights provides RETROSPECTIVE analytics, not real-time intervention
- Value comes from enabling governance conversations and data-driven decisions
- Block utilization improvement is the primary value driver
- The tool provides visibility that enables action, not automation

Guidelines:
- Lead with the bottom line (net benefit, payback period)
- Explain the TWO primary value drivers:
  1. Unlocked capacity from block utilization improvement (enables governance)
  2. Cancellation protection from pattern visibility
- Mention overtime savings as a secondary benefit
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
    ) -> str:
        """Generate customer-facing narrative for the selected scenario."""
        breakdown = scenario_results.get("breakdown", {})
        detail = scenario_results.get("detail", {})
        metrics_before = scenario_results.get("metrics_before", {})
        metrics_after = scenario_results.get("metrics_after", {})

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

FINANCIAL RESULTS
- Annual Benefit: ${scenario_results.get('annual_benefit'):,.0f}
- Annual Cost: ${scenario_results.get('annual_cost'):,.0f}
- Net Benefit: ${scenario_results.get('net_benefit'):,.0f}
- ROI: {scenario_results.get('roi_percent'):.0f}%
- Payback: {scenario_results.get('payback_months'):.1f} months

BENEFIT BREAKDOWN
- Unlocked Capacity Revenue: ${breakdown.get('unlocked_capacity_revenue', 0):,.0f}
- Cancellation Protection: ${breakdown.get('cancellation_protection', 0):,.0f}
- Overtime Savings: ${breakdown.get('overtime_savings', 0):,.0f}
"""

        return self.run(prompt, tracker)
