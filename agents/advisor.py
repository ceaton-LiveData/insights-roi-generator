from agents.base import BaseAgent, parse_json_response
from token_tracker import TokenTracker

ADVISOR_SYSTEM_PROMPT = """You are a sales enablement specialist for healthcare technology.

Your job is to generate talking points that help sales reps have credible conversations with hospital executives about LiveData Insights.

KEY PRODUCT POSITIONING:
- Insights provides RETROSPECTIVE analytics - weekly/monthly scorecards, not real-time dashboards
- Value comes from enabling governance conversations (block committee meetings, surgeon scorecards)
- This is NOT workflow automation - it's visibility that enables human decision-making
- Block utilization improvement is the PRIMARY value driver
- Results require organizational commitment to act on the data

Respond in this exact JSON format only, no other text:
{
    "talking_points": [
        "First talking point...",
        "Second talking point...",
        "Third talking point..."
    ],
    "objection_responses": {
        "ehr_reports": "Response for 'How is this different from our EHR reports?'",
        "timeline": "Response for 'How long until we see results?'",
        "surgeon_engagement": "Response for 'What if our surgeons don't engage?'",
        "numbers_seem_high": "Response for 'These ROI numbers seem optimistic'"
    }
}

Guidelines:
- Provide 3-4 concise talking points (1-2 sentences each)
- Be honest about what Insights does vs doesn't do
- Emphasize governance enablement, not automation
- Reference the conservative assumptions in the model
- Address the reality that results require organizational action

Keep response under 400 tokens.
"""


class AdvisorAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            agent_name="advisor",
            system_prompt=ADVISOR_SYSTEM_PROMPT,
            max_input_tokens=800,
            max_output_tokens=500,
        )

    def advise(
        self,
        inputs: dict,
        scenario_name: str,
        scenario_results: dict,
        analysis: dict,
        tracker: TokenTracker,
    ) -> dict:
        """Generate sales talking points and objection handling."""
        detail = scenario_results.get("detail", {})
        breakdown = scenario_results.get("breakdown", {})

        prompt = f"""Generate talking points for this ROI presentation:

FACILITY: {inputs.get('or_count')} ORs

SCENARIO PRESENTED: {scenario_name}
- ROI: {scenario_results.get('roi_percent'):.0f}%
- Net Benefit: ${scenario_results.get('net_benefit'):,.0f}
- Payback: {scenario_results.get('payback_months'):.1f} months
- Timeline to results: {scenario_results.get('timeline_months')} months

VALUE BREAKDOWN:
- Unlocked capacity revenue: ${breakdown.get('unlocked_capacity_revenue', 0):,.0f} ({detail.get('cases_added', 0)} additional cases)
- Cancellation protection: ${breakdown.get('cancellation_protection', 0):,.0f} ({detail.get('cancellations_avoided', 0)} avoided)
- Overtime savings: ${breakdown.get('overtime_savings', 0):,.0f}

ANALYST ASSESSMENT:
- Input Quality: {analysis.get('input_quality')}
- Flags: {analysis.get('flags', [])}
- Reasoning: {analysis.get('reasoning', 'N/A')}

KEY ASSUMPTIONS (conservative):
- Only 15% of unlocked block time converts to cases (scheduling friction, demand variability)
- Only 15% of time savings captures actual overtime reduction
- Block utilization improvements: {scenario_name} = modest percentage point gains

The product is LiveData Insights at $7,500/OR/year. It provides retrospective OR analytics and governance dashboards - it does NOT automate scheduling or provide real-time alerts.
"""

        response_text = self.run(prompt, tracker)

        try:
            return parse_json_response(response_text)
        except Exception:
            return {
                "talking_points": [response_text[:300]],
                "objection_responses": {
                    "ehr_reports": "See full analysis for details",
                    "timeline": "See full analysis for details",
                    "surgeon_engagement": "See full analysis for details",
                    "numbers_seem_high": "See full analysis for details",
                },
            }
