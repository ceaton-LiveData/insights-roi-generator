# LiveData Insights ROI Generator

## Quick Start for Claude Code

This is an **agentic ROI calculator** for LiveData Insights ($7,500/OR/year surgical analytics platform). When users enter OR metrics, the system calculates ROI across 3 scenarios (Conservative/Realistic/Optimistic) using pure Python math, with optional AI-powered analysis and chat.

### Development Commands
```bash
# Backend (FastAPI on port 8100)
cd c:\Users\ceato\livedata-roi-generator
python main.py

# Frontend (React/Vite on port 5173)
cd frontend
npm run dev

# Build frontend
npm run build
```

### Environment
- Python 3.11+ with FastAPI
- React + Vite frontend
- Anthropic Claude API (Haiku for chat, Sonnet for analysis)
- Supabase Postgres for usage tracking

---

## Project Architecture

### Backend Files
| File | Purpose |
|------|---------|
| `main.py` | FastAPI app with endpoints |
| `calculator.py` | Pure Python ROI math with edge case handling |
| `schemas.py` | Pydantic models for all inputs/outputs |
| `benchmarks.py` | Industry benchmarks with source citations |
| `database.py` | Supabase connection and usage logging |

### Agent Files
| File | Purpose |
|------|---------|
| `agents/chat_agent.py` | Tool-calling conversational agent (Haiku) |
| `agents/pitch_agent.py` | Audience-specific pitch generator (Sonnet) |
| `agents/review_agent.py` | Usage analytics reporter |

### Tool Files
| File | Purpose |
|------|---------|
| `tools/definitions.py` | Tool schemas for Claude (10 tools) |
| `tools/executor.py` | Tool implementations + dashboard playbooks |

### Frontend Components
| Component | Purpose |
|-----------|---------|
| `App.jsx` | Main state management, API calls |
| `InputForm.jsx` | Collapsible input sections |
| `ResultsDisplay.jsx` | 3 scenario cards with assumptions |
| `ROIGraph.jsx` | Recharts line chart with break-even |
| `ImplementationRoadmap.jsx` | Dynamic roadmap modal |
| `ChatPanel.jsx` | Slide-out chat interface |
| `data/tooltips.js` | All tooltip text and explanations |

---

## API Endpoints

```
POST /calculate    → Pure Python ROI (instant, ~50ms)
POST /analyze      → ROI + 3 LLM agents
POST /chat         → Tool-calling agent
POST /pitch        → Audience-specific pitch
GET  /benchmarks   → Industry benchmarks
GET  /review/*     → Usage analytics
```

---

## Key Design Decisions

### 1. Math in Python, Interpretation in LLM
All ROI calculations in `calculator.py`. LLMs only interpret/explain, never do arithmetic.

### 2. Edge Case Handling
The calculator detects and adjusts for:
- **High OR util + Low block util**: Discounts capacity value (facility already backfilling)
- **High block util (>75%)**: Diminishing returns, caps at 85%
- **Near-target FCOTS/turnover**: Scales down savings
- **Extreme cancellation rates**: Adjusts reduction percentages

### 3. Transparency
When values are scaled, the UI shows both base assumption and applied value with explanation notes.

### 4. Implementation Cost Support
Year 1 can include one-time implementation costs that affect Year 1 ROI/payback but not subsequent years.

---

## Recent Features (Current State)

### Year 1 Implementation Cost
- Input field for one-time implementation costs (IT, training, consulting)
- Shows "Year 1 Implementation" + "Year 1 Total Cost" in results
- Affects Year 1 ROI/payback, not lifetime per-year costs
- Files: `schemas.py`, `calculator.py`, `ResultsDisplay.jsx`, `ROIGraph.jsx`, `tooltips.js`

### Utilization Gap Discount (Edge Case)
When OR utilization >> block utilization (e.g., 80% OR vs 55% block):
- Calculator applies 30-70% discount to fill rate
- Value proposition shifts from "add cases" to "governance/fairness"
- Chat agent has `explain_assumption("utilization_gap_discount")` tool
- Implementation Roadmap shows "Governance-Focused" profile
- Files: `calculator.py:42-63`, `tools/executor.py:265-271`, `chat_agent.py:44-46`, `ImplementationRoadmap.jsx:65-75`

### Implementation Roadmap
Dynamic modal showing 4-phase implementation plan:
- Phase 1: Baseline & Discovery
- Phase 2: Governance Enablement (or "Block Governance & Fairness" for governance-focused)
- Phase 3: Process Improvement
- Phase 4: Sustained Performance

Facility profiles: `standard`, `high-opportunity`, `optimized`, `governance-focused`

### Scenario Assumptions Display
Each scenario card shows:
- Base assumption → Applied assumption (with scaling notes)
- Dashboard callouts linking value drivers to specific Insights dashboards
- Lifetime value section (benefit, cost, net, ROI over contract term)

---

## Chat Agent Tools (10 total)

| Tool | Use When |
|------|----------|
| `calculate_what_if` | User wants to modify inputs |
| `compare_scenarios` | Side-by-side comparison |
| `get_current_inputs` | Need to know entered values |
| `get_benchmark` | Industry benchmark context |
| `explain_assumption` | Why a factor is used (includes `utilization_gap_discount`) |
| `generate_objection_response` | Sales objection handling |
| `find_biggest_opportunity` | Highest-impact improvement area |
| `analyze_facility` | Full facility profile (detects edge cases) |
| `get_dashboard_guidance` | How to use specific dashboards |
| `explain_how_insights_helps` | Maps goals to dashboards |

---

## Calculator Edge Cases (`calculator.py`)

```python
_calculate_utilization_gap_discount(block_util, or_util)  # 0.3-1.0 multiplier
_calculate_block_improvement_cap(current, base)           # Caps at 85%, diminishing >70%
_calculate_fcots_scaling(current, base)                   # Scales near 90% target
_calculate_turnover_scaling(current, base)                # Scales near 25min benchmark
_calculate_cancellation_reduction_scaling(current, base)  # Handles extremes
```

---

## Common Tasks

### Adding a New Input Field
1. Add to `ROIInput` in `schemas.py`
2. Add default in `DEFAULT_INPUTS` in `App.jsx`
3. Add input element in `InputForm.jsx`
4. Add tooltip in `tooltips.js`
5. Use in `calculator.py` calculation
6. If agent needs it, update `tools/executor.py` and `tools/definitions.py`

### Adding a New Chat Tool
1. Add schema to `TOOL_DEFINITIONS` in `tools/definitions.py`
2. Add implementation in `tools/executor.py`
3. Tool is automatically available to chat agent

### Adding Edge Case Detection
1. Add scaling function in `calculator.py`
2. Add flag in `_analyze_facility()` in `tools/executor.py`
3. Add `explain_assumption` entry if conceptual explanation needed
4. Consider updating `ImplementationRoadmap.jsx` for UI awareness

---

## Testing Edge Cases

Test these scenarios manually:
- 1 OR facility (minimum)
- 100 OR facility (maximum)
- 95% block utilization (already high)
- 2% cancellation rate (already excellent)
- 80% OR util + 50% block util (governance-focused scenario)
- $100K implementation cost (verify Year 1 vs lifetime)

---

## Key Constraints

- All math in pure Python (no LLM for calculations)
- Token budget: ~2,600 input / ~1,500 output per /analyze call
- Chat uses Haiku for cost efficiency
- Benchmarks must include source citations
- Never delete working features without explicit request
