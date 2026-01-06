# Insights ROI Generator

## Project Overview
Agentic ROI calculator for LiveData Insights product ($7,500/OR/year).
Takes OR baseline metrics, calculates financial ROI across 3 scenarios (Conservative/Realistic/Optimistic).

## Architecture
- FastAPI backend with 2 endpoints
- `/calculate` - pure Python math, instant response
- `/analyze` - runs 3 LLM agents, returns narrative + talking points
- React frontend (later, separate repo)

## Tech Stack
- Python 3.11+
- FastAPI
- Pydantic for validation
- Anthropic SDK for agents
- No database (stateless API)

## Local Development
- API runs on port 8100
- Start with: python main.py
- Docs at: http://localhost:8100/docs

## Key Constraints
- All math in pure Python (no LLM for calculations)
- Token budget: ~2,600 input / ~1,500 output per /analyze call
- Agents only do interpretation, never arithmetic
- Benchmarks must include source citations

## File Structure
```
insights-roi-api/
├── main.py              # FastAPI app
├── calculator.py        # ROI math
├── benchmarks.py        # Sourced industry benchmarks
├── schemas.py           # Pydantic models
├── token_tracker.py     # Usage logging
├── agents/
│   ├── base.py          # Shared agent class
│   ├── analyst.py       # Input validation
│   ├── narrator.py      # Customer summary
│   └── advisor.py       # Sales talking points
├── .env                 # API keys
└── requirements.txt
```

## Implementation Order
1. benchmarks.py
2. schemas.py  
3. calculator.py
4. token_tracker.py
5. main.py with /calculate only
6. Test math
7. agents/base.py
8. Three agents
9. Add /analyze endpoint