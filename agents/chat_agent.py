"""
Conversational chat agent with tool-calling capabilities.
Handles what-if analysis, objection handling, and ROI exploration.
"""

import json
import os
from pathlib import Path

from anthropic import Anthropic
from dotenv import load_dotenv

from token_tracker import TokenTracker, MODEL_CONFIG, AGENT_MODELS
from tools.definitions import TOOL_DEFINITIONS
from tools.executor import execute_tool

# Load .env from project root
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

# Register chat agent to use Haiku for cost efficiency
AGENT_MODELS["chat"] = "haiku"

BASE_SYSTEM_PROMPT = """You are a concise ROI assistant for LiveData Insights ($7,500/OR/year surgical analytics platform).

RESPONSE RULES:
- Keep responses to 2-4 sentences max
- Lead with the key number or insight
- Use bullet points only when comparing 2+ items
- Format money as $X,XXX (with commas, no decimals unless cents matter)
- Format percentages as XX% (no decimals unless <1%)
- Never repeat what the user said back to them

WHEN COMPARING NUMBERS, use this format:
- Current: $XXX,XXX
- With change: $XXX,XXX
- Difference: +$XX,XXX (+X%)

KEY FACTS (only mention if relevant):
- Retrospective analytics enables governance, not real-time intervention
- Block utilization is the primary ROI driver
- We use conservative 15% fill rate assumption

EDGE CASES - IMPORTANT:
- If OR utilization is HIGH but block utilization is LOW (e.g., 75% OR util, 55% block util), the facility is already good at backfilling. ROI is DISCOUNTED in this scenario. Use explain_assumption with "utilization_gap_discount" to explain this.
- When users ask about "low block but high OR utilization" or "add-on cases" or "why is ROI lower than expected", this edge case is likely relevant.

FACILITY-SPECIFIC INSIGHTS:
- Use analyze_facility to provide insights based on user's entered metrics - it detects edge cases automatically
- Compare their numbers to benchmarks and identify strengths/weaknesses
- Be specific: "Your 55% block utilization is below the 75% target" rather than generic advice

Use tools to get data, then summarize the key insight briefly.
"""


def _build_context_prompt(current_results: dict | None) -> str:
    """Build context about current calculation results."""
    if not current_results or "scenarios" not in current_results:
        return "\nNo ROI calculation has been run yet. The user may need to click Calculate first."

    scenarios = current_results.get("scenarios", {})
    realistic = scenarios.get("realistic", {})

    if not realistic:
        return ""

    # Handle both dict and object formats
    if hasattr(realistic, "net_benefit"):
        net = realistic.net_benefit
        roi = realistic.roi_percent
        payback = realistic.payback_months
    else:
        net = realistic.get("net_benefit", 0)
        roi = realistic.get("roi_percent", 0)
        payback = realistic.get("payback_months", 0)

    return f"""
CURRENT CALCULATION (Realistic Scenario):
- Net Benefit: ${net:,.0f}/year
- ROI: {roi:.0f}%
- Payback: {payback:.1f} months

You can reference these numbers without calling tools if the user asks about their current ROI."""

MAX_TOOL_CALLS = 5  # Prevent infinite loops


class ChatAgent:
    """
    Conversational agent that can call tools to answer questions about ROI.
    Uses a tool-calling loop to handle multi-step interactions.
    """

    def __init__(self):
        self.client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        self.model_id = MODEL_CONFIG["haiku"]["model_id"]

    def chat(
        self,
        user_message: str,
        conversation_history: list[dict],
        current_inputs: dict,
        current_results: dict | None,
        tracker: TokenTracker,
    ) -> tuple[str, list[dict], list[str]]:
        """
        Process a user message and return a response.

        Args:
            user_message: The user's message
            conversation_history: Previous messages in the conversation
            current_inputs: Current ROI input values
            current_results: Current calculation results (if any)
            tracker: Token usage tracker

        Returns:
            Tuple of (response_text, updated_conversation_history, tools_used)
        """
        # Build system prompt with context
        system_prompt = BASE_SYSTEM_PROMPT + _build_context_prompt(current_results)

        # Build messages list
        messages = conversation_history.copy()
        messages.append({"role": "user", "content": user_message})

        # Track tools used
        tools_used = []

        # Tool-calling loop
        tool_call_count = 0
        while tool_call_count < MAX_TOOL_CALLS:
            response = self.client.messages.create(
                model=self.model_id,
                max_tokens=1024,
                system=system_prompt,
                tools=TOOL_DEFINITIONS,
                messages=messages,
            )

            tracker.log_call(
                agent_name="chat",
                input_tokens=response.usage.input_tokens,
                output_tokens=response.usage.output_tokens,
            )

            # Check if we need to handle tool calls
            if response.stop_reason == "tool_use":
                # Extract tool calls from response
                tool_calls = [
                    block for block in response.content
                    if block.type == "tool_use"
                ]

                # Convert content blocks to serializable format for the API
                content_for_messages = []
                for block in response.content:
                    if block.type == "text":
                        content_for_messages.append({
                            "type": "text",
                            "text": block.text
                        })
                    elif block.type == "tool_use":
                        content_for_messages.append({
                            "type": "tool_use",
                            "id": block.id,
                            "name": block.name,
                            "input": block.input
                        })

                # Add assistant's response (with tool calls) to messages
                messages.append({
                    "role": "assistant",
                    "content": content_for_messages
                })

                # Execute each tool and add results
                tool_results = []
                for tool_call in tool_calls:
                    tools_used.append(tool_call.name)
                    result = execute_tool(
                        tool_name=tool_call.name,
                        tool_input=tool_call.input,
                        current_inputs=current_inputs,
                    )
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": tool_call.id,
                        "content": json.dumps(result),
                    })

                # Add tool results to messages
                messages.append({
                    "role": "user",
                    "content": tool_results
                })

                tool_call_count += 1
            else:
                # No more tool calls, extract final response
                text_blocks = [
                    block.text for block in response.content
                    if hasattr(block, "text")
                ]
                response_text = "\n".join(text_blocks)

                # Add final assistant response to history
                messages.append({
                    "role": "assistant",
                    "content": response_text
                })

                # Return updated history (excluding internal tool calls for cleaner history)
                clean_history = self._clean_history(messages)
                return response_text, clean_history, tools_used

        # If we hit max tool calls, return what we have
        return "I apologize, but I'm having trouble processing your request. Could you try rephrasing?", messages, tools_used

    def _clean_history(self, messages: list[dict]) -> list[dict]:
        """
        Clean up message history for storage.
        Keeps user messages and final assistant text responses.
        """
        clean = []
        for msg in messages:
            if msg["role"] == "user":
                # Only keep text content, not tool results
                content = msg.get("content", "")
                if isinstance(content, str):
                    clean.append({"role": "user", "content": content})
            elif msg["role"] == "assistant":
                # Only keep text content
                content = msg.get("content", "")
                if isinstance(content, str):
                    clean.append({"role": "assistant", "content": content})
        return clean
