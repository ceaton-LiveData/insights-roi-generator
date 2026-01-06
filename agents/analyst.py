from agents.base import BaseAgent, parse_json_response
from token_tracker import TokenTracker

ANALYST_SYSTEM_PROMPT = """You are an OR efficiency analyst. Your job is to:
1. Assess the quality of the input metrics
2. Flag any values that seem unusual or concerning
3. Recommend which scenario (conservative, realistic, optimistic) is most appropriate

Respond in this exact JSON format only, no other text:
{
    "input_quality": "good" | "fair" | "poor",
    "flags": ["list of concerns if any"],
    "recommended_scenario": "conservative" | "realistic" | "optimistic",
    "reasoning": "1-2 sentences explaining your recommendation"
}

Guidelines for assessing inputs:
- Block utilization below 50% = major opportunity; above 75% = limited upside
- Cancellation rate above 10% = high opportunity; below 4% = already excellent
- FCOTS below 60% = poor, room to improve; above 85% = excellent
- Turnover above 40 min = concerning; below 25 min = excellent

Scenario recommendations:
- Conservative: Poor data quality, skeptical leadership, no governance process, or metrics already near benchmark
- Realistic: Decent data, some executive support, willing to implement scorecard reviews
- Optimistic: Strong data, engaged surgeons, active block committee, clear executive sponsorship

Keep response under 200 tokens.
"""


class AnalystAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            agent_name="analyst",
            system_prompt=ANALYST_SYSTEM_PROMPT,
            max_input_tokens=800,
            max_output_tokens=600,
        )

    def analyze(self, inputs: dict, tracker: TokenTracker) -> dict:
        """Analyze inputs and return assessment."""
        prompt = f"""Analyze these OR metrics and provide your assessment:

Facility: {inputs.get('or_count')} ORs
Block Utilization: {inputs.get('block_utilization_pct')}%
Prime Time Utilization: {inputs.get('prime_time_utilization_pct')}%
FCOTS: {inputs.get('fcots_pct')}%
Median Turnover: {inputs.get('median_turnover_minutes')} minutes
Cancellation Rate: {inputs.get('cancellation_rate_pct')}%
"""

        response_text = self.run(prompt, tracker)

        try:
            return parse_json_response(response_text)
        except Exception:
            return {
                "input_quality": "fair",
                "flags": ["Could not parse agent response"],
                "recommended_scenario": "realistic",
                "reasoning": response_text[:200],
            }
