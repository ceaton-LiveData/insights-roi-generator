from typing import Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from agents.analyst import AnalystAgent
from agents.advisor import AdvisorAgent
from agents.chat_agent import ChatAgent
from agents.narrator import NarratorAgent
from agents.pitch_agent import PitchAgent
from benchmarks import BENCHMARKS
from calculator import calculate_roi
from schemas import CalculateResponse, ROIInput
from token_tracker import TokenTracker


# Request/Response models for chat endpoint
class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str
    conversation_history: list[ChatMessage] = []
    current_inputs: dict
    current_results: Optional[dict] = None


class ChatResponse(BaseModel):
    response: str
    conversation_history: list[ChatMessage]
    token_usage: dict
    tools_used: list[str] = []


class PitchRequest(BaseModel):
    audience: str  # cfo, ceo, coo, cno, chief_of_staff, or_manager
    current_inputs: dict
    current_results: Optional[dict] = None


class PitchResponse(BaseModel):
    pitch: str
    audience: str
    audience_title: str
    tools_used: list[str]
    token_usage: dict


app = FastAPI(
    title="Insights ROI Generator",
    description="Calculate ROI for LiveData Insights product",
    version="0.1.0",
)

# CORS middleware for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "https://insights-roi-generator.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/calculate", response_model=CalculateResponse)
def calculate(inputs: ROIInput):
    """
    Calculate ROI for all 3 scenarios.
    Pure math - no LLM calls - instant response.
    """
    return calculate_roi(inputs)


@app.get("/benchmarks")
def get_benchmarks():
    """Return industry benchmarks with sources for transparency."""
    return BENCHMARKS


@app.post("/analyze")
def analyze(inputs: ROIInput):
    """
    Run ROI calculation + 3 agents for full analysis.
    Returns narrative, talking points, and token usage.
    """
    tracker = TokenTracker()

    calc_result = calculate_roi(inputs)

    analyst = AnalystAgent()
    narrator = NarratorAgent()
    advisor = AdvisorAgent()

    inputs_dict = inputs.model_dump()
    analysis = analyst.analyze(inputs_dict, tracker)

    recommended = analysis.get("recommended_scenario", "realistic")
    scenario_results = calc_result.scenarios[recommended].model_dump()

    narrative = narrator.narrate(inputs_dict, recommended, scenario_results, tracker)
    advice = advisor.advise(inputs_dict, recommended, scenario_results, analysis, tracker)

    return {
        "scenarios": calc_result.scenarios,
        "inputs_used": calc_result.inputs_used,
        "benchmarks_used": calc_result.benchmarks_used,
        "analysis": analysis,
        "recommended_scenario": recommended,
        "narrative": narrative,
        "talking_points": advice.get("talking_points", []),
        "objection_responses": advice.get("objection_responses", {}),
        "key_assumptions": advice.get("key_assumptions_to_mention", []),
        "token_usage": tracker.get_summary(),
    }


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    """
    Conversational chat endpoint with tool-calling agent.
    Handles what-if questions, objection responses, and ROI exploration.
    """
    try:
        tracker = TokenTracker()
        chat_agent = ChatAgent()

        # Convert history to dict format
        history = [{"role": msg.role, "content": msg.content} for msg in request.conversation_history]

        response_text, updated_history, tools_used = chat_agent.chat(
            user_message=request.message,
            conversation_history=history,
            current_inputs=request.current_inputs,
            current_results=request.current_results,
            tracker=tracker,
        )

        # Convert history back to ChatMessage format
        history_response = [ChatMessage(role=msg["role"], content=msg["content"]) for msg in updated_history]

        return ChatResponse(
            response=response_text,
            conversation_history=history_response,
            token_usage=tracker.get_summary().model_dump(),
            tools_used=tools_used,
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        # Return error as a response rather than crashing
        return ChatResponse(
            response=f"Sorry, I encountered an error: {str(e)}",
            conversation_history=[],
            token_usage={"total_input": 0, "total_output": 0, "cost_usd": 0, "by_agent": {}},
        )


@app.get("/pitch/audiences")
def get_pitch_audiences():
    """Return available audience options for pitch preparation."""
    return PitchAgent.get_available_audiences()


@app.post("/pitch", response_model=PitchResponse)
def prepare_pitch(request: PitchRequest):
    """
    Prepare an audience-specific pitch using agentic workflow.
    Autonomously gathers facility data, opportunities, and objection responses,
    then synthesizes into a meeting prep cheat sheet.
    """
    try:
        tracker = TokenTracker()
        pitch_agent = PitchAgent()

        pitch_content, tools_used = pitch_agent.prepare_pitch(
            audience=request.audience,
            current_inputs=request.current_inputs,
            current_results=request.current_results,
            tracker=tracker,
        )

        audiences = PitchAgent.get_available_audiences()
        audience_title = audiences.get(request.audience, request.audience)

        return PitchResponse(
            pitch=pitch_content,
            audience=request.audience,
            audience_title=audience_title,
            tools_used=tools_used,
            token_usage=tracker.get_summary().model_dump(),
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        return PitchResponse(
            pitch=f"Error preparing pitch: {str(e)}",
            audience=request.audience,
            audience_title=request.audience,
            tools_used=[],
            token_usage={"total_input": 0, "total_output": 0, "cost_usd": 0, "by_agent": {}},
        )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8100, reload=True)
