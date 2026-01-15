import time
from datetime import datetime
from typing import Optional

from fastapi import FastAPI, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from agents.analyst import AnalystAgent
from agents.advisor import AdvisorAgent
from agents.chat_agent import ChatAgent
from agents.narrator import NarratorAgent
from agents.pitch_agent import PitchAgent
from agents.review_agent import ReviewAgent
from benchmarks import BENCHMARKS
from calculator import calculate_roi, calculate_tiered_roi
from database import init_database, UsageLogger
from schemas import CalculateResponse, ROIInput, TierPricing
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
    focus_areas: Optional[list[str]] = None  # List of: surgeon_governance, cancellations, fcots, overtime, executive_visibility, general_efficiency
    product_tier: Optional[str] = "insights_only"  # insights_only, with_or_dashboard, with_day_of_boards
    current_inputs: dict
    current_results: Optional[dict] = None


class PitchResponse(BaseModel):
    pitch: str
    audience: str
    audience_title: str
    product_tier: str
    product_tier_label: str
    focus_areas: Optional[list[str]] = None
    focus_area_labels: Optional[list[str]] = None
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


@app.on_event("startup")
async def startup_event():
    """Initialize database on startup."""
    init_database()


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/calculate", response_model=CalculateResponse)
def calculate(
    inputs: ROIInput,
    include_tiers: bool = False,
    x_session_id: Optional[str] = Header(None),
    user_agent: Optional[str] = Header(None)
):
    """
    Calculate ROI for all 3 scenarios.
    Pure math - no LLM calls - instant response.

    Args:
        inputs: ROI calculation inputs
        include_tiers: If True, includes tiered product comparison (Insights, OR-Dashboard, Day-of Boards)
    """
    start_time = time.time()

    # Update session activity
    if x_session_id:
        UsageLogger.log_session(x_session_id, user_agent=user_agent)

    result = calculate_roi(inputs)

    # Add tiered results if requested
    if include_tiers:
        # Create pricing from input fields (allows sales to adjust)
        pricing = TierPricing(
            insights_per_or=inputs.insights_price_per_or,
            or_dashboard_per_or=inputs.or_dashboard_price_per_or,
            day_of_boards_per_or=inputs.day_of_boards_price_per_or,
        )
        tiered_results = calculate_tiered_roi(inputs, pricing=pricing)
        result.tiered_results = tiered_results

    # Log the calculation
    response_time_ms = int((time.time() - start_time) * 1000)
    realistic = result.scenarios.get("realistic")
    results_summary = {
        "realistic_net_benefit": realistic.net_benefit if realistic else 0,
        "realistic_roi_percent": realistic.roi_percent if realistic else 0,
        "include_tiers": include_tiers,
    }
    UsageLogger.log_calculate(
        session_id=x_session_id,
        inputs=inputs.model_dump(),
        results_summary=results_summary,
        response_time_ms=response_time_ms
    )

    return result


@app.get("/benchmarks")
def get_benchmarks():
    """Return industry benchmarks with sources for transparency."""
    return BENCHMARKS


@app.post("/analyze")
def analyze(
    inputs: ROIInput,
    x_session_id: Optional[str] = Header(None),
    user_agent: Optional[str] = Header(None)
):
    """
    Run ROI calculation + 3 agents for full analysis.
    Returns narrative, talking points, and token usage.
    """
    start_time = time.time()

    # Update session activity
    if x_session_id:
        UsageLogger.log_session(x_session_id, user_agent=user_agent)

    tracker = TokenTracker()

    calc_result = calculate_roi(inputs)

    # Calculate tiered results for product comparison
    pricing = TierPricing(
        insights_per_or=inputs.insights_price_per_or,
        or_dashboard_per_or=inputs.or_dashboard_price_per_or,
        day_of_boards_per_or=inputs.day_of_boards_price_per_or,
    )
    tiered_results = calculate_tiered_roi(inputs, pricing=pricing)

    analyst = AnalystAgent()
    narrator = NarratorAgent()
    advisor = AdvisorAgent()

    inputs_dict = inputs.model_dump()
    analysis = analyst.analyze(inputs_dict, tracker)

    recommended = analysis.get("recommended_scenario", "realistic")
    scenario_results = calc_result.scenarios[recommended].model_dump()

    # Convert tiered_results to dict for narrator
    tiered_dict = tiered_results.model_dump() if tiered_results else None
    narrative = narrator.narrate(inputs_dict, recommended, scenario_results, tracker, tiered_dict)
    advice = advisor.advise(inputs_dict, recommended, scenario_results, analysis, tracker)

    response_time_ms = int((time.time() - start_time) * 1000)

    # Log the analyze request with token usage
    UsageLogger.log_analyze(
        session_id=x_session_id,
        or_count=inputs.or_count,
        recommended_scenario=recommended,
        response_time_ms=response_time_ms,
        token_usage=tracker.get_summary().model_dump()
    )

    return {
        "scenarios": calc_result.scenarios,
        "inputs_used": calc_result.inputs_used,
        "benchmarks_used": calc_result.benchmarks_used,
        "tiered_results": tiered_results,
        "analysis": analysis,
        "recommended_scenario": recommended,
        "narrative": narrative,
        "talking_points": advice.get("talking_points", []),
        "objection_responses": advice.get("objection_responses", {}),
        "key_assumptions": advice.get("key_assumptions_to_mention", []),
        "token_usage": tracker.get_summary(),
    }


@app.post("/chat", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    x_session_id: Optional[str] = Header(None),
    user_agent: Optional[str] = Header(None)
):
    """
    Conversational chat endpoint with tool-calling agent.
    Handles what-if questions, objection responses, and ROI exploration.
    """
    start_time = time.time()

    # Update session activity
    if x_session_id:
        UsageLogger.log_session(x_session_id, user_agent=user_agent)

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

        response_time_ms = int((time.time() - start_time) * 1000)

        # Log the chat interaction
        UsageLogger.log_chat(
            session_id=x_session_id,
            user_message=request.message,
            agent_response=response_text,
            tools_used=tools_used,
            response_time_ms=response_time_ms,
            token_usage=tracker.get_summary().model_dump(),
            facility_profile={
                "or_count": request.current_inputs.get("or_count"),
                "block_utilization_pct": request.current_inputs.get("block_utilization_pct"),
                "cancellation_rate_pct": request.current_inputs.get("cancellation_rate_pct"),
            }
        )

        return ChatResponse(
            response=response_text,
            conversation_history=history_response,
            token_usage=tracker.get_summary().model_dump(),
            tools_used=tools_used,
        )
    except Exception as e:
        import traceback
        traceback.print_exc()

        response_time_ms = int((time.time() - start_time) * 1000)

        # Log the error
        UsageLogger.log_endpoint(
            session_id=x_session_id,
            endpoint="/chat",
            request_summary={"message_preview": request.message[:100]},
            response_time_ms=response_time_ms,
            success=False,
            error_message=str(e)
        )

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


@app.get("/pitch/focus-areas")
def get_pitch_focus_areas():
    """Return available focus area options for pitch customization."""
    return PitchAgent.get_available_focus_areas()


@app.get("/pitch/tiers")
def get_pitch_tiers():
    """Return available product tier options for pitch preparation."""
    return PitchAgent.get_available_tiers()


@app.post("/pitch", response_model=PitchResponse)
def prepare_pitch(
    request: PitchRequest,
    x_session_id: Optional[str] = Header(None),
    user_agent: Optional[str] = Header(None)
):
    """
    Prepare an audience-specific pitch using agentic workflow.
    Autonomously gathers facility data, opportunities, and objection responses,
    then synthesizes into a meeting prep cheat sheet.
    """
    start_time = time.time()

    # Update session activity
    if x_session_id:
        UsageLogger.log_session(x_session_id, user_agent=user_agent)

    try:
        tracker = TokenTracker()
        pitch_agent = PitchAgent()

        pitch_content, tools_used = pitch_agent.prepare_pitch(
            audience=request.audience,
            current_inputs=request.current_inputs,
            current_results=request.current_results,
            tracker=tracker,
            focus_areas=request.focus_areas,
            product_tier=request.product_tier or "insights_only",
        )

        audiences = PitchAgent.get_available_audiences()
        audience_title = audiences.get(request.audience, request.audience)

        all_focus_areas = PitchAgent.get_available_focus_areas()
        focus_area_labels = [all_focus_areas.get(fa) for fa in (request.focus_areas or []) if fa in all_focus_areas]

        tier_labels = PitchAgent.get_available_tiers()
        product_tier = request.product_tier or "insights_only"
        product_tier_label = tier_labels.get(product_tier, product_tier)

        response_time_ms = int((time.time() - start_time) * 1000)

        # Log the pitch request
        UsageLogger.log_pitch(
            session_id=x_session_id,
            audience=request.audience,
            facility_profile={
                "or_count": request.current_inputs.get("or_count"),
                "block_utilization_pct": request.current_inputs.get("block_utilization_pct"),
                "cancellation_rate_pct": request.current_inputs.get("cancellation_rate_pct"),
                "focus_areas": request.focus_areas,
                "product_tier": product_tier,
            },
            tools_used=tools_used,
            response_time_ms=response_time_ms,
            token_usage=tracker.get_summary().model_dump()
        )

        return PitchResponse(
            pitch=pitch_content,
            audience=request.audience,
            audience_title=audience_title,
            product_tier=product_tier,
            product_tier_label=product_tier_label,
            focus_areas=request.focus_areas,
            focus_area_labels=focus_area_labels if focus_area_labels else None,
            tools_used=tools_used,
            token_usage=tracker.get_summary().model_dump(),
        )
    except Exception as e:
        import traceback
        traceback.print_exc()

        response_time_ms = int((time.time() - start_time) * 1000)

        # Log the error
        UsageLogger.log_endpoint(
            session_id=x_session_id,
            endpoint="/pitch",
            request_summary={"audience": request.audience, "focus_areas": request.focus_areas},
            response_time_ms=response_time_ms,
            success=False,
            error_message=str(e)
        )

        return PitchResponse(
            pitch=f"Error preparing pitch: {str(e)}",
            audience=request.audience,
            audience_title=request.audience,
            product_tier=request.product_tier or "insights_only",
            product_tier_label=request.product_tier or "Insights Only",
            focus_areas=request.focus_areas,
            tools_used=[],
            token_usage={"total_input": 0, "total_output": 0, "cost_usd": 0, "by_agent": {}},
        )


@app.get("/review/daily")
def get_daily_review():
    """
    Generate a daily usage report with AI-powered insights.
    Analyzes yesterday's usage data and identifies patterns, gaps, and opportunities.
    """
    try:
        tracker = TokenTracker()
        review_agent = ReviewAgent()
        report = review_agent.generate_daily_report(tracker)
        report["token_usage"] = tracker.get_summary().model_dump()
        return report
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {"error": str(e)}


@app.get("/review/weekly")
def get_weekly_review():
    """
    Generate a weekly usage report with AI-powered insights.
    Analyzes the past 7 days of usage data.
    """
    try:
        tracker = TokenTracker()
        review_agent = ReviewAgent()
        report = review_agent.generate_weekly_report(tracker)
        report["token_usage"] = tracker.get_summary().model_dump()
        return report
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {"error": str(e)}


@app.get("/review/stats")
def get_usage_stats(days: int = 1):
    """
    Get raw usage statistics without AI analysis.
    Use ?days=7 for weekly stats, ?days=30 for monthly, etc.
    """
    try:
        review_agent = ReviewAgent()
        return review_agent.get_daily_stats(days_back=days)
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {"error": str(e)}


# ============================================================================
# Admin Dashboard Endpoints
# ============================================================================

from database import (
    admin_get_cost_summary,
    admin_get_daily_costs,
    admin_get_usage_by_endpoint,
    admin_get_recent_errors,
    admin_get_session_stats
)


@app.get("/admin/stats")
def get_admin_stats():
    """
    Get comprehensive admin statistics for the dashboard.
    Combines cost summary, usage by endpoint, session stats, and recent errors.
    """
    try:
        return {
            "costs": admin_get_cost_summary(),
            "by_endpoint": admin_get_usage_by_endpoint(),
            "sessions": admin_get_session_stats(),
            "errors": admin_get_recent_errors(limit=20),
            "generated_at": datetime.now().isoformat()
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {"error": str(e)}


@app.get("/admin/costs/daily")
def get_admin_daily_costs(days: int = 30):
    """
    Get daily cost breakdown for charts.
    """
    try:
        return {
            "daily_costs": admin_get_daily_costs(days_back=days),
            "days_requested": days
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {"error": str(e)}


@app.get("/admin/errors")
def get_admin_errors(limit: int = 50):
    """
    Get recent errors for the admin dashboard.
    """
    try:
        return {
            "errors": admin_get_recent_errors(limit=limit)
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {"error": str(e)}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8100, reload=False)
