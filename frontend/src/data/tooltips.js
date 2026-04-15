export const TOOLTIPS = {
  // Input field tooltips
  or_count: "Total number of operating rooms included in this analysis.",
  block_utilization_pct: "Percentage of allocated block time actually used for surgery. Industry benchmark: 75-80%. Source: Surgical Directions, Impact Advisors.",
  cancellation_rate_pct: "Percentage of scheduled cases cancelled. National average: 7-12%. Best-in-class: <5%. Sources: IISE 2022, Penn 2013, Academic Center Analysis 2023.",
  fcots_pct: "Percentage of first cases starting on time. Industry benchmark: 90%. Source: Plante Moran, OR Benchmark Collaborative.",
  median_turnover_minutes: "Median time between cases in the same OR. Industry benchmark: 20-25 min. Source: LeanTaaS, AORN.",
  prime_time_utilization_pct: "Percentage of prime time hours used for surgery. Industry benchmark: 75-85%. Source: Surgical Directions.",
  or_cost_per_minute: "Fully-loaded cost per OR minute including staff, overhead, supplies. Range: $36-62/min. Source: JAMA Surgery 2018, Journal of Orthopaedic Business 2022.",
  revenue_per_case: "Average net revenue per surgical case. Varies by specialty ($2,000-$6,400). Source: HST Pathways 2024.",
  or_days_per_year: "Number of days per year your ORs are operational. Typically 250-260 for weekday-only operations.",
  annual_cases: "Total number of surgical cases performed per year across all ORs. Available from your Insights Snapshot report.",

  // Implementation & Contract inputs
  implementation_cost: "One-time costs incurred in Year 1 for implementation, such as IT integration, training, change management, or consulting fees. Enter $0 if no additional implementation costs beyond the Insights subscription.",

  // OR-Dashboard specific inputs
  compliance_documentation_value_per_case: "Value per case from compliance documentation (Active Time Out). Combines two benefits: (1) TIME SAVINGS: Real-time documentation eliminates ~5 min/case of manual compliance logging. (2) RISK MITIGATION: Improved checklist compliance reduces Never Events. Default: $15/case ($5 time savings + $10 risk mitigation). Adjust based on your facility's documentation burden and risk profile.",
  reporting_hours_per_week: "Hours per week your team spends on manual OR reporting and analytics. Insights automates much of this work. Range: 5-20 hours typical.",
  reporting_hourly_cost: "Fully-loaded hourly cost of staff time spent on reporting. Internal staff: $35-55/hr. External consultants: $150-250/hr. Source: BLS Healthcare Data Analyst wages.",
  contract_length_years: "Length of the Insights contract in years. Used to calculate lifetime value of the investment.",
  benefit_retention_pct: "Percentage of Year 1 benefits maintained in subsequent years. Accounts for some natural regression while data-driven governance helps sustain improvements. Default: 80%.",

  // Results tooltips
  timeline_months: "Expected time to achieve full results. Retrospective analytics enables governance conversations which drive behavior change over months, not days.",
  payback_months: "Time for cumulative benefits to exceed the Year 1 total cost (subscription + implementation). Calculated as: Year 1 Total Cost ÷ (Annual Benefit ÷ 12).",
  roi_percent: "Year 1 Return on Investment. Calculated as: (Net Benefit ÷ Year 1 Total Cost) × 100. Includes any implementation costs.",
  net_benefit: "Year 1 Annual Benefit minus Year 1 Total Cost (subscription + implementation costs).",
  annual_benefit: "Total projected annual value from all improvement drivers.",
  annual_cost: "Annual subscription cost of LiveData Insights at $7,500 per OR. Does not include one-time implementation costs.",
  implementation_cost_result: "One-time implementation cost incurred only in Year 1. This includes IT integration, training, change management, or consulting fees you specified.",
  year_1_total_cost: "Total Year 1 investment: Annual subscription cost plus any one-time implementation costs. Years 2+ only incur the annual subscription cost.",

  // Breakdown tooltips
  unlocked_capacity_revenue: "Revenue from additional cases made possible by improved block utilization. Formula: Hours Unlocked × 15% Fill Rate ÷ 1.5 hr/case × Revenue per Case. Full value captured by Insights (governance-driven).",
  cancellation_protection: "Revenue protected by reducing cancellations. Formula: Cancellations Avoided × Revenue per Case × 45% Capture Rate. Insights shows patterns but can't prevent same-day cancellations (Day-of Boards captures 95%).",
  overtime_savings: "Cost savings from reduced overtime. Formula: Minutes Saved × OR Cost/Min × 10% Overtime Capture × 40% Insights Capture. Insights enables accountability but has limited real-time impact (Day-of Boards captures 85-90%).",
  reporting_cost_savings: "Cost savings from automated reporting. Formula: Reporting Hours/Week × 52 × Hourly Cost × 50%. Insights automates most report building (full capture).",

  // Lifetime value tooltips
  lifetime_benefit: "Total projected benefit over the full contract term. Year 1 at full value, subsequent years at the benefit retention rate.",
  lifetime_cost: "Total investment over the contract term: (Annual Subscription × Contract Years) + One-time Implementation Cost. Implementation cost is only counted once.",
  lifetime_net_benefit: "Lifetime Benefit minus Lifetime Cost. Accounts for implementation costs being a one-time Year 1 expense.",
  lifetime_roi_percent: "Return on Investment over the full contract term: (Lifetime Net Benefit ÷ Lifetime Cost) × 100. Implementation costs amortized over contract length improve lifetime ROI vs Year 1 ROI.",

  // Tier pricing tooltips
  insights_price_per_or: "Annual cost per OR for LiveData Insights. Default: $7,500/OR/year. Adjust for custom pricing agreements.",
  or_dashboard_price_per_or: "Additional annual cost per OR for OR-Dashboard add-on (in-room displays, Active Time Out). Default: $4,500/OR/year.",
  day_of_boards_price_per_or: "Additional annual cost per OR for Day-of Boards add-on (PreOp, OR-Schedule, PACU boards). Default: $3,000/OR/year.",

  // Scenario assumption tooltips
  scenario_assumptions: "The improvement assumptions used for this scenario. Shows both the base assumption and the actual value applied after any scaling or caps based on your current metrics.",
  block_util_improvement: "Expected improvement in block utilization (percentage points). Conservative: 2pp, Realistic: 4pp, Optimistic: 6pp. May be reduced if your current utilization is already high.",
  cancel_rate_reduction: "Expected reduction in cancellation rate as a percentage of your current rate. Conservative: 15%, Realistic: 25%, Optimistic: 35%. May be scaled if your rate is very low or very high.",
  fcots_improvement: "Expected improvement in First Case On-Time Starts (percentage points). Conservative: 1pp, Realistic: 2pp, Optimistic: 4pp. May be reduced if you're already near the 90% target.",
  turnover_reduction: "Expected reduction in median turnover time (minutes). Conservative: 1min, Realistic: 2min, Optimistic: 3min. May be reduced if you're already near the 25min benchmark.",

  // Unit explanation tooltips
  percentage_points: "pp = percentage points. This measures the absolute change in a percentage. For example, improving from 65% to 69% is a 4pp improvement (not a 4% improvement, which would only be 67.6%).",
};

export const BENCHMARK_SOURCES = {
  or_cost_per_minute: {
    range: "$36-62/min",
    sources: [
      { name: "JAMA Surgery", year: 2018, detail: "California hospital financial data, mean $36-37/min", url: "https://jamanetwork.com/journals/jamasurgery/fullarticle/2673385" },
      { name: "Journal of Orthopaedic Business", year: 2022, detail: "Literature review mean $46.04/min", url: "https://jorthobusiness.org/index.php/jorthobusiness/article/view/23" }
    ]
  },
  block_utilization: {
    target: "75-80%",
    sources: [
      { name: "Surgical Directions", year: 2017, detail: "Industry benchmark for Pareto efficiency", url: "https://www.surgicaldirections.com/insights/whitepaper/2017/10/03/whats-the-capacity-of-my-or-how-can-i-maximize-block-utilization/" },
      { name: "Impact Advisors", year: 2025, detail: "Primary hour utilization benchmark", url: "https://www.impact-advisors.com/article/surgical-block-utilization/" },
      { name: "Lean Six Sigma QI Program", year: 2014, detail: "+6pp over 3 years (68%→74%); 9% case increase", url: "https://www.sciencedirect.com/science/article/abs/pii/S0002961014006461" },
      { name: "MedStar Health", year: 2023, detail: "+8.7pp improvement (51.5%→60.2%)", url: "https://www.medstarhealth.org/innovation-and-research/medstar-institute-for-innovation/business-innovation-lab/inventor-services/available-technologies/or-block-tool" }
    ]
  },
  fcots: {
    target: "90%",
    sources: [
      { name: "Plante Moran", year: 2023, detail: "High-performing organizations achieve 90%+", url: "https://www.plantemoran.com/explore-our-thinking/insight/2023/01/first-case-ontime-a-proven-strategy-to-improve-your-or-efficiency" },
      { name: "OR Benchmark Collaborative", year: 2012, detail: "90th percentile median: 88.3%", url: "https://pmc.ncbi.nlm.nih.gov/articles/PMC9448658/" },
      { name: "MetroHealth First Case Delay Study", year: 2019, detail: "45% on-time; median 12-min delay per late case; $312K annual idle labor cost", url: "https://www.sciencedirect.com/science/article/abs/pii/S000296101930947X" }
    ]
  },
  turnover: {
    target: "20-25 min",
    sources: [
      { name: "31-Hospital Study", year: 2016, detail: "Best performers average <25 min", url: "https://pmc.ncbi.nlm.nih.gov/articles/PMC5256645/" },
      { name: "Plante Moran", year: 2019, detail: "High-performers average 20 min or less", url: "https://www.plantemoran.com/explore-our-thinking/insight/2019/10/have-you-compared-your-operating-room-performance-to-industry-benchmarks" }
    ]
  },
  cancellation_rate: {
    target: "<5% best-in-class (national average 7-12%)",
    sources: [
      { name: "IISE Six Sigma Study", year: 2022, detail: "National benchmark 7-8%", url: "https://www.iise.org/SHS/Details.aspx?id=18724" },
      { name: "Penn Elective Case Cancellation Study", year: 2013, detail: "7.5% general OR; 59.2% preventable", url: "https://pmc.ncbi.nlm.nih.gov/articles/PMC3839960/" },
      { name: "Academic Center Cancellation Analysis", year: 2023, detail: "12% across 34,561 cases at large US academic center", url: "https://pmc.ncbi.nlm.nih.gov/articles/PMC9914780/" }
    ]
  },
  revenue_per_case: {
    range: "$2,000-$6,400",
    sources: [
      { name: "HST Pathways", year: 2024, detail: "State of the Industry Report - varies by specialty", url: "https://www.hstpathways.com/resources/surgery-center-industry-report/" },
      { name: "Becker's ASC", year: 2025, detail: "Orthopedics $6,419; Ophthalmology $1,634", url: "https://www.beckersasc.com/asc-transactions-and-valuation-issues/which-asc-specialty-has-the-highest-case-revenue/" }
    ]
  }
};

export const CALCULATION_EXPLANATION = {
  overview: "This calculator estimates ROI using conservative, evidence-based assumptions. Primary value comes from block utilization governance and cancellation reduction. All improvement assumptions are deliberately conservative — published studies show significantly larger gains are achievable. Where no published benchmark exists, we label the assumption honestly.",

  primary_drivers: [
    {
      name: "Unlocked Capacity Revenue",
      explanation: "When block utilization improves through better governance (surgeon scorecards, block committee decisions), previously unused time becomes available. We apply a conservative 15% fill rate — only a small fraction of unlocked time actually converts to new cases due to scheduling friction, demand constraints, and slot size limitations. If your facility already has high OR utilization but low block utilization, we apply an additional discount (the facility is already backfilling effectively).",
      formula: "Hours Unlocked × 15% Fill Rate × Utilization Gap Discount ÷ 1.5 hr/case × Revenue per Case",
      evidence: [
        { study: "Lean Six Sigma QI Program", year: 2014, finding: "Block utilization improved +6pp (68%→74%) over 3 years with 9% case volume increase", url: "https://www.sciencedirect.com/science/article/abs/pii/S0002961014006461" },
        { study: "MedStar Health", year: 2023, finding: "Block utilization improved +8.7pp (51.5%→60.2%) across system hospitals", url: "https://www.medstarhealth.org/innovation-and-research/medstar-institute-for-innovation/business-innovation-lab/inventor-services/available-technologies/or-block-tool" }
      ]
    },
    {
      name: "Cancellation Protection",
      explanation: "Retrospective analytics reveal cancellation patterns (causes, timing, services). This enables process improvements that prevent cancellations. We reduce BY a percentage of your current rate (e.g., 25% reduction of an 8% rate = 6%), with a 2% floor representing best-in-class. Insights captures 45% of potential value (shows patterns but can't prevent same-day cancellations). Day-of Boards captures 95% through PreOp Board readiness checks.",
      formula: "Cancellations Avoided × Revenue per Case × Tier Capture Rate",
      evidence: [
        { study: "Penn Elective Case Cancellation Study", year: 2013, finding: "7.5% general OR cancellation rate; 59.2% preventable (inadequate prep 29.4%, scheduling 20.2%)", url: "https://pmc.ncbi.nlm.nih.gov/articles/PMC3839960/" },
        { study: "Academic Center Cancellation Analysis", year: 2023, finding: "12% cancellation rate across 34,561 cases at a large US academic center", url: "https://pmc.ncbi.nlm.nih.gov/articles/PMC9914780/" }
      ]
    }
  ],

  secondary_drivers: [
    {
      name: "Overtime Savings (FCOTS + Turnover)",
      explanation: "FCOTS and turnover improvements help the day finish closer to on-time. Each additional first case starting on time saves approximately 12 minutes of delay (MetroHealth 2019 published median). Turnover reductions save time between cases. However, only 10% of total time saved translates to actual overtime cost reduction — most savings just mean finishing earlier within the scheduled block. Additionally, Insights captures only 40% of this value (enables accountability but limited real-time impact).",
      formula: "(Additional On-Time Cases × 12 min + Turnover Savings) × OR Cost/Min × 10% OT Capture × Tier Capture Rate",
      evidence: [
        { study: "MetroHealth First Case Delay Study", year: 2019, finding: "55% of 3,604 first cases delayed; median 12-min delay; $312K annual idle labor + $79K nursing overtime", url: "https://www.sciencedirect.com/science/article/abs/pii/S000296101930947X" },
        { study: "Yale-New Haven FCOTS QI Study", year: 2020, finding: "+15pp FCOTS improvement (62%→77%); $4,023/week savings ($209K/year)", url: "https://pmc.ncbi.nlm.nih.gov/articles/PMC7339335/" }
      ]
    },
    {
      name: "Reporting Cost Savings",
      explanation: "Insights automates data collection and report generation, reducing the time staff spend on manual reporting. We assume 50% of reporting hours are captured (some manual work will always remain). This value is fully captured by Insights.",
      formula: "Weekly Reporting Hours × 52 weeks × Hourly Cost × 50%",
      evidence: []
    }
  ],

  tier_additional_value: [
    {
      name: "Data Accuracy (OR-Dashboard)",
      explanation: "The OR-Dashboard's nurse clicker captures surgical timestamps directly, replacing manual data entry from EHR systems. This saves approximately 0.5 hours per OR per week of staff time spent on data reconciliation and manual timestamp entry.",
      formula: "OR Count × 0.5 hrs/week × 52 weeks × $50/hr × 80% capture rate"
    },
    {
      name: "Compliance Documentation (OR-Dashboard)",
      explanation: "Active Time Out ensures surgical safety checklist compliance with real-time documentation. Value combines two benefits: time savings from automated compliance logging (~$5/case) and risk mitigation from improved checklist compliance (~$10/case). The default $15/case is adjustable based on your facility's documentation burden.",
      formula: "Annual Cases × $15/case × 75% capture rate"
    }
  ],

  edge_case_handling: {
    title: "When We Reduce Projections",
    description: "The calculator automatically scales down projections when your current metrics indicate less room for improvement. This prevents over-promising.",
    rules: [
      {
        name: "Utilization Gap Discount",
        trigger: "OR utilization is 15+ points higher than block utilization (e.g., 80% OR util vs 55% block util)",
        effect: "Fill rate discounted by 30-70%. Value shifts from 'add cases' to 'governance and fair allocation'.",
        rationale: "Your facility is already effectively backfilling unused block time with add-on cases. Improving block utilization won't generate as much new case revenue — the ORs are already being used, just not by block owners."
      },
      {
        name: "Diminishing Returns at High Block Utilization",
        trigger: "Current block utilization above 75%",
        effect: "Improvement reduced by 50%. Hard cap at 85% (access issues above this level).",
        rationale: "As utilization approaches the ceiling, each additional percentage point is harder to achieve and risks creating scheduling bottlenecks."
      },
      {
        name: "Near-Target FCOTS Scaling",
        trigger: "Current FCOTS within 10pp of 90% target",
        effect: "Within 10pp: improvement reduced 50%. Within 5pp: reduced 75%. At 90%+: no improvement projected.",
        rationale: "Facilities already near best-in-class have less room and less need for improvement."
      },
      {
        name: "Near-Target Turnover Scaling",
        trigger: "Current turnover within 10 min of 25-min benchmark",
        effect: "Same scaling as FCOTS — reduced proportionally as you approach the target.",
        rationale: "Same logic as FCOTS — diminishing returns near best-in-class performance."
      },
      {
        name: "Cancellation Rate Extremes",
        trigger: "Current rate below 4% or above 15%",
        effect: "Below 4%: improvement scaled by 50% (very little room). Above 15%: scaled by 70% (systemic issues need more than analytics).",
        rationale: "Very low rates have minimal room for improvement. Very high rates indicate deep systemic issues that analytics alone won't fully resolve."
      }
    ]
  },

  key_assumptions: [
    { name: "Released Block Fill Rate", value: "15%", rationale: "Low end of plausible range for analytics-only product", evidence: "Published QI programs imply 14-28% fill rates (Lean Six Sigma, American Journal of Surgery 2014)" },
    { name: "FCOTS Delay per Late Case", value: "12 min", rationale: "Median delay duration used in overtime calculation", evidence: "MetroHealth 2019: median 12 min (IQR 6-24 min), 3,604 first cases" },
    { name: "Overtime Capture Rate", value: "10%", rationale: "Most time savings don't reduce paid overtime", evidence: "Conservative estimate — no published benchmark" },
    { name: "Reporting Capture Rate", value: "50%", rationale: "Won't eliminate all manual reporting work", evidence: "Conservative estimate" },
    { name: "Benefit Retention (Years 2+)", value: "80%", rationale: "Data-driven governance sustains most gains", evidence: "Conservative estimate — no published benchmark" },
    { name: "Avg Case Duration", value: "1.5 hours", rationale: "Blended average across surgical specialties", evidence: "Conservative estimate" },
    { name: "Cancellation Floor", value: "2%", rationale: "Best-in-class minimum cancellation rate", evidence: "Penn 2013: <5% best-in-class" },
    { name: "Block Util Ceiling", value: "85%", rationale: "Access issues above this level", evidence: "Industry consensus (Surgical Directions 2017)" },
    { name: "FCOTS Target", value: "90%", rationale: "Best-in-class performance benchmark", evidence: "Plante Moran 2023" },
    { name: "Turnover Target", value: "25 min", rationale: "Best performers benchmark", evidence: "31-Hospital Study 2016, Plante Moran 2019" }
  ],

  scenario_methodology: {
    title: "Scenario Assumptions",
    description: "Each scenario represents a different level of organizational adoption. All improvement assumptions are deliberately conservative — published studies demonstrate significantly larger gains.",
    scenarios: [
      { name: "Conservative", block_util: "2pp", cancellation: "15%", fcots: "1pp", turnover: "1 min", timeline: "12 months", adoption: "Minimal adoption, limited governance engagement" },
      { name: "Realistic", block_util: "4pp", cancellation: "25%", fcots: "2pp", turnover: "2 min", timeline: "9 months", adoption: "Active governance meetings with regular scorecard reviews" },
      { name: "Optimistic", block_util: "6pp", cancellation: "35%", fcots: "4pp", turnover: "3 min", timeline: "6 months", adoption: "Strong executive sponsorship, surgeon engagement" }
    ],
    evidence_context: "Published studies show significantly larger improvements: +6-9pp block utilization (Lean Six Sigma 2014, MedStar 2023), +10.7-15pp FCOTS (Morel & Gonzaga Gomez 2021, Yale-New Haven 2020). Our scenarios assume far less — our optimistic scenario (6pp block util) is at the low end of what published QI programs have achieved.",
    cancellation_model: "Cancellation reduction uses a multiplicative model: we reduce BY a percentage of your current rate, not TO a fixed rate. For example, 25% reduction of an 8% rate yields 6% (not 8% - 25% = -17%). A floor of 2% prevents projecting below best-in-class."
  },

  tier_capture_rates: {
    title: "Why Value Differs by Product Tier",
    description: "Each product tier captures different percentages of potential value based on its capabilities:",
    tiers: [
      {
        name: "Insights Only",
        description: "Retrospective analytics & governance dashboards",
        rates: [
          { driver: "Block Utilization", rate: "100%", reason: "Governance-driven via surgeon scorecards" },
          { driver: "Cancellation Reduction", rate: "45%", reason: "Shows patterns, can't prevent same-day" },
          { driver: "FCOTS Improvement", rate: "40%", reason: "Enables accountability, limited real-time" },
          { driver: "Turnover Reduction", rate: "40%", reason: "In-room problem, analytics alone limited" },
          { driver: "Reporting Automation", rate: "100%", reason: "Full automation value" },
        ]
      },
      {
        name: "Insights + OR-Dashboard",
        description: "Adds in-room displays, nurse clicker, Active Time Out",
        rates: [
          { driver: "Block Utilization", rate: "100%", reason: "Same governance value" },
          { driver: "Cancellation Reduction", rate: "45%", reason: "In-room only, doesn't prevent cancellations" },
          { driver: "FCOTS Improvement", rate: "50%", reason: "In-room display helps team alignment" },
          { driver: "Turnover Reduction", rate: "50%", reason: "In-room visibility helps some" },
          { driver: "Data Accuracy", rate: "100%", reason: "Nurse clicker captures timestamps directly" },
          { driver: "Surgical Safety", rate: "100%", reason: "Active Time Out ensures checklist compliance" },
        ]
      },
      {
        name: "Insights + OR-Dashboard + Day-of Boards",
        description: "Adds PreOp, Schedule, PACU boards for perioperative coordination",
        rates: [
          { driver: "Block Utilization", rate: "100%", reason: "Same governance value" },
          { driver: "Cancellation Reduction", rate: "95%", reason: "PreOp Board catches missing prerequisites" },
          { driver: "FCOTS Improvement", rate: "90%", reason: "PreOp Board ensures patients arrive ready" },
          { driver: "Turnover Reduction", rate: "85%", reason: "Schedule Board shows real-time status" },
          { driver: "Data Accuracy", rate: "100%", reason: "Same as OR-Dashboard" },
          { driver: "Surgical Safety", rate: "100%", reason: "Same as OR-Dashboard" },
        ]
      }
    ]
  },

  what_this_tool_does: "LiveData Insights provides retrospective analytics with nightly data loads. It shows patterns and trends that enable governance conversations — surgeon scorecards, block committee decisions, cancellation root cause analysis. The tool does not intervene in real-time or automate scheduling. OR-Dashboard and Day-of Boards add real-time capabilities that capture more value.",

  what_drives_results: "Results require active engagement: regular scorecard reviews, block committee meetings, surgeon conversations backed by data. Improvements typically take 6-12 months as behavior change takes time. Published QI programs with strong organizational commitment achieve results at or above our optimistic scenario."
};
