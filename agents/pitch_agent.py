"""
Pitch preparation agent - autonomously gathers data and creates
audience-specific meeting prep materials.
"""

import json
import os
from pathlib import Path

from anthropic import Anthropic
from dotenv import load_dotenv

from token_tracker import TokenTracker, MODEL_CONFIG, AGENT_MODELS
from tools.executor import execute_tool

# Load .env from project root
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

# Register pitch agent to use Sonnet for better synthesis
AGENT_MODELS["pitch"] = "sonnet"

# Focus area mapping - what challenge is the prospect most concerned about?
# Product tier configuration for pitch generation
PRODUCT_TIERS = {
    "insights_only": {
        "label": "Insights Only",
        "price": "$7,500/OR/year",
        "tagline": "Retrospective analytics & governance",
        "key_features": [
            "Block utilization dashboards with surgeon-level scorecards",
            "Cancellation root cause analysis and pattern detection",
            "First-case and turnover time tracking with benchmarks",
            "Automated reporting replacing manual spreadsheets",
        ],
        "value_proposition": "Data-driven governance that enables accountability through visibility",
    },
    "with_or_dashboard": {
        "label": "Insights + OR-Dashboard",
        "price": "$12,000/OR/year",
        "tagline": "In-room visibility & surgical safety",
        "key_features": [
            "Everything in Insights, plus:",
            "Wall-mounted display showing real-time case status",
            "Nurse clicker for capturing milestones directly into EHR",
            "Active Time Out for surgical safety checklist compliance",
        ],
        "value_proposition": "Real-time visibility that keeps surgical teams aligned and ensures safety compliance",
    },
    "with_day_of_boards": {
        "label": "Full Suite (Insights + OR-Dashboard + Day-of Boards)",
        "price": "$15,000/OR/year",
        "tagline": "Complete perioperative coordination",
        "key_features": [
            "Everything in Insights + OR-Dashboard, plus:",
            "PreOp Board for patient readiness tracking",
            "OR-Schedule Board with real-time schedule visibility",
            "Family Waiting Board for HIPAA-compliant status updates",
            "Predictive end times for overtime management",
        ],
        "value_proposition": "End-to-end perioperative coordination that prevents problems before they start",
    },
}

FOCUS_AREAS = {
    "surgeon_governance": {
        "label": "Surgeon governance & block optimization",
        "primary_dashboards": ["block_utilization", "surgeon_scorecard"],
        "key_metric": "block_utilization_improvement_pp",
        "pitch_angle": "Data-driven conversations that transform block management",
        "talking_points": [
            "Individual surgeon scorecards create accountability without confrontation",
            "Block utilization visibility enables fair, data-backed reallocation",
            "Governance committees can review performance with objective metrics",
        ],
        "preempt_objections": ["Surgeon pushback", "Political challenges"],
    },
    "cancellations": {
        "label": "Same-day cancellations",
        "primary_dashboards": ["cancellations", "scheduling_accuracy"],
        "key_metric": "cancellation_rate_reduction_pct",
        "pitch_angle": "Pattern visibility that prevents cancellations before they happen",
        "talking_points": [
            "Identify cancellation patterns by surgeon, procedure, day of week",
            "Root cause analysis shows why cases cancel - not just that they did",
            "Proactive intervention before patterns become habits",
        ],
        "preempt_objections": ["Already track cancellations", "Can't control patient behavior"],
    },
    "fcots": {
        "label": "First case delays / FCOTS",
        "primary_dashboards": ["first_case", "case_delays"],
        "key_metric": "fcots_improvement_pp",
        "pitch_angle": "Root cause visibility that fixes delays without finger-pointing",
        "talking_points": [
            "Break down delays by cause: patient, surgeon, anesthesia, nursing, facility",
            "Identify which surgeons and teams need coaching vs. systemic issues",
            "Track improvement over time with accountability",
        ],
        "preempt_objections": ["Surgeons will blame others", "We know why we're late"],
    },
    "overtime": {
        "label": "Staff overtime & turnover time",
        "primary_dashboards": ["turnover", "or_utilization"],
        "key_metric": "turnover_reduction_min",
        "pitch_angle": "Visibility that reduces overtime and improves staff satisfaction",
        "talking_points": [
            "Turnover benchmarking by procedure type shows realistic targets",
            "Identify which teams consistently run over vs. systemic scheduling issues",
            "Quantify overtime costs and track reduction over time",
        ],
        "preempt_objections": ["Turnover varies by procedure", "Staff are already stretched"],
    },
    "executive_visibility": {
        "label": "Executive visibility & reporting",
        "primary_dashboards": ["executive_summary", "automated_reporting"],
        "key_metric": "reporting_automation",
        "pitch_angle": "One source of truth that replaces manual reporting",
        "talking_points": [
            "Replace hours of manual spreadsheet work with automated dashboards",
            "Executives get consistent metrics across all ORs",
            "Monthly board reports generated in minutes, not days",
        ],
        "preempt_objections": ["Already have reports", "Another system to check"],
    },
    "general_efficiency": {
        "label": "General OR efficiency",
        "primary_dashboards": ["or_utilization", "block_utilization", "executive_summary"],
        "key_metric": "overall_improvement",
        "pitch_angle": "Comprehensive analytics that drive continuous improvement",
        "talking_points": [
            "Holistic view of OR performance across all key metrics",
            "Benchmarking against industry standards and peer facilities",
            "Prioritize improvement initiatives based on data, not gut feel",
        ],
        "preempt_objections": ["Too much data", "Where do we start"],
    },
}

# Audience-specific focus areas
AUDIENCE_PROFILES = {
    "cfo": {
        "title": "CFO",
        "focus": "Financial ROI, payback period, cost justification, risk mitigation",
        "key_metrics": ["net_benefit", "roi_percent", "payback_months", "annual_cost"],
        "tone": "Numbers-first, conservative estimates, clear financial logic",
        "objections": ["ROI seems too high", "Budget constraints", "Prove the assumptions"],
        "relevant_dashboards": ["block_utilization", "executive_summary", "automated_reporting"],
    },
    "ceo": {
        "title": "CEO",
        "focus": "Strategic value, competitive advantage, organizational impact",
        "key_metrics": ["net_benefit", "capacity_impact", "market_positioning"],
        "tone": "Big picture, strategic alignment, transformation potential",
        "objections": ["Strategic fit", "Change management", "Why now"],
        "relevant_dashboards": ["executive_summary", "or_utilization", "block_utilization"],
    },
    "coo": {
        "title": "COO",
        "focus": "Operational efficiency, process improvement, resource optimization",
        "key_metrics": ["block_utilization", "turnover_time", "capacity_gained"],
        "tone": "Operational impact, efficiency gains, practical implementation",
        "objections": ["Implementation complexity", "Staff adoption", "Timeline"],
        "relevant_dashboards": ["block_utilization", "turnover", "first_case", "or_utilization"],
    },
    "cno": {
        "title": "CNO",
        "focus": "Staff workflow, patient safety, nursing efficiency, overtime reduction",
        "key_metrics": ["overtime_savings", "workflow_impact", "staff_satisfaction"],
        "tone": "Staff-centric, workflow improvements, quality of care",
        "objections": ["Nursing workload", "Another system to learn", "Staff resistance"],
        "relevant_dashboards": ["first_case", "turnover", "case_delays", "scheduling_accuracy"],
    },
    "chief_of_staff": {
        "title": "Chief of Staff / CMO",
        "focus": "Surgeon engagement, block governance, clinical outcomes, peer data",
        "key_metrics": ["block_utilization", "surgeon_scorecards", "governance_enablement"],
        "tone": "Physician-focused, governance tools, peer benchmarking",
        "objections": ["Surgeon buy-in", "Data accuracy", "Privacy concerns"],
        "relevant_dashboards": ["surgeon_scorecard", "block_utilization", "cancellations"],
    },
    "or_manager": {
        "title": "OR Manager",
        "focus": "Daily operations, scheduling efficiency, turnover times, FCOTS",
        "key_metrics": ["fcots", "turnover_time", "cancellation_rate", "daily_workflow"],
        "tone": "Practical, day-to-day impact, actionable insights",
        "objections": ["Too much data", "Integration with current systems", "Training time"],
        "relevant_dashboards": ["first_case", "turnover", "cancellations", "scheduling_accuracy"],
    },
}


def _build_pitch_prompt(
    audience: str,
    facility_data: dict,
    opportunity_data: dict,
    roi_data: dict,
    dashboard_guidance: dict | None = None,
    focus_areas: list[str] | None = None,
    product_tier: str = "insights_only",
) -> str:
    """Build the prompt for generating the pitch."""
    profile = AUDIENCE_PROFILES.get(audience, AUDIENCE_PROFILES["cfo"])
    tier_config = PRODUCT_TIERS.get(product_tier, PRODUCT_TIERS["insights_only"])
    # Get all focus area configs
    focus_configs = [FOCUS_AREAS.get(fa) for fa in (focus_areas or []) if fa in FOCUS_AREAS]

    # Build product tier section
    tier_section = f"""
PRODUCT BEING PITCHED: {tier_config['label']} ({tier_config['price']})
Tagline: {tier_config['tagline']}
Key Features:
{chr(10).join('- ' + f for f in tier_config['key_features'])}
Value Proposition: {tier_config['value_proposition']}
"""

    # Build dashboard guidance section if available
    dashboard_section = ""
    if dashboard_guidance:
        dashboard_section = "\nKEY DASHBOARDS FOR THIS AUDIENCE:\n"
        for dashboard_key, guidance in dashboard_guidance.items():
            if guidance.get("success"):
                playbook = guidance.get("playbook", {})
                dashboard_section += f"""
**{playbook.get('dashboard_name', dashboard_key)}**
- What it shows: {playbook.get('what_it_shows', 'N/A')}
- Why it matters: {playbook.get('why_it_matters', 'N/A')}
- Example conversation: {playbook.get('conversations_enabled', ['N/A'])[0]}
"""

    # Build focus area section if provided (now supports multiple)
    focus_section = ""
    focus_labels = []
    all_talking_points = []
    all_preempt_objections = []

    if focus_configs:
        focus_labels = [fc['label'] for fc in focus_configs]
        for fc in focus_configs:
            all_talking_points.extend(fc['talking_points'])
            all_preempt_objections.extend(fc['preempt_objections'])
        # Dedupe objections
        all_preempt_objections = list(dict.fromkeys(all_preempt_objections))

        focus_section = f"""
PROSPECT'S KEY CHALLENGES: {', '.join(focus_labels)}
"""
        for fc in focus_configs:
            focus_section += f"""
**{fc['label']}**
- Pitch angle: {fc['pitch_angle']}
- Talking points: {'; '.join(fc['talking_points'])}
"""
        focus_section += f"""
Objections to preempt: {', '.join(all_preempt_objections)}
"""

    # Build challenge-specific instructions
    challenge_hook = f" Focus on their key challenges: {', '.join(focus_labels)}." if focus_labels else ""
    challenge_points = f" Lead with points related to: {', '.join(focus_labels)}." if focus_labels else ""
    challenge_dashboards = f" Emphasize dashboards that address: {', '.join(focus_labels)}." if focus_labels else ""
    challenge_objections = f" Include responses to: {', '.join(all_preempt_objections)}." if all_preempt_objections else ""

    return f"""You are preparing a sales pitch for {tier_config['label']} ({tier_config['price']}).
{tier_section}

AUDIENCE: {profile['title']}
Their focus: {profile['focus']}
Tone to use: {profile['tone']}
Likely objections: {', '.join(profile['objections'])}
{focus_section}
FACILITY DATA:
{json.dumps(facility_data, indent=2)}

BIGGEST OPPORTUNITY:
{json.dumps(opportunity_data, indent=2)}

ROI CALCULATION (USE THESE EXACT NUMBERS):
{json.dumps(roi_data, indent=2)}

IMPORTANT: Use the exact values from ROI CALCULATION above. The investment is shown in "investment_breakdown". Do NOT calculate or estimate - use the numbers provided.
{dashboard_section}
Generate a MEETING PREP CHEAT SHEET with these sections:

## Opening Hook
One sentence that will grab this {profile['title']}'s attention based on their specific numbers.{challenge_hook}

## Key Points (3 bullets)
The 3 most compelling points for this audience, with specific numbers from their data.{challenge_points}

## How Insights Delivers This Value
For this audience, explain HOW the dashboards help achieve these results. Reference specific dashboards and the conversations/actions they enable. This should NOT be generic - use the dashboard guidance provided above.{challenge_dashboards}

## The Ask
What you're asking for in this meeting (next steps).

## Objection Responses
For each likely objection, a 1-2 sentence response using their specific data.{challenge_objections}

## Numbers to Remember
The 3-4 key numbers to have ready (formatted for easy reference).

Keep the entire response under 500 words. Be specific to their numbers and dashboards, not generic.
"""


class PitchAgent:
    """
    Agentic pitch preparation - autonomously runs multiple tools
    and synthesizes into audience-specific meeting prep.
    """

    def __init__(self):
        self.client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        self.model_id = MODEL_CONFIG["sonnet"]["model_id"]

    def prepare_pitch(
        self,
        audience: str,
        current_inputs: dict,
        current_results: dict | None,
        tracker: TokenTracker,
        focus_areas: list[str] | None = None,
        product_tier: str = "insights_only",
    ) -> tuple[str, list[str]]:
        """
        Autonomously prepare a pitch for the specified audience and product tier.

        Args:
            audience: Target audience key (cfo, ceo, coo, cno, chief_of_staff, or_manager)
            current_inputs: Current ROI input values
            current_results: Current calculation results
            tracker: Token usage tracker
            focus_areas: Optional list of focus area keys (surgeon_governance, cancellations, etc.)
            product_tier: Product tier to pitch (insights_only, with_or_dashboard, with_day_of_boards)

        Returns:
            Tuple of (pitch_content, tools_used)
        """
        tools_used = []

        # Validate product tier
        if product_tier not in PRODUCT_TIERS:
            product_tier = "insights_only"

        # Get focus area configs if provided
        focus_configs = [FOCUS_AREAS.get(fa) for fa in (focus_areas or []) if fa in FOCUS_AREAS]

        # Step 1: Analyze the facility
        facility_data = execute_tool("analyze_facility", {}, current_inputs)
        tools_used.append("analyze_facility")

        # Step 2: Find biggest opportunity
        opportunity_data = execute_tool("find_biggest_opportunity", {}, current_inputs)
        tools_used.append("find_biggest_opportunity")

        # Step 3: Get ROI data - prioritize tier-specific data from tiered_results
        roi_data = None

        # Try to get tier-specific data from tiered_results
        if current_results and "tiered_results" in current_results:
            tiered = current_results.get("tiered_results", {})
            scenarios = tiered.get("scenarios", {})
            realistic_tiers = scenarios.get("realistic", {}).get("tiers", {})
            tier_data = realistic_tiers.get(product_tier, {})

            if tier_data:
                # Handle both dict and object formats
                if hasattr(tier_data, "net_benefit"):
                    roi_data = {
                        "net_benefit": tier_data.net_benefit,
                        "roi_percent": tier_data.roi_percent,
                        "payback_months": tier_data.payback_months,
                        "annual_cost": tier_data.annual_cost,
                        "annual_benefit": tier_data.annual_benefit,
                        "lifetime_net_benefit": getattr(tier_data, "lifetime_net_benefit", 0),
                        "lifetime_roi_percent": getattr(tier_data, "lifetime_roi_percent", 0),
                    }
                else:
                    roi_data = {
                        "net_benefit": tier_data.get("net_benefit", 0),
                        "roi_percent": tier_data.get("roi_percent", 0),
                        "payback_months": tier_data.get("payback_months", 0),
                        "annual_cost": tier_data.get("annual_cost", 0),
                        "annual_benefit": tier_data.get("annual_benefit", 0),
                        "lifetime_net_benefit": tier_data.get("lifetime_net_benefit", 0),
                        "lifetime_roi_percent": tier_data.get("lifetime_roi_percent", 0),
                    }

        # Fallback to base scenarios (Insights Only) if no tier data
        if not roi_data:
            if current_results and "scenarios" in current_results:
                scenarios = current_results.get("scenarios", {})
                realistic = scenarios.get("realistic", {})

                # Handle both dict and object formats
                if hasattr(realistic, "net_benefit"):
                    roi_data = {
                        "net_benefit": realistic.net_benefit,
                        "roi_percent": realistic.roi_percent,
                        "payback_months": realistic.payback_months,
                        "annual_cost": realistic.annual_cost,
                        "annual_benefit": realistic.annual_benefit,
                        "lifetime_net_benefit": getattr(realistic, "lifetime_net_benefit", 0),
                        "lifetime_roi_percent": getattr(realistic, "lifetime_roi_percent", 0),
                    }
                else:
                    roi_data = {
                        "net_benefit": realistic.get("net_benefit", 0),
                        "roi_percent": realistic.get("roi_percent", 0),
                        "payback_months": realistic.get("payback_months", 0),
                        "annual_cost": realistic.get("annual_cost", 0),
                        "annual_benefit": realistic.get("annual_benefit", 0),
                        "lifetime_net_benefit": realistic.get("lifetime_net_benefit", 0),
                        "lifetime_roi_percent": realistic.get("lifetime_roi_percent", 0),
                    }
            else:
                # Calculate if no results - for now just calculate base Insights
                from calculator import calculate_roi, calculate_tiered_roi
                from schemas import ROIInput
                roi_input = ROIInput(**current_inputs)

                # If requesting a non-Insights tier, calculate tiered results
                if product_tier != "insights_only":
                    tiered_result = calculate_tiered_roi(roi_input)
                    tier_data = tiered_result.scenarios["realistic"].tiers[product_tier]
                    roi_data = {
                        "net_benefit": tier_data.net_benefit,
                        "roi_percent": tier_data.roi_percent,
                        "payback_months": tier_data.payback_months,
                        "annual_cost": tier_data.annual_cost,
                        "annual_benefit": tier_data.annual_benefit,
                        "lifetime_net_benefit": tier_data.lifetime_net_benefit,
                        "lifetime_roi_percent": tier_data.lifetime_roi_percent,
                    }
                else:
                    result = calculate_roi(roi_input)
                    realistic = result.scenarios["realistic"]
                    roi_data = {
                        "net_benefit": realistic.net_benefit,
                        "roi_percent": realistic.roi_percent,
                        "payback_months": realistic.payback_months,
                        "annual_cost": realistic.annual_cost,
                        "annual_benefit": realistic.annual_benefit,
                        "lifetime_net_benefit": realistic.lifetime_net_benefit,
                        "lifetime_roi_percent": realistic.lifetime_roi_percent,
                    }

        # Add tier info to roi_data for context
        tier_config = PRODUCT_TIERS.get(product_tier, PRODUCT_TIERS["insights_only"])
        roi_data["product_tier"] = product_tier
        roi_data["tier_label"] = tier_config["label"]
        roi_data["tier_price"] = tier_config["price"]

        # Add explicit OR count and investment breakdown for clarity
        or_count = current_inputs.get("or_count", 10)
        roi_data["or_count"] = or_count
        roi_data["annual_investment"] = roi_data.get("annual_cost", 0)
        roi_data["investment_per_or"] = roi_data["annual_investment"] / or_count if or_count > 0 else 0
        roi_data["investment_breakdown"] = f"{tier_config['price']} x {or_count} ORs = ${roi_data['annual_investment']:,.0f}/year"

        # Step 4: Get dashboard guidance - prioritize focus area dashboards if provided
        profile = AUDIENCE_PROFILES.get(audience, AUDIENCE_PROFILES["cfo"])
        dashboard_guidance = {}

        # Determine which dashboards to fetch - focus areas take priority
        dashboards_to_fetch = []
        if focus_configs:
            # Start with focus area dashboards (from all selected focus areas), then add audience dashboards (deduped)
            for fc in focus_configs:
                for d in fc.get("primary_dashboards", []):
                    if d not in dashboards_to_fetch:
                        dashboards_to_fetch.append(d)
            for d in profile.get("relevant_dashboards", []):
                if d not in dashboards_to_fetch:
                    dashboards_to_fetch.append(d)
            dashboards_to_fetch = dashboards_to_fetch[:5]  # Top 5 for more context with multiple focus areas
        else:
            dashboards_to_fetch = profile.get("relevant_dashboards", [])[:3]

        for dashboard_key in dashboards_to_fetch:
            guidance = execute_tool(
                "get_dashboard_guidance",
                {"dashboard": dashboard_key},
                current_inputs
            )
            dashboard_guidance[dashboard_key] = guidance
            tools_used.append("get_dashboard_guidance")

        # Step 5: Generate objection responses - include focus area objections
        objection_responses = {}
        objections_to_handle = list(profile["objections"][:2])  # Start with audience objections
        if focus_configs:
            # Add focus-area specific objections from all selected focus areas
            for fc in focus_configs:
                for obj in fc.get("preempt_objections", []):
                    if obj not in objections_to_handle:
                        objections_to_handle.append(obj)
            objections_to_handle = objections_to_handle[:5]  # Cap at 5 for multiple focus areas

        for objection in objections_to_handle:
            response = execute_tool(
                "generate_objection_response",
                {"objection": objection},
                current_inputs
            )
            objection_responses[objection] = response
            tools_used.append("generate_objection_response")

        # Step 6: Synthesize into pitch using LLM
        prompt = _build_pitch_prompt(
            audience, facility_data, opportunity_data, roi_data,
            dashboard_guidance, focus_areas, product_tier
        )

        response = self.client.messages.create(
            model=self.model_id,
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}],
        )

        tracker.log_call(
            agent_name="pitch",
            input_tokens=response.usage.input_tokens,
            output_tokens=response.usage.output_tokens,
        )

        pitch_content = response.content[0].text

        return pitch_content, tools_used

    @staticmethod
    def get_available_audiences() -> dict:
        """Return available audience options."""
        return {key: profile["title"] for key, profile in AUDIENCE_PROFILES.items()}

    @staticmethod
    def get_available_focus_areas() -> dict:
        """Return available focus area options."""
        return {key: area["label"] for key, area in FOCUS_AREAS.items()}

    @staticmethod
    def get_available_tiers() -> dict:
        """Return available product tier options."""
        return {key: tier["label"] for key, tier in PRODUCT_TIERS.items()}
