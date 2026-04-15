"""
Tool executor - runs tools and returns results.
"""

from typing import Any

from benchmarks import ASSUMPTIONS, BENCHMARKS, SCENARIOS
from calculator import calculate_roi, calculate_tiered_roi, DEFAULT_CAPTURE_RATES, TIER_LABELS
from schemas import ProductTier, ROIInput


def _fmt(n: float) -> str:
    """Format number as currency string."""
    if n >= 0:
        return f"${n:,.0f}"
    return f"-${abs(n):,.0f}"


def _pct(n: float) -> str:
    """Format number as percentage."""
    return f"{n:.0f}%"


def execute_tool(tool_name: str, tool_input: dict, current_inputs: dict) -> dict[str, Any]:
    """
    Execute a tool and return its result.

    Args:
        tool_name: Name of the tool to execute
        tool_input: Input parameters for the tool
        current_inputs: Current ROI input values from the session

    Returns:
        Dict with tool result
    """
    if tool_name == "calculate_what_if":
        return _calculate_what_if(tool_input, current_inputs)
    elif tool_name == "compare_scenarios":
        return _compare_scenarios(tool_input, current_inputs)
    elif tool_name == "get_current_inputs":
        return _get_current_inputs(current_inputs)
    elif tool_name == "get_benchmark":
        return _get_benchmark(tool_input)
    elif tool_name == "explain_assumption":
        return _explain_assumption(tool_input)
    elif tool_name == "generate_objection_response":
        return _generate_objection_response(tool_input, current_inputs)
    elif tool_name == "find_biggest_opportunity":
        return _find_biggest_opportunity(current_inputs)
    elif tool_name == "analyze_facility":
        return _analyze_facility(current_inputs)
    elif tool_name == "get_dashboard_guidance":
        return execute_get_dashboard_guidance(tool_input)
    elif tool_name == "explain_how_insights_helps":
        return _explain_how_insights_helps(tool_input)
    elif tool_name == "compare_product_tiers":
        return _compare_product_tiers(tool_input, current_inputs)
    elif tool_name == "get_product_info":
        return _get_product_info(tool_input)
    else:
        return {"error": f"Unknown tool: {tool_name}"}


def _calculate_what_if(tool_input: dict, current_inputs: dict) -> dict:
    """Calculate ROI with modified inputs."""
    modifications = tool_input.get("modifications", {})

    # Merge current inputs with modifications
    modified = {**current_inputs, **modifications}

    try:
        # Get baseline for comparison
        baseline_input = ROIInput(**current_inputs)
        baseline = calculate_roi(baseline_input)
        baseline_realistic = baseline.scenarios["realistic"]

        # Get modified results
        roi_input = ROIInput(**modified)
        result = calculate_roi(roi_input)
        new_realistic = result.scenarios["realistic"]

        # Calculate differences
        benefit_diff = new_realistic.net_benefit - baseline_realistic.net_benefit
        roi_diff = new_realistic.roi_percent - baseline_realistic.roi_percent

        # Build formatted summary for easy reading
        mod_desc = ", ".join(f"{k}={v}" for k, v in modifications.items())
        summary = f"""Changes: {mod_desc}

REALISTIC SCENARIO COMPARISON:
- Before: {_fmt(baseline_realistic.net_benefit)} net benefit ({_pct(baseline_realistic.roi_percent)} ROI)
- After: {_fmt(new_realistic.net_benefit)} net benefit ({_pct(new_realistic.roi_percent)} ROI)
- Difference: {'+' if benefit_diff >= 0 else ''}{_fmt(benefit_diff)} ({'+' if roi_diff >= 0 else ''}{roi_diff:.0f}% ROI)"""

        return {
            "success": True,
            "summary": summary,
            "modifications_applied": modifications,
            "realistic_before": {
                "net_benefit": baseline_realistic.net_benefit,
                "roi_percent": baseline_realistic.roi_percent,
            },
            "realistic_after": {
                "net_benefit": new_realistic.net_benefit,
                "roi_percent": new_realistic.roi_percent,
            },
            "difference": {
                "net_benefit": benefit_diff,
                "roi_percent": roi_diff,
            }
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def _compare_scenarios(tool_input: dict, current_inputs: dict) -> dict:
    """Compare two scenarios side by side."""
    scenario_a = tool_input.get("scenario_a", "").lower()
    scenario_b = tool_input.get("scenario_b", "").lower()

    try:
        roi_input = ROIInput(**current_inputs)
        result = calculate_roi(roi_input)

        def get_scenario_data(name: str) -> dict:
            if name == "baseline":
                return {
                    "name": "baseline",
                    "description": "Current state with no improvements",
                    "annual_benefit": 0,
                    "net_benefit": -result.scenarios["realistic"].annual_cost,
                    "roi_percent": -100,
                }
            elif name in result.scenarios:
                s = result.scenarios[name]
                return {
                    "name": name,
                    "description": s.scenario_description,
                    "annual_benefit": s.annual_benefit,
                    "net_benefit": s.net_benefit,
                    "roi_percent": s.roi_percent,
                }
            else:
                return {"error": f"Unknown scenario: {name}"}

        a_data = get_scenario_data(scenario_a)
        b_data = get_scenario_data(scenario_b)

        if "error" in a_data or "error" in b_data:
            return {"success": False, "error": a_data.get("error") or b_data.get("error")}

        # Calculate differences
        benefit_diff = b_data.get("net_benefit", 0) - a_data.get("net_benefit", 0)
        roi_diff = b_data.get("roi_percent", 0) - a_data.get("roi_percent", 0)

        # Build formatted summary
        summary = f"""{scenario_a.upper()} vs {scenario_b.upper()}:
- {scenario_a.capitalize()}: {_fmt(a_data['net_benefit'])} net benefit ({_pct(a_data['roi_percent'])} ROI)
- {scenario_b.capitalize()}: {_fmt(b_data['net_benefit'])} net benefit ({_pct(b_data['roi_percent'])} ROI)
- Difference: {'+' if benefit_diff >= 0 else ''}{_fmt(benefit_diff)} ({'+' if roi_diff >= 0 else ''}{roi_diff:.0f}% ROI)"""

        return {
            "success": True,
            "summary": summary,
            "scenario_a": {"name": scenario_a, "net_benefit": a_data["net_benefit"], "roi_percent": a_data["roi_percent"]},
            "scenario_b": {"name": scenario_b, "net_benefit": b_data["net_benefit"], "roi_percent": b_data["roi_percent"]},
            "difference": {"net_benefit": benefit_diff, "roi_percent": roi_diff},
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def _get_current_inputs(current_inputs: dict) -> dict:
    """Return current input values."""
    annual_subscription = current_inputs.get("or_count", 0) * BENCHMARKS["insights_cost_per_or_per_year"]
    implementation_cost = current_inputs.get("implementation_cost", 0)
    year_1_total = annual_subscription + implementation_cost

    return {
        "success": True,
        "inputs": current_inputs,
        "insights_cost_per_or": BENCHMARKS["insights_cost_per_or_per_year"],
        "total_annual_subscription": annual_subscription,
        "implementation_cost": implementation_cost,
        "year_1_total_cost": year_1_total,
    }


def _get_benchmark(tool_input: dict) -> dict:
    """Get benchmark information for a metric."""
    metric = tool_input.get("metric", "")

    benchmarks_map = {
        "or_cost": {
            "metric": "OR Cost per Minute",
            "low": BENCHMARKS["or_cost_per_minute"]["low"],
            "high": BENCHMARKS["or_cost_per_minute"]["high"],
            "sources": BENCHMARKS["or_cost_per_minute"]["sources"],
            "interpretation": "Lower values are typical for community hospitals; higher values for academic medical centers with complex cases."
        },
        "revenue_per_case": {
            "metric": "Revenue per Case",
            "low": BENCHMARKS["revenue_per_case"]["low"],
            "high": BENCHMARKS["revenue_per_case"]["high"],
            "sources": BENCHMARKS["revenue_per_case"]["sources"],
            "interpretation": "Varies significantly by specialty ($1,634 ophthalmology to $6,419 orthopedics) and payer mix."
        },
        "block_utilization": {
            "metric": "Block Utilization",
            "target": "75-85%",
            "typical_range": "50-65%",
            "sources": BENCHMARKS["block_utilization_evidence"]["sources"],
            "interpretation": "Below 70% indicates significant opportunity. Above 85% may cause access issues. Published QI programs show +6-9pp improvements are achievable."
        },
        "prime_time_utilization": {
            "metric": "Prime Time Utilization",
            "target": f"{int(BENCHMARKS['prime_time_utilization_target']['value']*100)}%",
            "sources": BENCHMARKS["prime_time_utilization_target"]["sources"],
            "interpretation": "Measures actual surgical time vs available prime time. Best-in-class achieve 85%+."
        },
        "fcots": {
            "metric": "First Case On-Time Start",
            "target": f"{int(BENCHMARKS['fcots_target']['value']*100)}%",
            "sources": BENCHMARKS["fcots_target"]["sources"],
            "interpretation": "Late first cases create cascading delays. MetroHealth 2019 found 55% of first cases delayed with median 12-min delay, costing $312K/year in idle labor."
        },
        "turnover_time": {
            "metric": "Median Turnover Time",
            "target": f"{BENCHMARKS['turnover_target_minutes']['value']} minutes",
            "sources": BENCHMARKS["turnover_target_minutes"]["sources"],
            "interpretation": "Time from wheels out to wheels in. 25-30 min is achievable for most case types."
        },
        "cancellation_rate": {
            "metric": "Same-Day Cancellation Rate",
            "target": f"<{int(BENCHMARKS['cancellation_rate_target']['value']*100)}% best-in-class (national average 7-12%)",
            "sources": BENCHMARKS["cancellation_rate_target"]["sources"],
            "interpretation": "Penn 2013 found 59.2% of cancellations are preventable. Each cancellation wastes OR time and loses revenue."
        },
    }

    if metric in benchmarks_map:
        return {"success": True, **benchmarks_map[metric]}
    else:
        return {"success": False, "error": f"Unknown metric: {metric}"}


def _explain_assumption(tool_input: dict) -> dict:
    """Explain a calculation assumption."""
    assumption = tool_input.get("assumption", "")

    explanations = {
        "released_block_fill_rate": {
            "assumption": "Released Block Fill Rate",
            "value": f"{int(ASSUMPTIONS['released_block_fill_rate']*100)}%",
            "explanation": "When block utilization improves, not all 'unlocked' time gets filled with new cases. Only 15% of freed capacity typically converts to actual new cases due to scheduling friction, slot size constraints, surgeon availability, and demand variability.",
            "evidence": "A peer-reviewed Lean Six Sigma QI program (American Journal of Surgery, 2014) achieving +6pp block utilization improvement reported a 9% case volume increase. Back-calculating with partial attribution to block utilization implies fill rates of 14-28%. Our 15% sits at the low end — deliberately conservative for an analytics-only product without scheduling optimization capabilities.",
            "why_conservative": "Many ROI calculators assume 50-100% of freed time becomes revenue. Our 15% rate reflects real-world operational constraints and sits at the low end of published evidence."
        },
        "overtime_capture_rate": {
            "assumption": "Overtime Capture Rate",
            "value": f"{int(ASSUMPTIONS['overtime_capture_rate']*100)}%",
            "explanation": "Time saved from FCOTS and turnover improvements rarely translates to actual overtime reduction. Most time savings just mean finishing earlier within the scheduled block, not eliminating paid overtime. Only about 10% of saved minutes actually reduce OT costs.",
            "evidence": "No published benchmark exists for this specific conversion factor. MetroHealth 2019 data shows $79K nursing overtime out of $390K total delay costs (~20%), but our 10% accounts for the gap between time saved and actual OT labor cost reduction.",
            "why_conservative": "Conservative estimate — no published benchmark. Reality check: days ending earlier within scheduled time isn't the same as reducing overtime labor costs."
        },
        "block_utilization_impact": {
            "assumption": "Block Utilization as Primary Driver",
            "explanation": "Block utilization improvement is the PRIMARY value driver because retrospective analytics enable governance conversations. When leaders can see exactly which blocks are underutilized, they can have data-driven conversations about block reallocation. This unlocks capacity without adding ORs. IMPORTANT: If OR utilization is already high but block utilization is low, this indicates the facility is already good at backfilling unused block time with add-on cases. In this scenario, the ROI from unlocking MORE capacity is discounted because the facility can't absorb much more volume - they're already filling available time.",
            "mechanism": "Visibility -> Governance -> Block reallocation -> Unlocked capacity -> New cases",
            "evidence": "A Lean Six Sigma QI program (American Journal of Surgery, 2014) improved block utilization from 68% to 74% (+6pp) over 3 years with 9% case volume increase. MedStar Health improved from 51.5% to 60.2% (+8.7pp) across their system using a block utilization analytics tool. Our scenarios assume 2-6pp improvement — deliberately conservative compared to published results.",
            "edge_case": "High OR util + Low block util = ROI discount applied (already backfilling well)"
        },
        "utilization_gap_discount": {
            "assumption": "Utilization Gap Discount (High OR Util + Low Block Util)",
            "explanation": "When OR utilization is significantly higher than block utilization (e.g., 75% OR util vs 55% block util), this indicates the facility is already excellent at backfilling unused block time with add-on and urgent cases. In this scenario, improving block utilization won't generate as much new case revenue because the ORs are already being used - just not by the block owners. The ROI calculator applies a discount (30-70% of normal fill rate) to account for this.",
            "how_it_works": "The discount scales based on the gap: a 15+ point gap between OR util and block util triggers the discount. At 80% OR util with 55% block util (25-point gap), fill rate is discounted by ~50%. At 90% OR util, the discount can reach 70%.",
            "value_proposition_shifts": "For these facilities, the primary value of Insights shifts from 'add more cases' to: (1) Fairer block allocation based on actual utilization data, (2) Better governance and surgeon accountability, (3) Reduced friction in block committee decisions, (4) Visibility into which surgeons are underusing their blocks so time can be reallocated.",
            "example": "A facility with 55% block util but 80% OR util is already filling ~25 percentage points of time through add-ons. Improving block util to 60% won't add 5% more cases - that time is already being used. The value is in WHO gets to use that time (block governance) not WHETHER it gets used.",
            "evidence": "This is custom scaling logic without published methodology. The discount range (30-70%) is a conservative heuristic designed to prevent over-promising for facilities that are already effectively backfilling."
        },
        "cancellation_impact": {
            "assumption": "Cancellation Reduction",
            "explanation": "Cancellation reduction is the SECONDARY driver. Analytics reveal patterns in preventable cancellations. Once visible, processes can be improved. Each avoided cancellation protects scheduled revenue.",
            "mechanism": "Pattern visibility -> Root cause analysis -> Process improvement -> Fewer cancellations",
            "evidence": "Penn 2013 (4,261 elective cases) found 7.5% general OR cancellation rate with 59.2% preventable — primarily inadequate preoperative preparation (29.4%) and scheduling issues (20.2%). A 2023 analysis of 34,561 cases at a large US academic center found a 12% cancellation rate. National benchmark is 7-8% (IISE 2022).",
            "preventability": "59.2% of cancellations are preventable (Penn 2013). Our Insights tier captures 45% of cancellation value (shows patterns), while Day-of Boards captures 95% through PreOp Board readiness checks — aligning with the preventable fraction."
        },
        "fcots_impact": {
            "assumption": "FCOTS Improvement",
            "explanation": "First Case On-Time Start improvements contribute to overtime savings, not direct revenue. Late starts cascade through the day, but fixing them primarily helps finish on time rather than adding cases.",
            "impact_type": "Secondary - overtime savings only",
            "evidence": "MetroHealth 2019 found 55% of 3,604 first cases were delayed with median 12-min delay (IQR 6-24 min), resulting in $312K annual idle labor and $79K nursing overtime. Yale-New Haven 2020 achieved +15pp FCOTS improvement (62% to 77%), saving $4,023/week ($209K/year). Our calculator uses the 12-min median delay figure to estimate time savings per additional on-time case."
        },
        "turnover_impact": {
            "assumption": "Turnover Time Improvement",
            "explanation": "Turnover reduction also contributes primarily to overtime savings. While faster turnovers theoretically allow more cases, the effect is modest because case scheduling is usually based on historical patterns, not optimized real-time.",
            "impact_type": "Secondary - overtime savings only"
        },
        "reporting_capture_rate": {
            "assumption": "Reporting Capture Rate",
            "value": "50%",
            "explanation": "Insights automates data collection and report generation, but won't eliminate all manual reporting work. We conservatively assume 50% of manual reporting hours are saved. Some ad-hoc requests and custom analyses will still require staff time.",
            "why_conservative": "We don't assume 100% reporting automation - some manual work always remains."
        },
        "benefit_retention": {
            "assumption": "Benefit Retention (Years 2+)",
            "value": "80%",
            "explanation": "After the initial improvement year, we assume 80% of benefits persist in subsequent years. Some natural regression is expected as attention shifts, but data-driven governance helps sustain most gains. The default 80% is adjustable in the inputs.",
            "why_conservative": "We don't assume improvements compound year-over-year; instead, some regression is built in."
        },
        "reporting_savings": {
            "assumption": "Reporting Cost Savings",
            "explanation": "Many hospitals have staff (or hire consultants at $150-250/hr) to build OR reports manually. Insights automates this work. The calculation is: Weekly Reporting Hours × 52 weeks × Hourly Cost × 50% capture rate. This is an often-overlooked value driver.",
            "typical_hours": "5-20 hours/week for manual OR reporting is common",
            "typical_cost": "$35-55/hr for internal staff, $150-250/hr for consultants"
        },
        "lifetime_value": {
            "assumption": "Lifetime Contract Value",
            "explanation": "We calculate total value over the contract term (default 3 years). Year 1 gets full improvement benefits. Years 2+ retain 80% of Year 1 benefits (adjustable). This reflects that some regression is natural but data-driven governance sustains most gains.",
            "formula": "Lifetime = Year1 + (Year1 × retention_rate × remaining_years)"
        },
        "scenario_differences": {
            "assumption": "Scenario Differences",
            "conservative": SCENARIOS["conservative"],
            "realistic": SCENARIOS["realistic"],
            "optimistic": SCENARIOS["optimistic"],
            "explanation": "Scenarios differ in expected improvement levels and timeline. Conservative assumes minimal adoption; Realistic assumes active governance with regular scorecard reviews; Optimistic assumes strong executive sponsorship and surgeon engagement."
        },
    }

    if assumption in explanations:
        return {"success": True, **explanations[assumption]}
    else:
        return {"success": False, "error": f"Unknown assumption: {assumption}"}


def _generate_objection_response(tool_input: dict, current_inputs: dict) -> dict:
    """Generate a response to a sales objection based on current inputs."""
    objection = tool_input.get("objection", "").lower()

    # Get current ROI for context
    try:
        roi_input = ROIInput(**current_inputs)
        result = calculate_roi(roi_input)
        realistic = result.scenarios["realistic"]
    except Exception:
        realistic = None

    # Common objection patterns and responses
    responses = {
        "roi_too_high": {
            "objection_type": "ROI seems too high / unrealistic",
            "response": f"Our model is actually quite conservative. We only assume {int(ASSUMPTIONS['released_block_fill_rate']*100)}% of freed capacity converts to cases (vs 100% in many calculators). The primary value comes from block utilization governance - when leaders can see underutilization data, they can make informed reallocation decisions.",
            "proof_points": [
                "Conservative 15% fill rate vs industry assumption of 50-100%",
                "Primary driver is governance-enabled block reallocation, not operational speedups",
                "All benchmarks cite peer-reviewed sources"
            ]
        },
        "tried_before": {
            "objection_type": "We tried analytics before and it didn't work",
            "response": "Many analytics implementations fail because they focus on dashboards without driving action. LiveData Insights is designed for governance - we provide surgeon scorecards and block utilization reports specifically formatted for perioperative committee discussions. The value comes from the conversations the data enables, not just the data itself.",
            "proof_points": [
                "Designed for governance meetings, not just reporting",
                "Surgeon-level scorecards drive accountability",
                "Block utilization visibility enables informed reallocation decisions"
            ]
        },
        "surgeon_resistance": {
            "objection_type": "Our surgeons won't change / engage",
            "response": "Surgeon engagement often improves when they see objective data about their own performance compared to peers. The key is positioning analytics as a tool for surgeons to optimize their own block time, not as a punitive measure. Many surgeons appreciate having data to justify their block allocations.",
            "proof_points": [
                "Peer comparison motivates improvement",
                "Surgeons can use data to defend their block allocations",
                "Transparent methodology builds trust"
            ]
        },
        "budget": {
            "objection_type": "Budget constraints / cost concerns",
            "response": f"At $7,500 per OR per year, the investment is modest compared to the value of even one additional case per month. With {current_inputs.get('or_count', 10)} ORs, your total investment is ${current_inputs.get('or_count', 10) * 7500:,}. The realistic scenario shows {realistic.roi_percent if realistic else 'significant'}% ROI with payback in {realistic.payback_months if realistic else 'months'}.",
            "proof_points": [
                "Low per-OR cost relative to OR operational costs",
                "Rapid payback period",
                "No hardware or complex IT integration required"
            ]
        },
        "already_efficient": {
            "objection_type": "We're already efficient / high utilization",
            "response": f"Even facilities with strong metrics find opportunities. Your current block utilization of {current_inputs.get('block_utilization_pct', 55)}% has room for improvement toward the 75-85% target range. More importantly, analytics often reveal variation between surgeons and services that aggregate numbers hide.",
            "proof_points": [
                "Aggregate metrics hide surgeon-level variation",
                "Best-in-class facilities use analytics to maintain performance",
                "Continuous visibility prevents backsliding"
            ]
        }
    }

    # Try to match objection to a pattern
    matched = None
    if "roi" in objection or "too high" in objection or "unrealistic" in objection or "believe" in objection:
        matched = "roi_too_high"
    elif "tried" in objection or "before" in objection or "didn't work" in objection or "failed" in objection:
        matched = "tried_before"
    elif "surgeon" in objection or "doctor" in objection or "won't change" in objection or "resistance" in objection:
        matched = "surgeon_resistance"
    elif "budget" in objection or "cost" in objection or "expensive" in objection or "afford" in objection:
        matched = "budget"
    elif "efficient" in objection or "already" in objection or "good" in objection or "high utilization" in objection:
        matched = "already_efficient"

    if matched:
        return {"success": True, **responses[matched]}
    else:
        return {
            "success": True,
            "objection_type": "General objection",
            "response": "I'd recommend focusing on the governance value of retrospective analytics. The ROI comes from enabling data-driven conversations in perioperative committees, not from real-time interventions. When leaders can see objective utilization and efficiency data, they can make informed decisions about block allocation and process improvements.",
            "proof_points": [
                "Value is in governance enablement, not just dashboards",
                "Conservative assumptions throughout the model",
                "Peer-reviewed benchmark sources for credibility"
            ],
            "note": "Consider rephrasing the objection for a more specific response."
        }


def _find_biggest_opportunity(current_inputs: dict) -> dict:
    """Find the biggest improvement opportunity based on current inputs."""
    try:
        roi_input = ROIInput(**current_inputs)
        baseline = calculate_roi(roi_input)
        baseline_realistic = baseline.scenarios["realistic"]

        opportunities = []

        # Test block utilization improvement (if room to improve)
        if current_inputs.get("block_utilization_pct", 55) < 75:
            modified = {**current_inputs, "block_utilization_pct": min(75, current_inputs.get("block_utilization_pct", 55) + 10)}
            test_input = ROIInput(**modified)
            test_result = calculate_roi(test_input)
            incremental = test_result.scenarios["realistic"].net_benefit - baseline_realistic.net_benefit
            opportunities.append({
                "metric": "Block Utilization",
                "current": current_inputs.get("block_utilization_pct", 55),
                "target": modified["block_utilization_pct"],
                "incremental_benefit": incremental,
            })

        # Test cancellation rate reduction (if room to improve)
        if current_inputs.get("cancellation_rate_pct", 8) > 5:
            modified = {**current_inputs, "cancellation_rate_pct": max(5, current_inputs.get("cancellation_rate_pct", 8) - 2)}
            test_input = ROIInput(**modified)
            test_result = calculate_roi(test_input)
            incremental = test_result.scenarios["realistic"].net_benefit - baseline_realistic.net_benefit
            opportunities.append({
                "metric": "Cancellation Rate",
                "current": current_inputs.get("cancellation_rate_pct", 8),
                "target": modified["cancellation_rate_pct"],
                "incremental_benefit": incremental,
            })

        # Test FCOTS improvement (if room to improve)
        if current_inputs.get("fcots_pct", 70) < 90:
            modified = {**current_inputs, "fcots_pct": min(90, current_inputs.get("fcots_pct", 70) + 10)}
            test_input = ROIInput(**modified)
            test_result = calculate_roi(test_input)
            incremental = test_result.scenarios["realistic"].net_benefit - baseline_realistic.net_benefit
            opportunities.append({
                "metric": "First Case On-Time Start",
                "current": current_inputs.get("fcots_pct", 70),
                "target": modified["fcots_pct"],
                "incremental_benefit": incremental,
            })

        # Sort by incremental benefit
        opportunities.sort(key=lambda x: x["incremental_benefit"], reverse=True)

        # Build formatted summary
        if opportunities:
            top = opportunities[0]
            summary = f"""BIGGEST OPPORTUNITY: {top['metric']}
- Current: {_pct(top['current'])}
- Target: {_pct(top['target'])}
- Additional benefit: {_fmt(top['incremental_benefit'])}/year

Current realistic ROI: {_pct(baseline_realistic.roi_percent)}"""
        else:
            summary = f"Your metrics are already strong. Current realistic ROI: {_pct(baseline_realistic.roi_percent)}"

        return {
            "success": True,
            "summary": summary,
            "biggest_opportunity": opportunities[0]["metric"] if opportunities else None,
            "current_roi": baseline_realistic.roi_percent,
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def _analyze_facility(current_inputs: dict) -> dict:
    """Analyze facility based on entered inputs and compare to benchmarks."""
    try:
        # Extract key inputs
        or_count = current_inputs.get("or_count", 10)
        or_cost = current_inputs.get("or_cost_per_minute", 50)
        revenue = current_inputs.get("revenue_per_case", 2500)
        block_util = current_inputs.get("block_utilization_pct", 55)
        prime_util = current_inputs.get("prime_time_utilization_pct", 65)
        fcots = current_inputs.get("fcots_pct", 70)
        turnover = current_inputs.get("median_turnover_minutes", 35)
        cancellation = current_inputs.get("cancellation_rate_pct", 8)
        annual_cases = current_inputs.get("annual_cases", 10000)
        or_days = current_inputs.get("or_days_per_year", 250)

        # Classify facility size
        if or_count <= 6:
            facility_size = "small"
            size_desc = "Small facility (1-6 ORs)"
        elif or_count <= 15:
            facility_size = "medium"
            size_desc = "Mid-sized facility (7-15 ORs)"
        else:
            facility_size = "large"
            size_desc = "Large facility (16+ ORs)"

        # Classify facility type based on OR cost
        if or_cost <= 40:
            facility_type = "community"
            type_desc = "Community hospital cost structure"
        elif or_cost >= 55:
            facility_type = "academic"
            type_desc = "Academic/tertiary center cost structure"
        else:
            facility_type = "typical"
            type_desc = "Typical hospital cost structure"

        # Analyze each metric vs benchmarks
        metrics = []

        # Block utilization (target: 75-85%)
        if block_util < 65:
            metrics.append({
                "metric": "Block Utilization",
                "value": block_util,
                "target": "75-85%",
                "status": "below",
                "insight": f"At {_pct(block_util)}, significant room for improvement. This is your biggest ROI lever."
            })
        elif block_util < 75:
            metrics.append({
                "metric": "Block Utilization",
                "value": block_util,
                "target": "75-85%",
                "status": "moderate",
                "insight": f"At {_pct(block_util)}, approaching target but still has opportunity for block reallocation."
            })
        else:
            metrics.append({
                "metric": "Block Utilization",
                "value": block_util,
                "target": "75-85%",
                "status": "strong",
                "insight": f"At {_pct(block_util)}, you're at or above target. Focus on maintaining and other metrics."
            })

        # FCOTS (target: 90%)
        fcots_target = 90
        if fcots < 75:
            metrics.append({
                "metric": "First Case On-Time Start",
                "value": fcots,
                "target": f"{fcots_target}%",
                "status": "below",
                "insight": f"At {_pct(fcots)}, late starts are causing cascading delays throughout the day."
            })
        elif fcots < 85:
            metrics.append({
                "metric": "First Case On-Time Start",
                "value": fcots,
                "target": f"{fcots_target}%",
                "status": "moderate",
                "insight": f"At {_pct(fcots)}, room for improvement. Analytics can identify delay root causes."
            })
        else:
            metrics.append({
                "metric": "First Case On-Time Start",
                "value": fcots,
                "target": f"{fcots_target}%",
                "status": "strong",
                "insight": f"At {_pct(fcots)}, strong FCOTS discipline. Close to best-in-class."
            })

        # Turnover time (target: 25 min)
        turnover_target = 25
        if turnover > 40:
            metrics.append({
                "metric": "Turnover Time",
                "value": turnover,
                "target": f"{turnover_target} min",
                "status": "below",
                "insight": f"At {turnover} min, turnovers are eating into capacity. Benchmark is {turnover_target} min."
            })
        elif turnover > 30:
            metrics.append({
                "metric": "Turnover Time",
                "value": turnover,
                "target": f"{turnover_target} min",
                "status": "moderate",
                "insight": f"At {turnover} min, slightly above benchmark. Process improvements could help."
            })
        else:
            metrics.append({
                "metric": "Turnover Time",
                "value": turnover,
                "target": f"{turnover_target} min",
                "status": "strong",
                "insight": f"At {turnover} min, meeting or exceeding benchmark."
            })

        # Cancellation rate (target: <5%)
        cancel_target = 5
        if cancellation > 10:
            metrics.append({
                "metric": "Cancellation Rate",
                "value": cancellation,
                "target": f"<{cancel_target}%",
                "status": "below",
                "insight": f"At {_pct(cancellation)}, high cancellations are wasting OR time and losing revenue."
            })
        elif cancellation > 6:
            metrics.append({
                "metric": "Cancellation Rate",
                "value": cancellation,
                "target": f"<{cancel_target}%",
                "status": "moderate",
                "insight": f"At {_pct(cancellation)}, above target. Analytics can reveal preventable cancellation patterns."
            })
        else:
            metrics.append({
                "metric": "Cancellation Rate",
                "value": cancellation,
                "target": f"<{cancel_target}%",
                "status": "strong",
                "insight": f"At {_pct(cancellation)}, good cancellation control."
            })

        # Calculate annual revenue from annual cases
        annual_revenue = annual_cases * revenue
        annual_cost = or_count * BENCHMARKS["insights_cost_per_or_per_year"]

        # Identify strengths and weaknesses
        strengths = [m for m in metrics if m["status"] == "strong"]
        weaknesses = [m for m in metrics if m["status"] == "below"]
        moderate = [m for m in metrics if m["status"] == "moderate"]

        # ===== EDGE CASE FLAGS =====
        # Detect scenarios where ROI calculation needs context
        edge_case_flags = []

        # Flag 1: Low block util but high OR util (already backfilling well)
        utilization_gap = prime_util - block_util
        if utilization_gap > 15 and prime_util >= 70:
            edge_case_flags.append({
                "flag": "high_or_low_block",
                "severity": "info",
                "title": "High OR Utilization with Low Block Utilization",
                "message": f"Your OR utilization ({_pct(prime_util)}) is higher than block utilization ({_pct(block_util)}), indicating you're already good at backfilling unused block time. Primary ROI opportunity is governance efficiency and fairer block allocation, not case volume growth.",
                "roi_impact": "Capacity value is discounted in the ROI calculation."
            })

        # Flag 2: Small facility
        if or_count <= 4:
            edge_case_flags.append({
                "flag": "small_facility",
                "severity": "info",
                "title": "Small Facility",
                "message": f"With {or_count} ORs, you have less governance complexity than larger facilities. Value is primarily in visibility, benchmarking, and operational consistency rather than complex block committee governance.",
                "roi_impact": "ROI math is valid but absolute dollars are modest."
            })

        # Flag 3: Already high block utilization
        if block_util >= 75:
            edge_case_flags.append({
                "flag": "high_block_util",
                "severity": "info",
                "title": "Already Strong Block Utilization",
                "message": f"At {_pct(block_util)} block utilization, you're already at or near target. Limited opportunity for capacity improvement. Value shifts to maintaining performance and optimizing other metrics.",
                "roi_impact": "Block utilization improvement is capped with diminishing returns."
            })

        # Flag 4: Very low cancellation rate
        if cancellation < 4:
            edge_case_flags.append({
                "flag": "low_cancellation",
                "severity": "info",
                "title": "Already Low Cancellation Rate",
                "message": f"At {_pct(cancellation)} cancellation rate, you're near best-in-class. Limited opportunity for further reduction.",
                "roi_impact": "Cancellation protection value is reduced in the calculation."
            })

        # Flag 5: Very high cancellation rate (systemic issues)
        if cancellation > 12:
            edge_case_flags.append({
                "flag": "high_cancellation",
                "severity": "warning",
                "title": "Very High Cancellation Rate",
                "message": f"At {_pct(cancellation)} cancellation rate, this suggests systemic issues (patient selection, pre-op processes, etc.) that may require process changes beyond analytics visibility.",
                "roi_impact": "Analytics will help identify patterns, but improvement may require additional operational changes."
            })

        # Flag 6: Already excellent FCOTS
        if fcots >= 85:
            edge_case_flags.append({
                "flag": "high_fcots",
                "severity": "info",
                "title": "Already Strong First Case Starts",
                "message": f"At {_pct(fcots)} FCOTS, you're near best-in-class. Limited opportunity for FCOTS improvement.",
                "roi_impact": "FCOTS-related overtime savings are reduced."
            })

        # Flag 7: Already fast turnover
        if turnover <= 30:
            edge_case_flags.append({
                "flag": "fast_turnover",
                "severity": "info",
                "title": "Already Fast Turnovers",
                "message": f"At {turnover} min median turnover, you're at or near benchmark. Limited opportunity for turnover improvement.",
                "roi_impact": "Turnover-related overtime savings are reduced."
            })

        # Build summary
        summary_parts = [f"FACILITY PROFILE: {size_desc}, {type_desc}"]
        summary_parts.append(f"Annual volume: ~{annual_cases:,.0f} cases ({_fmt(annual_revenue)} revenue)")
        summary_parts.append(f"LiveData investment: {_fmt(annual_cost)}/year")
        summary_parts.append("")

        # Add edge case flags to summary if present
        if edge_case_flags:
            summary_parts.append("IMPORTANT CONSIDERATIONS:")
            for flag in edge_case_flags:
                summary_parts.append(f"- {flag['title']}: {flag['message']}")
            summary_parts.append("")

        if weaknesses:
            summary_parts.append("AREAS FOR IMPROVEMENT:")
            for w in weaknesses:
                summary_parts.append(f"- {w['metric']}: {w['insight']}")

        if moderate:
            summary_parts.append("MODERATE OPPORTUNITIES:")
            for m in moderate:
                summary_parts.append(f"- {m['metric']}: {m['insight']}")

        if strengths:
            summary_parts.append("STRENGTHS:")
            for s in strengths:
                summary_parts.append(f"- {s['metric']}: {s['insight']}")

        return {
            "success": True,
            "summary": "\n".join(summary_parts),
            "facility_profile": {
                "size": facility_size,
                "size_description": size_desc,
                "type": facility_type,
                "type_description": type_desc,
                "annual_cases": annual_cases,
                "annual_revenue": annual_revenue,
                "insights_investment": annual_cost,
            },
            "metrics_analysis": metrics,
            "strengths": [s["metric"] for s in strengths],
            "weaknesses": [w["metric"] for w in weaknesses],
            "edge_case_flags": edge_case_flags,
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


# ============================================================
# DASHBOARD GUIDANCE PLAYBOOKS
# Based on actual LiveData Insights dashboards
# ============================================================

DASHBOARD_PLAYBOOKS = {
    # === BLOCK UTILIZATION (drives Unlocked Capacity) ===
    "block_utilization": {
        "dashboard_name": "Block Utilization",
        "related_dashboards": ["Single Day Block Utilization", "Block Utilization Trends"],
        "drives_metric": "Unlocked Capacity Revenue",
        "what_it_shows": "How much of each allocated surgeon block is used for actual surgical time. High-value for block governance: identifies consistently underused blocks, enabling fair reallocation and better use of surgical capacity.",
        "why_it_matters": "Underutilized ORs are costly. This metric supports financial optimization by highlighting capacity gaps and opportunities to grow surgical volume without adding infrastructure.",
        "patterns_to_look_for": [
            "Surgeons consistently below 60-65% block utilization",
            "Service lines with mismatched block allocation vs. actual demand",
            "Day-of-week patterns (e.g., Fridays consistently underutilized)",
            "Blocks that are released late (hard to backfill)"
        ],
        "conversations_enabled": [
            "Block committee: 'Dr. Smith, your Tuesday block averaged 52% last quarter. Should we adjust to a half-day?'",
            "Reallocation: 'Orthopedics releases 30% of blocks within 3 days - can we auto-reassign to waitlist cases?'",
            "Strategic planning: 'We have 200 hours of unused capacity monthly - here's where it's concentrated'"
        ],
        "typical_actions": [
            "Right-size blocks for low utilizers (full day → half day)",
            "Establish minimum utilization thresholds for block retention",
            "Implement earlier release requirements",
            "Create block-sharing arrangements between surgeons"
        ],
        "related_views": "Use 'Single Day Block Utilization' for daily huddles and 'Block Utilization Trends' for monthly/quarterly governance reviews.",
        "timeline": "3-6 months to see improvements after governance changes"
    },

    # === SURGEON PERFORMANCE (drives multiple metrics) ===
    "surgeon_scorecard": {
        "dashboard_name": "Surgeon Scorecard",
        "related_dashboards": ["Surgeon Drilldown"],
        "drives_metric": "Block Utilization, On-Time Starts, Cancellations",
        "what_it_shows": "Aggregated KPIs for individual surgeons including on-time starts, cancellations, and block utilization. Promotes transparency, accountability, and self-improvement.",
        "why_it_matters": "Empowers leadership to coach, recognize, or intervene with objective data. Enables root cause analysis for performance gaps and supports a culture of continuous improvement.",
        "patterns_to_look_for": [
            "Surgeons with high cancellation rates vs. peers in same specialty",
            "Consistent late first-case starts by specific surgeons",
            "Case duration variance (scheduled vs. actual) indicating poor scheduling accuracy",
            "Block utilization outliers compared to similar-volume peers"
        ],
        "conversations_enabled": [
            "Performance reviews: 'Your on-time start rate is 45% vs. department average of 72%'",
            "Peer benchmarking: 'Here's how your metrics compare to other high-volume orthopedic surgeons'",
            "Targeted coaching: 'Your cancellation rate spiked 3x last month - let's understand why'"
        ],
        "typical_actions": [
            "Share scorecards monthly with department chiefs",
            "Use in surgeon credentialing and privileging discussions",
            "Identify top performers to mentor struggling colleagues",
            "Set improvement targets with accountability checkpoints"
        ],
        "related_views": "Use 'Surgeon Drilldown' for detailed performance view of a single surgeon over time, useful for peer review processes.",
        "timeline": "6-12 months for behavior change; requires consistent messaging"
    },

    # === CASE CANCELLATIONS (drives Cancellation Protection) ===
    "cancellations": {
        "dashboard_name": "Case Cancellations",
        "drives_metric": "Cancellation Protection (Revenue Saved)",
        "what_it_shows": "Frequency, timing, and reasons for surgical case cancellations. Identifies patterns in preventable vs. non-preventable cancellations by surgeon, service line, and reason code.",
        "why_it_matters": "Cancellations are a major source of lost revenue and resource waste. Identifying patterns enables proactive prevention, better resource planning, and improved surgeon-patient coordination.",
        "patterns_to_look_for": [
            "High 'patient no-show' rates for specific surgeons (scheduling process issue?)",
            "Spikes in 'medical clearance' cancellations (pre-op process gap?)",
            "Day-before vs. day-of cancellations (different root causes, different interventions)",
            "Seasonal patterns or day-of-week trends"
        ],
        "conversations_enabled": [
            "Process improvement: '40% of cancellations are medical clearance issues - let's review pre-op workflow'",
            "Surgeon-specific: 'Dr. Jones has 3x the cancellation rate - 60% are patient no-shows. Is the office confirming appointments?'",
            "Financial impact: 'Same-day cancellations cost us $180K last quarter in empty OR time'"
        ],
        "typical_actions": [
            "Implement pre-op call protocols 48-72 hours before surgery",
            "Standardize medical clearance requirements and timing",
            "Create cancellation review meetings (weekly or monthly)",
            "Track trends by reason code to measure intervention effectiveness"
        ],
        "timeline": "3-6 months to reduce preventable cancellations with focused effort"
    },

    # === FIRST CASE ON-TIME STARTS (drives Overtime Savings) ===
    "first_case": {
        "dashboard_name": "First Case On-Time Starts",
        "drives_metric": "Overtime Savings",
        "what_it_shows": "Percent of first cases of the day that begin on time, broken down by service line, surgeon, or OR.",
        "why_it_matters": "First case delays ripple through the entire day, reducing throughput and increasing overtime. Tracking this metric drives surgical discipline, boosts OR utilization, and improves staff satisfaction.",
        "patterns_to_look_for": [
            "Specific surgeons or service lines with chronic late starts",
            "Common delay reasons (patient late, anesthesia, surgeon, room setup)",
            "Day-of-week patterns (Mondays often worse)",
            "Correlation between late first case and overtime that day"
        ],
        "conversations_enabled": [
            "Accountability: 'OR 5 started late 80% of Tuesdays last month - surgeon was the delay reason each time'",
            "Process improvement: 'Anesthesia-related delays are 3x higher than peer hospitals - what's different?'",
            "Incentive alignment: 'On-time first cases correlate with 45 minutes less overtime on average'"
        ],
        "typical_actions": [
            "Establish clear 'wheels in' time expectations with surgeons",
            "Pre-position patients in pre-op holding before scheduled start",
            "Daily huddles to review previous day's delays and root causes",
            "Track delay reason codes to identify systemic issues"
        ],
        "timeline": "2-4 months for improvement with consistent focus and accountability"
    },

    # === TURNOVER ANALYSIS (drives Overtime Savings) ===
    "turnover": {
        "dashboard_name": "Turnover Analysis",
        "drives_metric": "Overtime Savings",
        "what_it_shows": "Time between the end of one case and the start of the next in the same room. Identifies process breakdowns and variability.",
        "why_it_matters": "Long or inconsistent turnovers waste OR time. This dashboard helps pinpoint process breakdowns and reduce idle time, labor costs, and OR inefficiency.",
        "patterns_to_look_for": [
            "High variance in turnover times (some fast, some very slow)",
            "Service line differences (ortho equipment setup takes longer than general)",
            "Specific ORs or staff shifts with consistently slow turnovers",
            "Best performers who can share techniques with others"
        ],
        "conversations_enabled": [
            "Best practice sharing: 'OR 3 team averages 18 min turnover - what are they doing differently?'",
            "Resource planning: 'Ortho turnovers average 35 min vs. 20 min for general - need dedicated setup help'",
            "Process improvement: 'Waiting for instruments is our #1 delay - EVS isn't the bottleneck'"
        ],
        "typical_actions": [
            "Parallel processing: start cleaning while patient is transferred out",
            "Pre-stage equipment and supplies for the next case",
            "Set turnover targets by case type/complexity",
            "Recognize and reward consistently fast turnover teams"
        ],
        "timeline": "2-4 months for measurable improvement with team engagement"
    },

    # === OR UTILIZATION (drives Unlocked Capacity) ===
    "or_utilization": {
        "dashboard_name": "Operating Room Utilization",
        "related_dashboards": ["Active Rooms"],
        "drives_metric": "Unlocked Capacity Revenue",
        "what_it_shows": "Percentage of available OR time that is actually used for surgeries. Shows utilization across ORs, days, and departments.",
        "why_it_matters": "Underutilized ORs are costly. This metric supports financial optimization by highlighting capacity gaps and opportunities to grow surgical volume without adding infrastructure.",
        "patterns_to_look_for": [
            "ORs with consistently low utilization (candidates for consolidation)",
            "High-demand days where capacity is maxed out",
            "Service lines that could absorb more volume",
            "Gaps between staffed hours and actual surgical activity"
        ],
        "conversations_enabled": [
            "Capacity planning: 'We're at 85% utilization M-Th but only 60% on Fridays - growth opportunity'",
            "Staffing alignment: 'We staff 12 ORs but average only 9 active - can we flex staffing?'",
            "Service line growth: 'Ortho is at 95% - they need another block, cardiac is at 55%'"
        ],
        "typical_actions": [
            "Align staffing with actual demand patterns",
            "Identify days/times with capacity for growth",
            "Consolidate underutilized ORs on slow days",
            "Support service line growth discussions with data"
        ],
        "related_views": "Use 'Active Rooms' to see how many ORs were actually in use during staffed hours - helps justify staffing adjustments.",
        "timeline": "Ongoing metric for strategic planning and capacity decisions"
    },

    # === CASE SCHEDULING ACCURACY (drives efficiency) ===
    "scheduling_accuracy": {
        "dashboard_name": "Case Scheduling Accuracy",
        "related_dashboards": ["Procedure Case Duration"],
        "drives_metric": "OR Efficiency, Overtime Savings",
        "what_it_shows": "The accuracy of estimated vs. actual case duration. Shows which procedures, surgeons, or service lines have the biggest scheduling gaps.",
        "why_it_matters": "Poor scheduling accuracy causes bottlenecks and underuse. Improving this metric enhances planning, staff workflows, and OR predictability.",
        "patterns_to_look_for": [
            "Procedures consistently scheduled too short (causes overtime)",
            "Procedures scheduled too long (wastes capacity)",
            "Surgeons whose actual times differ significantly from scheduled",
            "Service lines with high variance between scheduled and actual"
        ],
        "conversations_enabled": [
            "Template updates: 'Lap chole is scheduled for 60 min but averages 85 - let's update the template'",
            "Surgeon coaching: 'Your total joints run 30% longer than scheduled - affecting the whole day'",
            "Planning improvement: 'We're systematically underestimating ortho cases - here's the data'"
        ],
        "typical_actions": [
            "Update scheduling templates based on actual procedure medians",
            "Review surgeon-specific adjustments for consistent outliers",
            "Build buffer time expectations into scheduling rules",
            "Use historical data when scheduling new or rare procedures"
        ],
        "related_views": "Use 'Procedure Case Duration' to see actual median surgical time by procedure or surgeon for template updates.",
        "timeline": "1-2 months for template updates; ongoing improvement"
    },

    # === CASE DELAYS (drives accountability) ===
    "case_delays": {
        "dashboard_name": "Case Delays",
        "drives_metric": "Overtime Savings, Staff Satisfaction",
        "what_it_shows": "Reasons and duration of intra-day case delays. Provides transparent delay attribution (anesthesia, surgeon, equipment, patient, etc.).",
        "why_it_matters": "Reduces finger-pointing by providing objective delay data. Helps departments collaborate to improve efficiency and reduce overtime.",
        "patterns_to_look_for": [
            "Most common delay reasons across the department",
            "Specific surgeons or service lines with frequent delays",
            "Equipment or room setup issues that recur",
            "Delays that cluster at certain times of day"
        ],
        "conversations_enabled": [
            "Objective attribution: 'Last month, 40% of delays were surgeon-related, 25% anesthesia, 20% equipment'",
            "Targeted improvement: 'Waiting for pathology results caused 50 hours of delay - can we get stat results?'",
            "Cross-department collaboration: 'Anesthesia delays spike at shift change - let's look at handoff process'"
        ],
        "typical_actions": [
            "Review delay reasons in daily/weekly huddles",
            "Assign ownership for reducing specific delay categories",
            "Track trends over time to measure improvement",
            "Use data to prioritize process improvement projects"
        ],
        "timeline": "Ongoing visibility tool; improvements vary by root cause"
    },

    # === EXECUTIVE SUMMARY (drives strategic decisions) ===
    "executive_summary": {
        "dashboard_name": "Executive Summary",
        "drives_metric": "All Metrics - Strategic Overview",
        "what_it_shows": "A top-line view of key perioperative metrics across scheduling, utilization, delays, and performance. Compares current period to previous periods.",
        "why_it_matters": "Gives C-suite leaders instant visibility into surgical operations, enabling data-driven strategic decisions and identifying where to act for greatest ROI.",
        "patterns_to_look_for": [
            "Metrics trending up or down vs. previous periods",
            "Areas that are improving vs. areas that need attention",
            "Seasonal patterns in key metrics",
            "Impact of recent initiatives or changes"
        ],
        "conversations_enabled": [
            "Board reporting: 'Here's our OR performance summary for the quarter'",
            "Strategic planning: 'Utilization is up 3 points, cancellations down 15% - our initiatives are working'",
            "Resource allocation: 'First case on-time starts dropped - we need to refocus there'"
        ],
        "typical_actions": [
            "Use for monthly/quarterly leadership reviews",
            "Identify which specific dashboards to drill into",
            "Track progress on strategic periop initiatives",
            "Set organizational performance targets"
        ],
        "timeline": "Ongoing strategic visibility tool"
    },

    # === REPORTING AUTOMATION (drives Reporting Cost Savings) ===
    "automated_reporting": {
        "dashboard_name": "Self-Service Dashboards & Reporting",
        "drives_metric": "Reporting Cost Savings",
        "what_it_shows": "All Insights dashboards provide self-serve drilldowns with next-day visibility, eliminating dependence on report writers and enabling faster, defensible perioperative decisions.",
        "why_it_matters": "Built on deep perioperative data expertise - applies clinical periop logic to messy EHR data. Normalizes and validates data, excluding cases missing critical timing milestones to protect metric integrity. Provides clean, trusted metrics leaders can act on.",
        "patterns_to_look_for": [
            "Reports that staff currently build manually each week/month",
            "Data requests that take hours or days to fulfill",
            "Inconsistent metrics across different report versions or sources",
            "Leadership requests that require IT or analyst involvement"
        ],
        "conversations_enabled": [
            "Time savings: 'This monthly board report used to take 8 hours - now it's always current and self-serve'",
            "Self-service: 'You can filter by surgeon, date range, or service line without asking IT or waiting for a report'",
            "Data trust: 'Everyone sees the same utilization number - no more spreadsheet version confusion'"
        ],
        "typical_actions": [
            "Identify recurring manual reports and retire them",
            "Train OR leadership on self-service dashboard access",
            "Establish Insights as the source of truth for OR metrics",
            "Redirect analyst time from report building to improvement work"
        ],
        "timeline": "Immediate time savings once users are trained"
    }
}


def execute_get_dashboard_guidance(tool_input: dict) -> dict:
    """Return actionable guidance for using a specific Insights dashboard."""
    dashboard = tool_input.get("dashboard")

    if dashboard not in DASHBOARD_PLAYBOOKS:
        return {
            "success": False,
            "error": f"Unknown dashboard: {dashboard}. Valid options: {', '.join(DASHBOARD_PLAYBOOKS.keys())}"
        }

    playbook = DASHBOARD_PLAYBOOKS[dashboard]

    # Build a structured response
    guidance_parts = [
        f"**{playbook['dashboard_name']}**",
        f"Drives: {playbook['drives_metric']}",
        "",
        f"**What It Shows:** {playbook['what_it_shows']}",
        "",
        f"**Why It Matters:** {playbook['why_it_matters']}",
        "",
        "**Patterns to Look For:**"
    ]
    for pattern in playbook['patterns_to_look_for']:
        guidance_parts.append(f"• {pattern}")

    guidance_parts.append("")
    guidance_parts.append("**Conversations This Enables:**")
    for conv in playbook['conversations_enabled']:
        guidance_parts.append(f"• {conv}")

    guidance_parts.append("")
    guidance_parts.append("**Typical Actions:**")
    for action in playbook['typical_actions']:
        guidance_parts.append(f"• {action}")

    guidance_parts.append("")
    guidance_parts.append(f"**Timeline:** {playbook['timeline']}")

    # Add related views/dashboards if present
    if playbook.get('related_views'):
        guidance_parts.append(f"**Related Views:** {playbook['related_views']}")
    if playbook.get('related_dashboards'):
        guidance_parts.append(f"**Related Dashboards:** {', '.join(playbook['related_dashboards'])}")

    return {
        "success": True,
        "dashboard": dashboard,
        "guidance": "\n".join(guidance_parts),
        "playbook": playbook
    }


# ============================================================
# HOW INSIGHTS HELPS - Maps improvement goals to dashboards
# ============================================================

IMPROVEMENT_GOAL_MAPPING = {
    "block_utilization": {
        "goal": "Improve Block Utilization & Unlock Capacity",
        "roi_connection": "This is the PRIMARY value driver - unlocking capacity generates new case revenue.",
        "how_insights_helps": "Insights provides visibility into which blocks are underutilized, by whom, and by how much. This data enables governance conversations that were previously impossible without hours of manual analysis.",
        "key_dashboards": ["block_utilization", "surgeon_scorecard"],
        "mechanism": [
            "1. Block Utilization Dashboard shows exactly which surgeon blocks are underused",
            "2. Data enables fair, objective governance conversations in block committees",
            "3. Surgeons can see their own utilization compared to peers",
            "4. Underused blocks can be right-sized or reallocated to surgeons who need capacity",
            "5. Released blocks become available for waitlist cases and new surgeons"
        ],
        "typical_improvement": "4-6 percentage points improvement in 6-9 months with active governance",
        "key_insight": "The value isn't in the dashboard itself - it's in the conversations and decisions the data enables."
    },
    "cancellations": {
        "goal": "Reduce Same-Day Cancellations",
        "roi_connection": "Each avoided cancellation protects scheduled revenue and reduces wasted OR time.",
        "how_insights_helps": "Insights reveals cancellation patterns by surgeon, reason, day of week, and timing. This visibility enables targeted interventions instead of generic process changes.",
        "key_dashboards": ["cancellations", "scheduling_accuracy"],
        "mechanism": [
            "1. Cancellation Dashboard shows patterns: which surgeons, which reasons, when",
            "2. Identify root causes: Are cancellations due to patient issues? Pre-op gaps? Scheduling?",
            "3. Target interventions to the actual problems (not generic 'reduce cancellations' initiatives)",
            "4. Track which interventions work and which don't",
            "5. Hold teams accountable with objective data"
        ],
        "typical_improvement": "15-25% reduction in preventable cancellations within 3-6 months",
        "key_insight": "Most cancellations have patterns. Once you can see the patterns, you can break them."
    },
    "first_case_starts": {
        "goal": "Improve First Case On-Time Starts (FCOTS)",
        "roi_connection": "Late first cases cascade through the day, causing overtime and reducing throughput.",
        "how_insights_helps": "Insights tracks FCOTS by surgeon, OR, day, and delay reason. This enables root cause analysis instead of blame games.",
        "key_dashboards": ["first_case", "case_delays"],
        "mechanism": [
            "1. First Case Dashboard shows who starts late, how often, and why",
            "2. Delay reasons are categorized: patient, surgeon, anesthesia, room setup, etc.",
            "3. Identify systemic issues vs. individual behavior patterns",
            "4. Share data in daily huddles to drive accountability",
            "5. Track improvement over time to see if interventions work"
        ],
        "typical_improvement": "5-10 percentage point improvement in 2-4 months with focused effort",
        "key_insight": "FCOTS is usually a process problem, not a people problem. Data helps identify which process."
    },
    "turnover_time": {
        "goal": "Reduce Turnover Time Between Cases",
        "roi_connection": "Faster turnovers mean more cases fit in the day and less overtime.",
        "how_insights_helps": "Insights benchmarks turnover times by procedure type, team, and OR. This identifies best practices and outliers.",
        "key_dashboards": ["turnover", "or_utilization"],
        "mechanism": [
            "1. Turnover Dashboard shows median and variance by OR, team, procedure type",
            "2. Identify best performers who can share techniques",
            "3. See which turnovers are slow due to equipment, cleaning, or staffing",
            "4. Set realistic targets by case type (ortho setup differs from general)",
            "5. Track progress and celebrate improvements"
        ],
        "typical_improvement": "2-5 minute reduction in median turnover over 2-4 months",
        "key_insight": "Turnover variability is often more impactful than average turnover. Reducing outliers helps more than shaving seconds off every case."
    },
    "overtime": {
        "goal": "Reduce Staff Overtime",
        "roi_connection": "Overtime is costly and hurts staff satisfaction. Efficiency gains reduce unplanned late finishes.",
        "how_insights_helps": "Insights connects the dots: late first cases + slow turnovers + case duration surprises = overtime. Data shows which factors contribute most.",
        "key_dashboards": ["first_case", "turnover", "scheduling_accuracy", "case_delays"],
        "mechanism": [
            "1. Identify the biggest contributors to late finishes",
            "2. First Case Dashboard: Are late starts causing cascade delays?",
            "3. Turnover Dashboard: Are long turnovers eating into the day?",
            "4. Scheduling Accuracy: Are cases taking longer than scheduled?",
            "5. Attack the biggest contributor first, then move to the next"
        ],
        "typical_improvement": "15% reduction in overtime hours over 3-6 months with multi-factor approach",
        "key_insight": "Overtime is a symptom. Insights helps you find and fix the root causes."
    },
    "surgeon_accountability": {
        "goal": "Enable Surgeon Accountability & Governance",
        "roi_connection": "Objective data enables fair governance conversations that drive improvement without confrontation.",
        "how_insights_helps": "Surgeon Scorecards provide individual performance metrics compared to peers. This enables coaching and accountability with data, not opinions.",
        "key_dashboards": ["surgeon_scorecard", "block_utilization", "cancellations"],
        "mechanism": [
            "1. Surgeon Scorecard shows each surgeon's metrics vs. department and peer averages",
            "2. Block utilization, on-time starts, cancellations, case duration accuracy",
            "3. Share scorecards with department chiefs for peer review",
            "4. Identify top performers who can mentor struggling colleagues",
            "5. Use in block committee decisions for fair, data-based allocation"
        ],
        "typical_improvement": "Governance improvements typically take 6-12 months to fully materialize",
        "key_insight": "Surgeons respond to peer comparison data. Most want to perform well when they can see how they compare."
    },
    "executive_visibility": {
        "goal": "Provide Executive-Level OR Visibility",
        "roi_connection": "C-suite leaders can make strategic decisions faster with instant access to trusted OR metrics.",
        "how_insights_helps": "Executive Summary provides a single source of truth for perioperative performance. No more waiting for manual reports or conflicting spreadsheets.",
        "key_dashboards": ["executive_summary", "or_utilization", "block_utilization"],
        "mechanism": [
            "1. Executive Summary shows all key metrics in one view",
            "2. Trend lines show whether metrics are improving or declining",
            "3. Drill down to understand what's driving changes",
            "4. Use for monthly board reports and quarterly strategic reviews",
            "5. Identify where to focus improvement initiatives based on data"
        ],
        "typical_improvement": "Immediate value - executives have visibility from day one",
        "key_insight": "The real value is faster, more confident decision-making based on trusted data."
    },
    "reporting_automation": {
        "goal": "Automate Manual Reporting & Save FTE Time",
        "roi_connection": "Hours of manual spreadsheet work are replaced with self-service dashboards.",
        "how_insights_helps": "Insights provides next-day visibility into all OR metrics without manual data pulls, spreadsheet manipulation, or report building. Staff can redirect time from reporting to improvement work.",
        "key_dashboards": ["automated_reporting", "executive_summary"],
        "mechanism": [
            "1. Identify recurring manual reports (weekly, monthly, quarterly)",
            "2. Insights provides the same metrics with automatic daily refresh",
            "3. Self-service access means no waiting for IT or analysts",
            "4. Consistent methodology = no more 'whose numbers are right?' debates",
            "5. Redirect analyst time from report building to process improvement"
        ],
        "typical_improvement": "50% reduction in manual reporting hours is conservative",
        "key_insight": "The hidden cost is opportunity cost - what could staff do with those hours if not building reports?"
    }
}


def _explain_how_insights_helps(tool_input: dict) -> dict:
    """Explain how Insights helps achieve a specific improvement goal."""
    goal = tool_input.get("improvement_goal")

    if goal not in IMPROVEMENT_GOAL_MAPPING:
        return {
            "success": False,
            "error": f"Unknown improvement goal: {goal}. Valid options: {', '.join(IMPROVEMENT_GOAL_MAPPING.keys())}"
        }

    mapping = IMPROVEMENT_GOAL_MAPPING[goal]

    # Build formatted response
    response_parts = [
        f"**Goal: {mapping['goal']}**",
        "",
        f"**ROI Connection:** {mapping['roi_connection']}",
        "",
        f"**How Insights Helps:** {mapping['how_insights_helps']}",
        "",
        "**The Mechanism:**"
    ]

    for step in mapping['mechanism']:
        response_parts.append(step)

    response_parts.extend([
        "",
        f"**Key Dashboards:** {', '.join(mapping['key_dashboards'])}",
        "",
        f"**Typical Improvement:** {mapping['typical_improvement']}",
        "",
        f"**Key Insight:** {mapping['key_insight']}"
    ])

    # Also fetch the primary dashboard guidance for context
    primary_dashboard = mapping['key_dashboards'][0]
    dashboard_guidance = execute_get_dashboard_guidance({"dashboard": primary_dashboard})

    return {
        "success": True,
        "goal": goal,
        "explanation": "\n".join(response_parts),
        "key_dashboards": mapping['key_dashboards'],
        "typical_improvement": mapping['typical_improvement'],
        "primary_dashboard_guidance": dashboard_guidance.get("guidance") if dashboard_guidance.get("success") else None
    }


def _compare_product_tiers(tool_input: dict, current_inputs: dict) -> dict:
    """
    Compare ROI across product tiers: Insights Only, +OR-Dashboard, +Day-of Boards.

    Shows how each tier captures different percentages of potential value and
    the incremental benefit of each add-on product.
    """
    scenario_name = tool_input.get("scenario", "realistic")

    try:
        roi_input = ROIInput(**current_inputs)
        tiered_result = calculate_tiered_roi(roi_input)

        scenario = tiered_result.scenarios.get(scenario_name)
        if not scenario:
            return {"success": False, "error": f"Unknown scenario: {scenario_name}"}

        # Build formatted comparison summary
        summary_parts = [
            f"PRODUCT TIER COMPARISON ({scenario_name.upper()} SCENARIO)",
            f"Facility: {current_inputs.get('or_count', 10)} ORs",
            ""
        ]

        # Add tier comparison table
        summary_parts.append("TIER COMPARISON:")
        for tier in ProductTier:
            tier_data = scenario.tiers[tier.value]
            summary_parts.append(
                f"  {tier_data.tier_label}:"
            )
            summary_parts.append(
                f"    Annual Benefit: {_fmt(tier_data.annual_benefit)} | "
                f"Cost: {_fmt(tier_data.annual_cost)} | "
                f"Net: {_fmt(tier_data.net_benefit)} | "
                f"ROI: {_pct(tier_data.roi_percent)}"
            )

        # Add incremental value analysis
        summary_parts.append("")
        summary_parts.append("INCREMENTAL VALUE OF ADD-ONS:")

        inc_dashboard = scenario.incremental_value["or_dashboard"]
        summary_parts.append(
            f"  OR-Dashboard adds: {_fmt(inc_dashboard['incremental_annual_benefit'])}/year benefit "
            f"for {_fmt(inc_dashboard['incremental_annual_cost'])}/year cost "
            f"= {_fmt(inc_dashboard['incremental_net_benefit'])} net value"
        )

        inc_boards = scenario.incremental_value["day_of_boards"]
        summary_parts.append(
            f"  Day-of Boards adds: {_fmt(inc_boards['incremental_annual_benefit'])}/year benefit "
            f"for {_fmt(inc_boards['incremental_annual_cost'])}/year cost "
            f"= {_fmt(inc_boards['incremental_net_benefit'])} net value"
        )

        # Add capture rate explanation
        summary_parts.append("")
        summary_parts.append("WHY THE DIFFERENCE? (Capture Rates)")
        summary_parts.append("Each product tier captures a different % of potential value:")
        summary_parts.append("")
        summary_parts.append("  Value Driver          | Insights | +Dashboard | +Boards")
        summary_parts.append("  ----------------------|----------|------------|--------")

        for driver, display_name in [
            ("cancellation_reduction", "Cancellation Reduction"),
            ("fcots_improvement", "FCOTS Improvement"),
            ("turnover_reduction", "Turnover Reduction"),
            ("data_accuracy", "Data Accuracy"),
            ("surgical_safety", "Surgical Safety"),
        ]:
            rates = [
                f"{int(getattr(DEFAULT_CAPTURE_RATES[ProductTier.INSIGHTS_ONLY], driver) * 100)}%",
                f"{int(getattr(DEFAULT_CAPTURE_RATES[ProductTier.WITH_OR_DASHBOARD], driver) * 100)}%",
                f"{int(getattr(DEFAULT_CAPTURE_RATES[ProductTier.WITH_DAY_OF_BOARDS], driver) * 100)}%",
            ]
            summary_parts.append(
                f"  {display_name:<21} | {rates[0]:>8} | {rates[1]:>10} | {rates[2]:>6}"
            )

        summary_parts.append("")
        summary_parts.append("KEY INSIGHTS:")
        summary_parts.append("• OR-Dashboard adds nurse clicker for accurate timestamps + Active Time Out for surgical safety")
        summary_parts.append("• Day-of Boards: PreOp Board prevents cancellations, Schedule Board improves turnover coordination")
        summary_parts.append("• Block utilization value is 100% captured by Insights alone (governance-driven)")

        return {
            "success": True,
            "summary": "\n".join(summary_parts),
            "scenario": scenario_name,
            "tiers": {
                tier.value: {
                    "label": scenario.tiers[tier.value].tier_label,
                    "annual_benefit": scenario.tiers[tier.value].annual_benefit,
                    "annual_cost": scenario.tiers[tier.value].annual_cost,
                    "net_benefit": scenario.tiers[tier.value].net_benefit,
                    "roi_percent": scenario.tiers[tier.value].roi_percent,
                }
                for tier in ProductTier
            },
            "incremental_value": {
                "or_dashboard": inc_dashboard,
                "day_of_boards": inc_boards,
            },
            "capture_rates": {
                tier.value: {
                    "cancellation_reduction": DEFAULT_CAPTURE_RATES[tier].cancellation_reduction,
                    "fcots_improvement": DEFAULT_CAPTURE_RATES[tier].fcots_improvement,
                    "turnover_reduction": DEFAULT_CAPTURE_RATES[tier].turnover_reduction,
                    "data_accuracy": DEFAULT_CAPTURE_RATES[tier].data_accuracy,
                    "surgical_safety": DEFAULT_CAPTURE_RATES[tier].surgical_safety,
                }
                for tier in ProductTier
            },
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


# ============================================================
# PRODUCT INFORMATION
# ============================================================

PRODUCT_INFO = {
    "insights": {
        "name": "LiveData Insights",
        "price": "$7,500/OR/year",
        "tagline": "Retrospective analytics enabling data-driven governance",
        "description": "LiveData Insights provides nightly-loaded analytics dashboards that enable governance conversations and process improvement.",
        "key_features": [
            "Block utilization dashboards with surgeon-level scorecards",
            "Cancellation root cause analysis and pattern detection",
            "First-case and turnover time tracking with benchmarks",
            "Automated reporting replacing manual spreadsheets",
            "Executive dashboards for C-suite visibility",
        ],
        "value_drivers": [
            "Block governance through surgeon accountability (100% capture)",
            "Cancellation pattern visibility (45% capture - shows patterns but can't prevent same-day)",
            "FCOTS/Turnover tracking (40% capture - enables accountability but limited real-time)",
            "Reporting automation (100% capture - eliminates manual report building)",
        ],
        "how_it_works": "Nightly data loads from EHR provide retrospective analytics. Dashboards show patterns and trends that enable governance conversations - surgeon scorecards, block committee decisions, cancellation root cause analysis.",
        "typical_timeline": "6-12 months for full results as behavior change takes time. Quick wins in reporting automation.",
    },
    "or_dashboard": {
        "name": "OR-Dashboard + Active Time Out",
        "price": "+$4,500/OR/year (on top of Insights)",
        "tagline": "In-room visibility and surgical safety",
        "description": "Wall-mounted display and nurse clicker that provides real-time case status for the surgical team and ensures surgical safety checklist compliance.",
        "key_features": [
            "Wall-mounted display showing real-time case status",
            "Handheld clicker for nurses to capture milestones directly into EHR",
            "Active Time Out: displays surgical safety checklist for whole team",
            "Integration with EHR, anesthesia systems, physiological monitoring",
            "Eliminates double documentation - nurses capture events in real-time",
        ],
        "value_drivers": [
            "Data accuracy (100% capture vs 0%) - timestamps captured in real-time via clicker",
            "Surgical safety (100% capture) - Active Time Out ensures compliance with Joint Commission requirements",
            "FCOTS/Turnover improvement (50% capture vs 40%) - in-room visibility helps team alignment",
        ],
        "how_it_works": "Nurses use handheld clicker to capture milestones (wheels in, incision, close) in real-time. Data flows directly to EHR. Active Time Out displays safe surgery checklist on wall-mounted monitor for entire team.",
        "safety_note": "Active Time Out reduces Never Events (wrong-site surgery, retained objects) by ensuring checklist compliance is visible to entire surgical team.",
    },
    "day_of_boards": {
        "name": "Day-of Boards",
        "price": "+$3,000/OR/year (on top of Insights + OR-Dashboard)",
        "tagline": "Perioperative coordination and patient flow",
        "description": "Three boards that coordinate the perioperative environment: PreOp, OR-Schedule, and Family Waiting boards.",
        "key_features": [
            "PreOp Board: Patient readiness status (labs, consent, anesthesia eval, H&P)",
            "OR-Schedule Board: Real-time schedule with drag-and-drop, predictive end times",
            "Family Waiting Board: HIPAA-compliant status updates for families",
            "Predictive end times showing which rooms will be operating at 3, 5, 7, 9 PM",
        ],
        "value_drivers": [
            "Cancellation prevention (95% capture vs 45%) - PreOp Board catches missing prerequisites hours before surgery",
            "FCOTS improvement (90% capture vs 50%) - PreOp Board ensures patients arrive ready",
            "Turnover coordination (85% capture vs 50%) - Schedule Board shows real-time status to all staff",
            "Overtime reduction - Schedule Board with predictive end times helps managers optimize resources",
        ],
        "how_it_works": "PreOp Board shows patient readiness - catches missing labs/consent/H&P before patient arrives at OR. Schedule Board gives managers real-time visibility with drag-and-drop adjustments. Family Board reduces nursing interruptions.",
    },
}


def _get_product_info(tool_input: dict) -> dict:
    """Get detailed information about LiveData products."""
    product = tool_input.get("product", "all")

    if product == "all":
        return {
            "success": True,
            "products": {
                "insights": PRODUCT_INFO["insights"],
                "or_dashboard": PRODUCT_INFO["or_dashboard"],
                "day_of_boards": PRODUCT_INFO["day_of_boards"],
            },
            "total_suite_price": "$15,000/OR/year for complete suite",
            "recommendation": "Start with Insights for governance foundation. Add OR-Dashboard for data accuracy and safety. Add Day-of Boards for maximum cancellation prevention.",
        }
    elif product in PRODUCT_INFO:
        return {
            "success": True,
            "product": PRODUCT_INFO[product],
        }
    else:
        return {"success": False, "error": f"Unknown product: {product}"}
