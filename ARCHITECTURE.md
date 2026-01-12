# LiveData Insights ROI Generator - Architecture Document

Use this document to discuss architecture decisions, technical implementation details, and future enhancements with Claude or other AI assistants.

---

## System Overview

This is an **agentic ROI calculator** for LiveData surgical workflow products. The system supports three product tiers:
- **Insights Only** ($7,500/OR/year) - Retrospective analytics & governance
- **Insights + OR-Dashboard** ($12,000/OR/year) - In-room displays & surgical safety
- **Insights + OR-Dashboard + Day-of Boards** ($15,000/OR/year) - Perioperative coordination

The system combines deterministic calculations with LLM-powered conversational capabilities.

### Core Design Principles

1. **Math in Python, Interpretation in LLM**: All financial calculations happen in pure Python (`calculator.py`). LLMs only interpret, explain, and generate narratives—never perform arithmetic.

2. **Transparency Over Black Box**: Every calculation shows its assumptions. When values are scaled or capped, the UI shows both the base assumption and applied value with explanations.

3. **Edge Case Awareness**: The calculator proactively identifies when a facility's profile requires adjusted projections (high OR util + low block util, already-excellent metrics, etc.).

4. **Cost-Conscious AI**: Chat uses Claude Haiku for cost efficiency. Analysis/pitch use Sonnet for quality. Token usage is tracked and displayed.

---

## Technical Architecture

### Stack
- **Backend**: FastAPI (Python 3.11+) on Railway
- **Frontend**: React + Vite on Vercel
- **Database**: Supabase Postgres (usage tracking)
- **AI**: Anthropic Claude API (Haiku for chat, Sonnet for analysis/review)
- **Validation**: Pydantic models

### API Endpoints

```
POST /calculate    → Pure Python ROI math (instant)
POST /analyze      → ROI + 3 LLM agents (analyst, narrator, advisor)
POST /chat         → Tool-calling conversational agent
POST /pitch        → Audience-specific pitch generator
GET  /benchmarks   → Industry benchmark data with sources
GET  /health       → Health check
GET  /review/daily → AI-powered daily usage report
GET  /review/weekly→ AI-powered weekly usage report
GET  /review/stats → Raw usage statistics (no AI)
```

### Data Flow

```
User Input (React Form)
        │
        ▼
┌───────────────────┐
│   /calculate      │ ← Pure Python, ~50ms
│   calculator.py   │
└───────────────────┘
        │
        ▼
┌───────────────────┐
│  ScenarioResult   │ ← Pydantic model with:
│                   │   - annual_benefit/cost/net
│                   │   - roi_percent, payback_months
│                   │   - breakdown (4 value drivers)
│                   │   - assumptions (base + applied)
│                   │   - lifetime values
└───────────────────┘
        │
        ▼
Frontend renders: ROIGraph + ResultsDisplay + Assumptions
```

---

## Calculator Logic (`calculator.py`)

### Value Drivers (in priority order)

1. **Block Utilization → Unlocked Capacity Revenue**
   - Hours unlocked = total OR hours × improvement (pp)
   - Fillable hours = unlocked × fill rate × util gap discount
   - Cases added = floor(fillable hours / avg case duration)
   - Revenue = cases × revenue per case

2. **Cancellation Reduction → Protected Revenue**
   - Multiplicative reduction: reduce BY X% of current rate
   - Floor at 2% (best-in-class)
   - Protected revenue = avoided cancellations × revenue per case

3. **FCOTS + Turnover → Overtime Savings**
   - FCOTS: each pp improvement ≈ 2 min saved per OR per day
   - Turnover: reduction × turnovers per day × ORs
   - Only captures 15% as overtime (rest is absorbed)

4. **Reporting Automation → FTE Savings**
   - Hours/week × 52 × hourly cost × 80% capture rate

### Edge Case Scaling Functions

```python
_calculate_utilization_gap_discount(block_util, or_util)
# Returns 0.3-1.0 multiplier when OR util >> block util

_calculate_block_improvement_cap(current_util, base_improvement)
# Caps at 85%, diminishing returns above 70%

_calculate_fcots_scaling(current_fcots, base_improvement)
# Scales down when approaching 90% target

_calculate_turnover_scaling(current_turnover, base_reduction)
# Scales down when approaching 25min benchmark

_calculate_cancellation_reduction_scaling(current_rate, base_reduction)
# Handles extremes: <4% (limited room), >12% (systemic issues)
```

### Scenario Assumptions Model

```python
class ScenarioAssumptions(BaseModel):
    # Base assumptions (from SCENARIOS dict)
    block_utilization_improvement_pp: float
    cancellation_rate_reduction_pct: float
    fcots_improvement_pp: float
    turnover_reduction_min: float

    # Applied values (after scaling/caps)
    block_utilization_improvement_pp_applied: float
    cancellation_rate_reduction_pct_applied: float
    fcots_improvement_pp_applied: float
    turnover_reduction_min_applied: float

    # Transparency
    utilization_gap_discount: float  # 0.3-1.0
    notes: list[str]  # Explanations of scaling applied
```

---

## Agent Architecture

### Chat Agent (`agents/chat_agent.py`)

Tool-calling agent using Claude Haiku. Implements a loop that:
1. Sends user message + conversation history
2. If response includes tool_use, executes tools and continues
3. Returns final text response when no more tool calls

**Tools Available** (11 total):
| Tool | Purpose |
|------|---------|
| `calculate_what_if` | Modify inputs and recalculate |
| `compare_scenarios` | Side-by-side scenario comparison |
| `compare_product_tiers` | Compare Insights vs OR-Dashboard vs Day-of Boards |
| `get_current_inputs` | Retrieve current input values |
| `get_benchmark` | Get industry benchmark for metric |
| `explain_assumption` | Explain calculation assumptions (includes `utilization_gap_discount`) |
| `generate_objection_response` | Handle sales objections |
| `find_biggest_opportunity` | Identify highest-impact improvement |
| `analyze_facility` | Full facility profile analysis |
| `get_dashboard_guidance` | How to use specific dashboards |
| `explain_how_insights_helps` | Map improvement goals to dashboards |

### Pitch Agent (`agents/pitch_agent.py`)

Agentic workflow that autonomously:
1. Analyzes facility profile
2. Identifies biggest opportunity
3. Calculates ROI (if not provided)
4. Retrieves dashboard guidance for audience-relevant dashboards
5. Generates objection responses
6. Synthesizes into audience-specific pitch

**Audience Profiles**:
- CFO: Financial ROI, payback, cost justification
- CEO: Strategic value, competitive advantage
- COO: Operational efficiency, process improvement
- CNO: Staff workflow, overtime reduction
- Chief of Staff/CMO: Surgeon engagement, governance
- OR Manager: Daily operations, FCOTS, turnover

---

## Frontend Architecture

### Component Hierarchy

```
App.jsx
├── InputForm.jsx (collapsible sections)
├── ROISummary.jsx (hero card with key metrics + assumptions)
├── TieredComparison.jsx (product tier comparison table)
├── ROIGraph.jsx (Recharts line chart)
├── ResultsDisplay.jsx (3 scenario cards)
│   └── Scenario Assumptions grid
├── AnalysisDisplay.jsx (narrative + talking points)
├── HowItWorks.jsx (methodology explanation)
├── BenchmarkSources.jsx (citations)
├── ChatPanel.jsx (slide-out conversation UI)
├── ExportModal.jsx (format/tier selection)
└── ExportView.jsx (PDF export: Board Summary & Full Report)
```

### Key State
```javascript
const [inputs, setInputs] = useState(DEFAULT_INPUTS)
const [results, setResults] = useState(null)      // /calculate response
const [analysis, setAnalysis] = useState(null)    // /analyze response
const [chatOpen, setChatOpen] = useState(false)
```

### ROI Graph Features
- Recharts LineChart with 3 scenarios
- Break-even points calculated client-side
- Benefit retention applied after Year 1
- ResponsiveContainer for mobile

---

## Key Assumptions & Benchmarks

### Scenario Definitions (`benchmarks.py`)

| Assumption | Conservative | Realistic | Optimistic |
|------------|-------------|-----------|------------|
| Block util improvement (pp) | 2 | 4 | 6 |
| Cancel rate reduction (%) | 15 | 25 | 35 |
| FCOTS improvement (pp) | 1 | 2 | 4 |
| Turnover reduction (min) | 1 | 2 | 3 |
| Timeline (months) | 12 | 9 | 6 |

### Fill Rate Rationale
The 15% fill rate for unlocked block time accounts for:
- Scheduling friction (can't always match supply to demand)
- Slot size constraints (unlocked time may not fit a full case)
- Surgeon availability
- Demand variability

---

## Usage Tracking & Analytics

### Database Schema (Supabase Postgres)

```sql
sessions           -- Browser sessions (session_id, user_name, last_active)
calculate_requests -- ROI calculations (inputs, results_summary, response_time_ms)
chat_messages      -- Chat history (user_message, agent_response, tools_used)
pitch_requests     -- Pitch generations (audience, facility_profile, tools_used)
usage_logs         -- General endpoint tracking, errors
```

### Background Logging
All logging happens in a background thread to avoid blocking API responses:
- `UsageLogger` class queues log entries
- Worker thread processes queue asynchronously
- Graceful shutdown on app termination

### Review Agent (`agents/review_agent.py`)
Analyzes usage data and generates AI-powered insights:
- Queries database for patterns over configurable time period
- Builds summary of questions, tools, audiences, facility profiles
- Uses Claude Sonnet to identify gaps, opportunities, improvements
- Returns structured report with raw stats + AI analysis

---

## Current Limitations & Technical Debt

1. **Single Currency**: Hardcoded to USD. No internationalization.

2. **No Input History**: Chat agent starts fresh each session. No context from previous visits.

3. **Limited Error Handling**: Edge cases in chat may fail silently.

4. **No Authentication**: Open API endpoints. Would need auth for production.

5. **Benchmark Updates**: Benchmarks are hardcoded. No admin interface to update.

6. **Review Report Format**: JSON output only, no formatted HTML/email delivery yet.

---

## Future Enhancement Ideas

### Near-term
- ~~**PDF Export**: Generate downloadable ROI reports with charts~~ ✅ DONE
- **Scenario Saving**: LocalStorage or backend persistence for comparisons
- **Input Presets**: Common facility profiles (ASC, community hospital, academic)
- **Sensitivity Analysis**: Tornado charts showing which inputs matter most

### Medium-term
- **CRM Integration**: Push ROI projections to Salesforce opportunities
- **Multi-facility Rollup**: Aggregate ROI for health systems with multiple sites
- **Custom Benchmarks**: Allow users to input their own target benchmarks
- **Historical Tracking**: Compare how projections change over sales cycle

### Long-term
- **Actual vs Projected**: Post-implementation tracking to validate ROI
- ~~**Dynamic Pricing**: Adjust $7,500/OR based on facility size or features~~ ✅ DONE (tiered products)
- **Competitor Comparison**: ROI vs alternative solutions
- **Self-service Prospects**: Public-facing calculator for inbound leads

---

## Recently Implemented Features

### Implementation Roadmap (COMPLETED)
Modal component (`ImplementationRoadmap.jsx`) showing 4-phase journey with facility-specific adaptations:

**Phases:**
- Phase 1: Baseline & Discovery (Weeks 1-4)
- Phase 2: Governance Enablement (Months 2-3)
- Phase 3: Process Improvement (Months 3-6)
- Phase 4: Sustained Performance (Ongoing)

**Facility Profiles:**
- `standard` - Balanced approach
- `high-opportunity` - Low utilization, high improvement potential
- `optimized` - Already high-performing, maintenance focus
- `governance-focused` - High OR util + Low block util (special edge case)

The governance-focused profile is triggered when OR utilization exceeds block utilization by >15 points and OR util >= 70%. This indicates the facility is excellent at backfilling with add-on cases but needs governance improvements.

### Dashboard Guidance Tool (COMPLETED)
`get_dashboard_guidance` tool provides playbook content for each dashboard:
- Patterns to look for
- Conversations to have
- Typical improvement timelines

### Year 1 Implementation Cost (COMPLETED)
Separate input for one-time implementation costs that:
- Affects Year 1 ROI/payback calculations
- Shows "Year 1 Implementation" + "Year 1 Total Cost" in results
- Does not affect subsequent years or lifetime per-year costs

### Utilization Gap Discount Explanation (COMPLETED)
`explain_assumption("utilization_gap_discount")` explains why ROI is lower for facilities with high OR utilization but low block utilization (they're already good at backfilling).

### Tiered Product Comparison (COMPLETED)
Three product tiers with tier-specific ROI calculations:
- **Insights Only** ($7,500/OR) - Base analytics & governance
- **Insights + OR-Dashboard** ($12,000/OR) - Adds surgical safety, compliance documentation
- **Insights + Day-of Boards** ($15,000/OR) - Adds perioperative coordination, patient flow

New features:
- `TieredComparison.jsx` component shows side-by-side comparison
- `compare_product_tiers` chat tool (11th tool)
- Tier-specific value drivers in calculator
- `/calculate` endpoint accepts `include_tiers` parameter

### PDF Export (COMPLETED)
Two export formats via `ExportModal.jsx`:
- **Board Summary**: 1-page executive view with hero ROI, value drivers, assumptions
- **Full Report**: Multi-page with benchmarks, tier comparison, all sources

Features:
- LiveData logo branding (`frontend/src/assets/LiveData-logo.png`)
- Tier-specific highlighting (user selects tier for export)
- Print-optimized CSS with page breaks
- Dynamic assumptions display

### ROI Summary Hero Card (COMPLETED)
`ROISummary.jsx` component showing:
- Year 1 Net Benefit, ROI %, Payback, Lifetime Value
- Annual benefit/cost context
- **Scenario assumptions** (Block Util improvement, Cancellation reduction, Time to Value)

---

## Potential Future Enhancements

### Competitive Intelligence Integration
**Goal**: Handle competitor/EHR objections without token bloat.
- Add `competitive.py` with structured data for Epic, Cerner, manual tracking
- Add tool `get_competitive_response` to chat agent
- Trigger phrases: "We already have Epic", "Our EHR does this", "We track this in Excel"

### Pitch Focus Areas
**Goal**: Tailor pitch to prospect's biggest challenge.
- Add focus area selector in UI before pitch generation
- Map each focus to primary dashboards, key metrics, talking points

### Scenario Saving
**Goal**: LocalStorage or backend persistence for comparing scenarios over time

---

## Questions for Architecture Discussions

1. **User Authentication**: Should sales reps have accounts? Would help attribute usage.

2. **Benchmark Authority**: Who owns benchmark updates? How often should they change?

3. **Validation Rigor**: Should we add more input validation (e.g., facility type constraints)?

4. **Offline Mode**: Should the calculator work without AI features?

5. **White-labeling**: Could this be offered to partners/resellers?

6. **API Rate Limiting**: How do we protect against abuse without auth?

7. **Review Delivery**: Should daily reports go to Slack/email automatically?

8. **Agent Improvements**: How do we act on Review Agent insights to improve chat/pitch?

---

## Code Patterns to Maintain

### Calculator Modifications
When adding new value drivers:
1. Add to `ScenarioBreakdown` model in `schemas.py`
2. Add calculation logic in `_calculate_single_scenario()`
3. Add to `annual_benefit` sum
4. Update frontend `ResultsDisplay.jsx` to show new metric

### Adding New Tools
1. Add definition in `tools/definitions.py`
2. Add implementation in `tools/executor.py`
3. Tool is automatically available to chat agent

### Adding New Audiences (Pitch)
1. Add profile to `AUDIENCE_PROFILES` in `agents/pitch_agent.py`
2. Include: title, focus, key_metrics, tone, objections, relevant_dashboards

---

## Testing Notes

- `test_calculator.py` contains basic unit tests for calculator
- No frontend tests currently
- Manual testing recommended for edge cases:
  - 1 OR facility (minimum)
  - 100 OR facility (maximum)
  - 95% block utilization (already high)
  - 2% cancellation rate (already excellent)
  - 80% OR util + 50% block util (backfilling scenario)
