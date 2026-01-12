# LiveData Insights ROI Generator

## What Is This?

An interactive ROI calculator that helps sales teams demonstrate the financial value of LiveData surgical workflow products to healthcare facilities. The system supports three product tiers:
- **Insights Only** ($7,500/OR/year) - Retrospective analytics & governance
- **Insights + OR-Dashboard** ($12,000/OR/year) - In-room displays & surgical safety
- **Insights + OR-Dashboard + Day-of Boards** ($15,000/OR/year) - Perioperative coordination

Users enter their facility's operational metrics and receive detailed ROI projections across three scenarios for each product tier.

## Who Is It For?

- **Sales Representatives**: Generate customer-specific ROI projections and meeting prep materials
- **Sales Engineers**: Answer technical questions about assumptions and calculations
- **Product Managers**: Understand how value is quantified and communicated
- **Executives**: Review the ROI methodology and value drivers

## Key Features

### 1. Instant ROI Calculation
Enter facility metrics and get immediate ROI projections without any AI processing. Pure math, instant response.

**Input Metrics:**
- Operating rooms count
- Annual case volume
- Current block utilization, OR utilization, FCOTS, turnover times
- Same-day cancellation rate
- OR cost per minute, revenue per case
- Manual reporting hours (for FTE savings)

**Output (3 Scenarios):**
| Scenario | Adoption Level | Timeline |
|----------|---------------|----------|
| Conservative | Minimal governance engagement | 12 months |
| Realistic | Active scorecard reviews | 9 months |
| Optimistic | Strong exec sponsorship | 6 months |

### 2. ROI Graph with Lifetime Value
Visual chart showing cumulative net benefit over the contract term (1-10 years). Includes break-even points for each scenario and accounts for benefit retention in subsequent years.

### 3. Scenario Assumptions Transparency
Each scenario card shows the improvement assumptions being used:
- Block utilization improvement (pp)
- Cancellation rate reduction (%)
- FCOTS improvement (pp)
- Turnover reduction (minutes)

When the calculator applies scaling or caps (e.g., facility already has high performance), it shows both the base assumption and the adjusted value with explanatory notes.

### 4. AI-Powered Analysis
Click "Analyze" to get:
- Input quality assessment (good/warning/poor)
- Recommended scenario based on facility profile
- Customer-facing narrative
- Sales talking points
- Objection responses

### 5. Conversational Chat Agent
Slide-out chat panel for natural language interaction (11 tools available):
- "What if we had 15 ORs instead of 10?"
- "How does our cancellation rate compare to benchmark?"
- "What's the biggest opportunity for this facility?"
- "How do I improve block utilization?"
- "Why is my ROI lower than expected?" (explains utilization gap discount)
- "Compare the product tiers for this facility"

### 6. Pitch Preparation
Generate audience-specific meeting prep for:
- CFO (financial ROI focus)
- CEO (strategic value)
- COO (operational efficiency)
- CNO (staff workflow, overtime)
- Chief of Staff/CMO (surgeon engagement)
- OR Manager (daily operations)

### 7. Usage Tracking & Analytics
All usage is logged to Supabase Postgres for analysis:
- Session tracking (unique browser sessions)
- Calculation requests (inputs, results)
- Chat messages (questions, tools used, response times)
- Pitch requests (audience selection, facility profiles)

### 8. Review Agent
AI-powered analysis of usage patterns:
- `/review/daily` - Daily report with AI insights
- `/review/weekly` - Weekly summary
- `/review/stats?days=N` - Raw statistics

Identifies patterns, gaps in tool coverage, common questions, and improvement opportunities.

### 9. Tiered Product Comparison
Compare ROI across all three product tiers side-by-side:
- Insights Only, Insights + OR-Dashboard, Insights + Day-of Boards
- Each tier shows annual cost, benefits, net value, and ROI
- Tier-specific value drivers (surgical safety, data accuracy, coordination)

### 10. PDF Export
Two export formats for sharing results:
- **Board Summary**: 1-page executive view with key financials, value drivers, and assumptions
- **Full Report**: Detailed multi-page report with benchmarks, tier comparisons, and sources

Features:
- LiveData logo branding
- Tier-specific highlighting (export for any product tier)
- Print-optimized CSS
- Dynamic assumptions display

### 11. ROI Summary Hero Card
Top-level summary card displaying:
- Year 1 Net Benefit, ROI %, Payback Period, Lifetime Value
- Annual benefit and cost context
- Scenario assumptions (Block Util improvement, Cancellation reduction, Time to Value)

## How the Math Works

### Primary Value Drivers

**1. Block Utilization Improvement → Unlocked Capacity**
- When block utilization improves, previously wasted time becomes available
- Only 15% of unlocked time converts to actual cases (conservative fill rate)
- Accounts for scheduling friction, slot constraints, surgeon availability

**2. Cancellation Reduction → Protected Revenue**
- Reduces same-day cancellations through pattern visibility
- Uses multiplicative reduction (reduce BY X% of current rate)
- Floor of 2% cancellation rate (best-in-class)

### Secondary Value Drivers

**3. FCOTS + Turnover → Overtime Savings**
- Modest overtime reduction from improved on-time starts and faster turnovers
- Only captures overtime portion (not all time savings)
- Conservative 15% overtime capture rate

**4. Reporting Automation → FTE Savings**
- Replaces manual reporting hours with automated dashboards
- Based on hours/week and hourly cost inputs

### Edge Case Handling

The calculator automatically adjusts projections for:

| Scenario | Adjustment |
|----------|------------|
| High OR util + Low block util | Discounts capacity value (already backfilling well) - triggers "governance-focused" roadmap |
| Block util > 75% | Diminishing returns, caps at 85% |
| FCOTS > 85% | Scales down FCOTS savings |
| Turnover < 30 min | Scales down turnover savings |
| Cancellation < 4% | Limited improvement room |
| Cancellation > 12% | Systemic issues flag |

### Year 1 Implementation Cost

Separate input field for one-time implementation costs (IT integration, training, consulting):
- Affects Year 1 ROI and payback calculations
- Shows "Year 1 Implementation" + "Year 1 Total Cost" in results
- Does not affect subsequent years in lifetime calculations

### Implementation Roadmap

Dynamic modal showing 4-phase implementation plan with facility-specific adaptations:
- **Phase 1**: Baseline & Discovery (Weeks 1-4)
- **Phase 2**: Governance Enablement (Months 2-3)
- **Phase 3**: Process Improvement (Months 3-6)
- **Phase 4**: Sustained Performance (Ongoing)

Facility profiles: `standard`, `high-opportunity`, `optimized`, `governance-focused`

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    React Frontend (Vercel)                  │
│  InputForm → ROISummary → TieredComparison → ROIGraph →     │
│  ResultsDisplay → ChatPanel → ExportModal → ExportView      │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI Backend (Railway)                │
├─────────────────────────────────────────────────────────────┤
│  /calculate   │ Pure Python math, instant response          │
│  /analyze     │ ROI + 3 LLM agents (analyst, narrator,      │
│               │ advisor)                                    │
│  /chat        │ Tool-calling agent with 11 tools            │
│  /pitch       │ Audience-specific pitch generator           │
│  /review/*    │ Usage analytics & AI insights               │
└─────────────────────────────────────────────────────────────┘
                    │                       │
                    ▼                       ▼
┌───────────────────────────┐   ┌───────────────────────────┐
│   Anthropic Claude API    │   │   Supabase Postgres       │
│  Haiku: chat              │   │  Usage logs, sessions,    │
│  Sonnet: analysis/pitch   │   │  chat history, analytics  │
└───────────────────────────┘   └───────────────────────────┘
```

## Key Files

| File | Purpose |
|------|---------|
| `calculator.py` | All ROI math, edge case handling, assumption transparency |
| `schemas.py` | Pydantic models for input/output validation |
| `benchmarks.py` | Industry benchmarks with source citations |
| `main.py` | FastAPI endpoints |
| `database.py` | Supabase connection pool and usage logging |
| `agents/chat_agent.py` | Conversational agent with tool calling |
| `agents/pitch_agent.py` | Audience-specific pitch generation |
| `agents/review_agent.py` | Usage analytics and AI-powered insights |
| `tools/executor.py` | Tool implementations (what-if, analyze, guidance) |
| `tools/definitions.py` | Tool schemas for Claude |
| `frontend/src/components/ROISummary.jsx` | Hero card with key metrics + assumptions |
| `frontend/src/components/TieredComparison.jsx` | Product tier comparison table |
| `frontend/src/components/ExportModal.jsx` | Export format/tier selection modal |
| `frontend/src/components/ExportView.jsx` | PDF export (Board Summary & Full Report) |

## Industry Benchmarks Used

| Metric | Target | Source |
|--------|--------|--------|
| OR Cost/Minute | $36-62 | JAMA Surgery 2018 |
| Prime Time Utilization | 85% | Surgical Directions |
| FCOTS | 90% | Plante Moran |
| Turnover Time | 25 min | 31-hospital benchmark study |
| Cancellation Rate | 5% | OR Manager |
| Revenue/Case | $2,000-5,000 | HST Pathways 2024 |

## Running the Application

### Backend
```bash
cd insights-roi-generator
pip install -r requirements.txt
python main.py  # Runs on port 8100
```

### Frontend
```bash
cd frontend
npm install
npm run dev  # Runs on port 5173
```

### Environment Variables
```
ANTHROPIC_API_KEY=your-api-key
DATABASE_URL=postgresql://user:pass@host:6543/postgres  # Supabase pooler URL
```

## Token Usage

The chat agent uses Claude Haiku for cost efficiency. Typical costs:
- Chat interaction: ~$0.0001-0.0005 per message
- Full analysis: ~$0.01-0.02 per run
- Pitch generation: ~$0.005-0.01 per pitch

## Future Enhancement Ideas

1. ~~**PDF Export**: Generate downloadable ROI reports~~ ✅ DONE
2. **CRM Integration**: Push ROI data to Salesforce
3. **Historical Tracking**: Compare ROI projections over time
4. **Multi-facility**: Aggregate ROI across health systems
5. **Scenario Saving**: Save and share custom scenarios
6. **Benchmark Updates**: Admin interface for updating industry benchmarks
7. **Sensitivity Analysis**: Tornado charts showing which inputs matter most
8. **Input Presets**: Common facility profiles (ASC, community hospital, academic)
