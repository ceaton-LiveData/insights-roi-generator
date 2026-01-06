import json
import os
import re
from pathlib import Path

from anthropic import Anthropic
from dotenv import load_dotenv

from token_tracker import TokenTracker, get_model_id


def parse_json_response(response_text: str) -> dict:
    """Parse JSON from response, handling markdown code blocks."""
    cleaned = response_text.strip()
    cleaned = re.sub(r"^```json\s*", "", cleaned)
    cleaned = re.sub(r"^```\s*", "", cleaned)
    cleaned = re.sub(r"\s*```$", "", cleaned)

    return json.loads(cleaned)

# Load .env from project root explicitly
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(dotenv_path=env_path)


class BaseAgent:
    def __init__(
        self,
        agent_name: str,
        system_prompt: str,
        max_input_tokens: int = 1000,
        max_output_tokens: int = 500,
    ):
        self.agent_name = agent_name
        self.system_prompt = system_prompt
        self.max_input_tokens = max_input_tokens
        self.max_output_tokens = max_output_tokens
        self.model_id = get_model_id(agent_name)
        self.client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    def run(self, user_prompt: str, tracker: TokenTracker) -> str:
        """
        Execute the agent with the given prompt.
        Logs token usage to tracker.
        Returns the response text.
        """
        response = self.client.messages.create(
            model=self.model_id,
            max_tokens=self.max_output_tokens,
            system=self.system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
        )

        tracker.log_call(
            agent_name=self.agent_name,
            input_tokens=response.usage.input_tokens,
            output_tokens=response.usage.output_tokens,
        )

        return response.content[0].text
