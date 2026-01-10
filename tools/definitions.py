"""
Tool definitions for the chat agent.
These define what tools the agent can call and their parameters.
"""

TOOL_DEFINITIONS = [
    {
        "name": "calculate_what_if",
        "description": "Calculate ROI with modified input values. Use this when the user wants to see what happens if they change one or more inputs (e.g., 'What if we had 15 ORs?' or 'What if utilization improved to 70%?'). Returns all three scenarios with the modified inputs.",
        "input_schema": {
            "type": "object",
            "properties": {
                "modifications": {
                    "type": "object",
                    "description": "Key-value pairs of inputs to modify. Valid keys: or_count, or_days_per_year, annual_cases, or_cost_per_minute, revenue_per_case, block_utilization_pct, prime_time_utilization_pct, fcots_pct, median_turnover_minutes, cancellation_rate_pct, use_contribution_margin, contribution_margin_pct, reporting_hours_per_week, reporting_hourly_cost, contract_length_years, benefit_retention_pct, implementation_cost",
                    "additionalProperties": True
                }
            },
            "required": ["modifications"]
        }
    },
    {
        "name": "compare_scenarios",
        "description": "Compare two scenarios side-by-side (e.g., baseline vs what-if, or conservative vs optimistic). Use this when the user wants to understand differences between scenarios.",
        "input_schema": {
            "type": "object",
            "properties": {
                "scenario_a": {
                    "type": "string",
                    "description": "First scenario to compare: 'baseline', 'conservative', 'realistic', or 'optimistic'"
                },
                "scenario_b": {
                    "type": "string",
                    "description": "Second scenario to compare: 'baseline', 'conservative', 'realistic', or 'optimistic'"
                }
            },
            "required": ["scenario_a", "scenario_b"]
        }
    },
    {
        "name": "get_current_inputs",
        "description": "Get the current input values being used in the calculation. Use this when you need to know what values the user has entered.",
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "get_benchmark",
        "description": "Get industry benchmark information for a specific metric. Use this to provide context on how the user's values compare to industry standards.",
        "input_schema": {
            "type": "object",
            "properties": {
                "metric": {
                    "type": "string",
                    "enum": [
                        "or_cost_per_minute",
                        "revenue_per_case",
                        "block_utilization",
                        "prime_time_utilization",
                        "fcots",
                        "turnover_time",
                        "cancellation_rate"
                    ],
                    "description": "The metric to get benchmark information for"
                }
            },
            "required": ["metric"]
        }
    },
    {
        "name": "explain_assumption",
        "description": "Explain a specific assumption used in the ROI calculation. Use this when the user asks why a certain factor is used or how a calculation works. IMPORTANT: Use 'utilization_gap_discount' when explaining why ROI is lower for facilities with high OR utilization but low block utilization (they're already backfilling well).",
        "input_schema": {
            "type": "object",
            "properties": {
                "assumption": {
                    "type": "string",
                    "enum": [
                        "released_block_fill_rate",
                        "overtime_capture_rate",
                        "reporting_capture_rate",
                        "benefit_retention",
                        "block_utilization_impact",
                        "utilization_gap_discount",
                        "cancellation_impact",
                        "fcots_impact",
                        "turnover_impact",
                        "reporting_savings",
                        "lifetime_value",
                        "scenario_differences"
                    ],
                    "description": "The assumption to explain"
                }
            },
            "required": ["assumption"]
        }
    },
    {
        "name": "generate_objection_response",
        "description": "Generate a response to a specific sales objection. Use this when the user mentions a concern or pushback they've received from a prospect.",
        "input_schema": {
            "type": "object",
            "properties": {
                "objection": {
                    "type": "string",
                    "description": "The objection or concern to address (e.g., 'The ROI seems too high', 'We tried analytics before', 'Our surgeons won't change')"
                }
            },
            "required": ["objection"]
        }
    },
    {
        "name": "find_biggest_opportunity",
        "description": "Analyze current inputs to identify which metric improvement would have the biggest ROI impact. Use this when the user asks where to focus or what the biggest opportunity is.",
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "analyze_facility",
        "description": "Analyze the user's facility based on their entered inputs. Compares their metrics to industry benchmarks and provides facility-specific insights. Use this when the user asks about their facility, how they compare, their strengths/weaknesses, or wants facility-specific commentary.",
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "get_dashboard_guidance",
        "description": "Get actionable guidance on how to use a specific Insights dashboard to drive improvements. Use this when the user asks HOW to improve a metric, what actions to take, or how Insights helps achieve the ROI numbers. Returns playbook content with patterns to look for, conversations to have, and typical improvement timelines.",
        "input_schema": {
            "type": "object",
            "properties": {
                "dashboard": {
                    "type": "string",
                    "enum": [
                        "block_utilization",
                        "surgeon_scorecard",
                        "cancellations",
                        "first_case",
                        "turnover",
                        "or_utilization",
                        "scheduling_accuracy",
                        "case_delays",
                        "executive_summary",
                        "automated_reporting"
                    ],
                    "description": "The dashboard to get guidance for"
                }
            },
            "required": ["dashboard"]
        }
    },
    {
        "name": "explain_how_insights_helps",
        "description": "Explain HOW LiveData Insights helps achieve a specific improvement goal. Use this when the user asks 'how does Insights help with X?' or 'what dashboards help with Y?' or 'how do we actually improve Z?'. Maps from improvement goals to specific dashboards and actions.",
        "input_schema": {
            "type": "object",
            "properties": {
                "improvement_goal": {
                    "type": "string",
                    "enum": [
                        "block_utilization",
                        "cancellations",
                        "first_case_starts",
                        "turnover_time",
                        "overtime",
                        "surgeon_accountability",
                        "executive_visibility",
                        "reporting_automation"
                    ],
                    "description": "The improvement goal to explain: block_utilization (capacity), cancellations (reduce), first_case_starts (FCOTS), turnover_time (reduce), overtime (reduce), surgeon_accountability (governance), executive_visibility (C-suite), reporting_automation (FTE savings)"
                }
            },
            "required": ["improvement_goal"]
        }
    },
    {
        "name": "compare_product_tiers",
        "description": "Compare ROI across product tiers: Insights Only, +OR-Dashboard, +Day-of Boards. Use this when the user asks about adding OR-Dashboard or Day-of Boards, wants to see the value of add-on products, or asks 'what if we added OR-Dashboard?' or 'is Day-of Boards worth it?'. Shows how capture rates differ by product tier and the incremental value of each add-on.",
        "input_schema": {
            "type": "object",
            "properties": {
                "scenario": {
                    "type": "string",
                    "enum": ["conservative", "realistic", "optimistic"],
                    "description": "Which scenario to show tier comparison for. Defaults to 'realistic' if not specified."
                }
            },
            "required": []
        }
    },
    {
        "name": "get_product_info",
        "description": "Get detailed information about LiveData products. Use this when the user asks about what a product does, its features, pricing, or how it works.",
        "input_schema": {
            "type": "object",
            "properties": {
                "product": {
                    "type": "string",
                    "enum": ["insights", "or_dashboard", "day_of_boards", "all"],
                    "description": "Which product to get info about: insights, or_dashboard, day_of_boards, or all for overview"
                }
            },
            "required": ["product"]
        }
    }
]
