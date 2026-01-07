"""
Tool executor - runs tools and returns results.
"""

from typing import Any

from benchmarks import ASSUMPTIONS, BENCHMARKS, SCENARIOS
from calculator import calculate_roi
from schemas import ROIInput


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
    return {
        "success": True,
        "inputs": current_inputs,
        "insights_cost_per_or": BENCHMARKS["insights_cost_per_or_per_year"],
        "total_annual_cost": current_inputs.get("or_count", 0) * BENCHMARKS["insights_cost_per_or_per_year"],
    }


def _get_benchmark(tool_input: dict) -> dict:
    """Get benchmark information for a metric."""
    metric = tool_input.get("metric", "")

    benchmarks_map = {
        "or_cost_per_minute": {
            "metric": "OR Cost per Minute",
            "low": BENCHMARKS["or_cost_per_minute"]["low"],
            "high": BENCHMARKS["or_cost_per_minute"]["high"],
            "source": BENCHMARKS["or_cost_per_minute"]["source"],
            "interpretation": "Lower values are typical for community hospitals; higher values for academic medical centers with complex cases."
        },
        "revenue_per_case": {
            "metric": "Revenue per Case",
            "low": BENCHMARKS["revenue_per_case"]["low"],
            "high": BENCHMARKS["revenue_per_case"]["high"],
            "source": BENCHMARKS["revenue_per_case"]["source"],
            "interpretation": "Varies significantly by case mix and payer mix. Contribution margin is often 30-40% of revenue."
        },
        "block_utilization": {
            "metric": "Block Utilization",
            "target": "75-85%",
            "source": "Industry best practice",
            "interpretation": "Below 70% indicates significant opportunity. Above 85% may cause access issues."
        },
        "prime_time_utilization": {
            "metric": "Prime Time Utilization",
            "target": f"{int(BENCHMARKS['prime_time_utilization_target']['value']*100)}%",
            "source": BENCHMARKS["prime_time_utilization_target"]["source"],
            "interpretation": "Measures actual surgical time vs available prime time. Best-in-class achieve 85%+."
        },
        "fcots": {
            "metric": "First Case On-Time Start",
            "target": f"{int(BENCHMARKS['fcots_target']['value']*100)}%",
            "source": BENCHMARKS["fcots_target"]["source"],
            "interpretation": "Late first cases create cascading delays. 90%+ FCOTS is achievable with process discipline."
        },
        "turnover_time": {
            "metric": "Median Turnover Time",
            "target": f"{BENCHMARKS['turnover_target_minutes']['value']} minutes",
            "source": BENCHMARKS["turnover_target_minutes"]["source"],
            "interpretation": "Time from wheels out to wheels in. 25-30 min is achievable for most case types."
        },
        "cancellation_rate": {
            "metric": "Same-Day Cancellation Rate",
            "target": f"{int(BENCHMARKS['cancellation_rate_target']['value']*100)}%",
            "source": BENCHMARKS["cancellation_rate_target"]["source"],
            "interpretation": "Each cancellation wastes OR time and loses revenue. Many are preventable with better processes."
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
            "explanation": "When block utilization improves, not all 'unlocked' time gets filled with new cases. Only 15% of freed capacity typically converts to actual new cases due to scheduling friction, slot size constraints, surgeon availability, and demand variability. This is a conservative estimate.",
            "why_conservative": "Many ROI calculators assume 100% of freed time becomes revenue. Our 15% rate reflects real-world operational constraints."
        },
        "overtime_capture_rate": {
            "assumption": "Overtime Capture Rate",
            "value": f"{int(ASSUMPTIONS['overtime_capture_rate']*100)}%",
            "explanation": "Time saved from FCOTS and turnover improvements doesn't all translate to overtime savings. Only 15% of saved minutes actually reduce paid overtime, as most efficiencies just provide buffer rather than eliminating scheduled overtime.",
            "why_conservative": "We don't assume all efficiency gains directly reduce labor costs."
        },
        "block_utilization_impact": {
            "assumption": "Block Utilization as Primary Driver",
            "explanation": "Block utilization improvement is the PRIMARY value driver because retrospective analytics enable governance conversations. When leaders can see exactly which blocks are underutilized, they can have data-driven conversations about block reallocation. This unlocks capacity without adding ORs.",
            "mechanism": "Visibility -> Governance -> Block reallocation -> Unlocked capacity -> New cases"
        },
        "cancellation_impact": {
            "assumption": "Cancellation Reduction",
            "explanation": "Cancellation reduction is the SECONDARY driver. Analytics reveal patterns in preventable cancellations (patient no-shows, incomplete workups, equipment issues). Once visible, processes can be improved. Each avoided cancellation protects scheduled revenue.",
            "mechanism": "Pattern visibility -> Root cause analysis -> Process improvement -> Fewer cancellations"
        },
        "fcots_impact": {
            "assumption": "FCOTS Improvement",
            "explanation": "First Case On-Time Start improvements contribute to overtime savings, not direct revenue. Late starts cascade through the day, but fixing them primarily helps finish on time rather than adding cases. Analytics help identify delay causes.",
            "impact_type": "Secondary - overtime savings only"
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

        # Build summary
        summary_parts = [f"FACILITY PROFILE: {size_desc}, {type_desc}"]
        summary_parts.append(f"Annual volume: ~{annual_cases:,.0f} cases ({_fmt(annual_revenue)} revenue)")
        summary_parts.append(f"LiveData investment: {_fmt(annual_cost)}/year")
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
        }
    except Exception as e:
        return {"success": False, "error": str(e)}
