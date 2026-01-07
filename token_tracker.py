"""
Simple token usage tracking for API calls.
"""

from schemas import AgentTokenUsage, TokenUsage

# Centralized model configuration
MODEL_CONFIG = {
    "sonnet": {
        "model_id": "claude-sonnet-4-20250514",
        "input_cost_per_1m": 3.00,
        "output_cost_per_1m": 15.00,
    },
    "haiku": {
        "model_id": "claude-haiku-4-5-20251001",
        "input_cost_per_1m": 0.80,
        "output_cost_per_1m": 4.00,
    },
}

# Which model each agent uses
AGENT_MODELS = {
    "analyst": "haiku",
    "narrator": "sonnet",
    "advisor": "sonnet",
    "chat": "haiku",  # Chat agent uses Haiku for cost efficiency
}


def get_model_id(agent_name: str) -> str:
    """Get the full model ID for an agent."""
    model_key = AGENT_MODELS.get(agent_name, "sonnet")
    return MODEL_CONFIG[model_key]["model_id"]


class TokenTracker:
    """Tracks API token usage and costs across multiple agent calls."""

    def __init__(self):
        self.calls: list[dict] = []

    def log_call(
        self, agent_name: str, input_tokens: int, output_tokens: int
    ) -> None:
        """
        Log a single API call.

        Args:
            agent_name: Name of the agent making the call
            input_tokens: Number of input tokens
            output_tokens: Number of output tokens
        """
        model_key = AGENT_MODELS.get(agent_name, "sonnet")
        config = MODEL_CONFIG[model_key]

        input_cost = (input_tokens / 1_000_000) * config["input_cost_per_1m"]
        output_cost = (output_tokens / 1_000_000) * config["output_cost_per_1m"]
        cost = input_cost + output_cost

        self.calls.append({
            "agent": agent_name,
            "model": model_key,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "cost_usd": cost,
        })

    def get_summary(self) -> TokenUsage:
        """
        Get summary of all tracked calls.

        Returns:
            TokenUsage with totals and per-agent breakdown
        """
        total_input = 0
        total_output = 0
        total_cost = 0.0
        by_agent: dict[str, AgentTokenUsage] = {}

        for call in self.calls:
            total_input += call["input_tokens"]
            total_output += call["output_tokens"]
            total_cost += call["cost_usd"]

            agent = call["agent"]
            if agent not in by_agent:
                by_agent[agent] = AgentTokenUsage(input_tokens=0, output_tokens=0)

            by_agent[agent] = AgentTokenUsage(
                input_tokens=by_agent[agent].input_tokens + call["input_tokens"],
                output_tokens=by_agent[agent].output_tokens + call["output_tokens"],
            )

        return TokenUsage(
            total_input=total_input,
            total_output=total_output,
            cost_usd=round(total_cost, 6),
            by_agent=by_agent,
        )

    def reset(self) -> None:
        """Clear all tracked calls."""
        self.calls = []
