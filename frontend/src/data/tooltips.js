export const TOOLTIPS = {
  // Input field tooltips
  or_count: "Total number of operating rooms included in this analysis.",
  block_utilization_pct: "Percentage of allocated block time actually used for surgery. Industry benchmark: 75-80%. Source: Surgical Directions, Impact Advisors.",
  cancellation_rate_pct: "Percentage of scheduled cases cancelled. Industry benchmark: <5%. Source: OR Manager, IISE.",
  fcots_pct: "Percentage of first cases starting on time. Industry benchmark: 90%. Source: Plante Moran, OR Benchmark Collaborative.",
  median_turnover_minutes: "Median time between cases in the same OR. Industry benchmark: 20-25 min. Source: LeanTaaS, AORN.",
  prime_time_utilization_pct: "Percentage of prime time hours used for surgery. Industry benchmark: 75-85%. Source: Surgical Directions.",
  or_cost_per_minute: "Fully-loaded cost per OR minute including staff, overhead, supplies. Range: $36-62/min. Source: JAMA Surgery 2018, Journal of Orthopaedic Business 2022.",
  revenue_per_case: "Average net revenue per surgical case. Varies by specialty ($2,000-$6,400). Source: HST Pathways 2024.",
  or_days_per_year: "Number of days per year your ORs are operational. Typically 250-260 for weekday-only operations.",
  annual_cases: "Total number of surgical cases performed per year across all ORs. Available from your Insights Snapshot report.",

  // Results tooltips
  timeline_months: "Expected time to achieve full results. Retrospective analytics enables governance conversations which drive behavior change over months, not days.",
  payback_months: "Time for cumulative benefits to exceed the annual cost. Calculated as: Annual Cost ÷ (Annual Benefit ÷ 12).",
  roi_percent: "Return on Investment. Calculated as: (Net Benefit ÷ Annual Cost) × 100.",
  net_benefit: "Annual Benefit minus Annual Cost of Insights.",
  annual_benefit: "Total projected annual value from all improvement drivers.",
  annual_cost: "Annual cost of LiveData Insights at $7,500 per OR.",

  // Breakdown tooltips
  unlocked_capacity_revenue: "Revenue from additional cases made possible by improved block utilization. Only counts whole cases that fit in unlocked time. Assumes only 15% of unlocked time actually gets filled due to scheduling friction.",
  cancellation_protection: "Revenue protected by reducing cancellations. Based on cases that would have cancelled but now proceed due to pattern visibility and process improvements.",
  overtime_savings: "Cost savings from reduced overtime. Based on finishing closer to scheduled end times. Assumes only 15% of time saved translates to actual overtime reduction."
};

export const BENCHMARK_SOURCES = {
  or_cost_per_minute: {
    range: "$36-62/min",
    sources: [
      { name: "JAMA Surgery", year: 2018, detail: "California hospital financial data, mean $36-37/min" },
      { name: "Journal of Orthopaedic Business", year: 2022, detail: "Literature review mean $46.04/min" }
    ]
  },
  block_utilization: {
    target: "75-80%",
    sources: [
      { name: "Surgical Directions", year: 2025, detail: "Industry benchmark for Pareto efficiency" },
      { name: "Impact Advisors", year: 2025, detail: "Primary hour utilization benchmark" }
    ]
  },
  fcots: {
    target: "90%",
    sources: [
      { name: "Plante Moran", year: 2023, detail: "High-performing organizations achieve 90%+" },
      { name: "OR Benchmark Collaborative", year: 2012, detail: "90th percentile median: 88.3%" }
    ]
  },
  turnover: {
    target: "20-25 min",
    sources: [
      { name: "LeanTaaS", year: 2023, detail: "Best-in-class facilities" },
      { name: "31-hospital benchmark study", year: 2022, detail: "Best performers <25 min" }
    ]
  },
  cancellation_rate: {
    target: "<5%",
    sources: [
      { name: "OR Manager", year: 2023, detail: "Efficient OR standard" },
      { name: "IISE Six Sigma study", year: 2022, detail: "National benchmark 7-8%" }
    ]
  },
  revenue_per_case: {
    range: "$2,000-$6,400",
    sources: [
      { name: "HST Pathways", year: 2024, detail: "Average net revenue varies significantly by specialty" }
    ]
  }
};

export const CALCULATION_EXPLANATION = {
  overview: "This calculator estimates ROI based on two primary value drivers that retrospective analytics can influence through governance and process improvement.",

  primary_drivers: [
    {
      name: "Unlocked Capacity Revenue",
      explanation: "When block utilization improves through better governance (surgeon scorecards, block committee decisions), previously unused time becomes available. We assume only 15% of this unlocked time actually gets filled with new cases due to scheduling friction, demand constraints, and slot size limitations.",
      formula: "Hours Unlocked × 15% Fill Rate × Cases per Hour × Revenue per Case"
    },
    {
      name: "Cancellation Protection",
      explanation: "Retrospective analytics reveal cancellation patterns (causes, timing, services). This enables process improvements that prevent cancellations before they happen. We reduce BY a percentage of your current rate (e.g., 25% reduction of an 8% rate = 6%), with a 2% floor representing best-in-class performance.",
      formula: "Annual Cases × (Current Rate - max(2%, Current Rate × (1 - Reduction%))) × Revenue per Case"
    }
  ],

  secondary_drivers: [
    {
      name: "Overtime Savings",
      explanation: "Modest improvements in FCOTS and turnover help the day finish closer to on-time. We conservatively assume only 15% of time saved translates to actual overtime cost reduction.",
      formula: "(FCOTS Minutes Saved + Turnover Minutes Saved) × OR Cost/Min × 15%"
    }
  ],

  key_assumptions: [
    { name: "Released Block Fill Rate", value: "15%", rationale: "Conservative estimate accounting for scheduling friction, demand variability, and slot constraints" },
    { name: "Overtime Capture Rate", value: "15%", rationale: "Only a fraction of time savings actually reduces paid overtime" },
    { name: "Average Case Duration", value: "1.5 hours", rationale: "Blended average across surgical specialties" },
    { name: "Prime Time Hours", value: "8 hours/OR/day", rationale: "Standard staffed hours" }
  ],

  what_this_tool_does: "LiveData Insights provides retrospective analytics with nightly data loads. It shows patterns and trends that enable governance conversations - surgeon scorecards, block committee decisions, cancellation root cause analysis. The tool does not intervene in real-time or automate scheduling.",

  what_drives_results: "Results require active engagement: regular scorecard reviews, block committee meetings, surgeon conversations backed by data. Improvements typically take 6-12 months as behavior change takes time."
};
