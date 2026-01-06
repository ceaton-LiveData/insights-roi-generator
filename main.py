from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from agents.analyst import AnalystAgent
from agents.advisor import AdvisorAgent
from agents.narrator import NarratorAgent
from benchmarks import BENCHMARKS
from calculator import calculate_roi
from schemas import CalculateResponse, ROIInput
from token_tracker import TokenTracker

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


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8100, reload=True)
