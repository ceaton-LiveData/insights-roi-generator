import { useState, useMemo } from 'react'

// Product tier base info (prices computed dynamically)
const PRODUCT_TIERS_BASE = {
  insights_only: {
    key: 'insights_only',
    label: 'Insights Only',
    shortLabel: 'Insights',
    implementationDays: 45,
    description: 'Retrospective analytics & governance dashboards',
  },
  with_or_dashboard: {
    key: 'with_or_dashboard',
    label: 'Insights + OR-Dashboard',
    shortLabel: '+Dashboard',
    implementationDays: 90,
    description: 'Add real-time in-room displays and automated timestamps',
  },
  with_day_of_boards: {
    key: 'with_day_of_boards',
    label: 'Insights + OR-Dashboard + Day-of Boards',
    shortLabel: '+Boards',
    implementationDays: 90,
    description: 'Add PreOp, Schedule, and Family coordination boards',
  },
}

// Build tier info with dynamic pricing from API results or inputs
function buildProductTiers(pricing) {
  const insightsPrice = pricing?.insights_per_or || 7500
  const orDashboardPrice = pricing?.or_dashboard_per_or || 4500
  const dayOfBoardsPrice = pricing?.day_of_boards_per_or || 3000

  const formatPrice = (price) => `$${price.toLocaleString()}/OR/year`

  return {
    insights_only: {
      ...PRODUCT_TIERS_BASE.insights_only,
      price: formatPrice(insightsPrice),
    },
    with_or_dashboard: {
      ...PRODUCT_TIERS_BASE.with_or_dashboard,
      price: formatPrice(insightsPrice + orDashboardPrice),
    },
    with_day_of_boards: {
      ...PRODUCT_TIERS_BASE.with_day_of_boards,
      price: formatPrice(insightsPrice + orDashboardPrice + dayOfBoardsPrice),
    },
  }
}

// Industry benchmarks for comparison
const BENCHMARKS = {
  block_utilization_pct: { good: 75, average: 65, poor: 55 },
  cancellation_rate_pct: { good: 3, average: 5, poor: 8 },
  fcots_pct: { good: 90, average: 80, poor: 70 },
  median_turnover_minutes: { good: 25, average: 32, poor: 40 },
  prime_time_utilization_pct: { good: 80, average: 70, poor: 60 },
}

// Dashboard value propositions - what Insights delivers
const DASHBOARD_VALUES = {
  block_utilization: {
    name: "Block Utilization Dashboard",
    insightsValue: "Real-time visibility into released, unused, and underutilized block time across all surgeons and services",
    howItHelps: "Enables data-driven block reallocation conversations with objective evidence instead of anecdotes",
    typicalImpact: "5-15% improvement in block utilization within 6 months",
  },
  surgeon_scorecard: {
    name: "Surgeon Scorecard",
    insightsValue: "Individual surgeon performance metrics including utilization, on-time starts, case duration accuracy, and cancellation rates",
    howItHelps: "Creates accountability through transparent, objective data that chiefs can share in governance meetings",
    typicalImpact: "Drives behavior change through peer comparison and visibility",
  },
  cancellations: {
    name: "Cancellations Dashboard",
    insightsValue: "Pattern analysis of same-day cancellations by reason, surgeon, service line, and day of week",
    howItHelps: "Identifies preventable cancellations and root causes that can be addressed through process changes",
    typicalImpact: "15-30% reduction in preventable cancellations",
  },
  first_case: {
    name: "First Case On-Time Starts Dashboard",
    insightsValue: "Detailed delay tracking by reason code, surgeon, anesthesia, and room with minute-by-minute visibility",
    howItHelps: "Pinpoints exactly who/what is causing delays so targeted interventions can be made",
    typicalImpact: "10-20% improvement in FCOTS rates",
  },
  turnover: {
    name: "Turnover Analysis Dashboard",
    insightsValue: "Room-by-room, service-by-service turnover time benchmarking and trend analysis",
    howItHelps: "Identifies best practices from high-performing teams that can be shared across the department",
    typicalImpact: "3-8 minute reduction in average turnover time",
  },
  executive_summary: {
    name: "Executive Summary Dashboard",
    insightsValue: "C-suite ready metrics with month-over-month trends, targets vs actuals, and financial impact",
    howItHelps: "Provides leadership with the visibility needed to support OR governance initiatives",
    typicalImpact: "Eliminates hours of manual report preparation",
  },
  automated_reporting: {
    name: "Automated Reporting",
    insightsValue: "Self-service access to operational data, eliminating manual data pulls and Excel report building",
    howItHelps: "Frees up analyst time for value-added work instead of routine reporting",
    typicalImpact: "Saves 5-15 hours per week in manual reporting time",
  },
  // OR-Dashboard specific
  or_dashboard_display: {
    name: "OR-Dashboard Wall Display",
    insightsValue: "Wall-mounted monitor showing real-time case status, integrating EHR, anesthesia systems, and physiological monitoring",
    howItHelps: "Entire surgical team sees the same information - from OR setup through procedure to room clean. Reduces interruptions and keeps team aligned",
    typicalImpact: "Improved team communication, reduced documentation burden",
    tier: 'with_or_dashboard',
  },
  nurse_clicker: {
    name: "Handheld Clicker for Timestamps",
    insightsValue: "Nurses capture milestones (wheels in, incision, close, wheels out) via handheld clicker directly into patient records",
    howItHelps: "Eliminates double documentation and after-the-fact data entry. Timestamps are accurate to the minute, making surgeon scorecards trusted",
    typicalImpact: "0.5 hours/OR/week saved, 95%+ timestamp accuracy",
    tier: 'with_or_dashboard',
  },
  active_timeout: {
    name: "Active Time Out",
    insightsValue: "Safe surgery checklist displayed on wall monitor for entire team to see. Documents compliance in real-time",
    howItHelps: "Ensures completion of safety protocols before incision. Joint Commission recognized. Prevents Never Events like wrong-site surgery",
    typicalImpact: "Improved safety culture, documented compliance for regulatory requirements",
    tier: 'with_or_dashboard',
  },
  // Day-of Boards specific
  preop_board: {
    name: "PreOp Board",
    insightsValue: "Displays patient readiness status: procedure details, staff assignments, OR readiness, preoperative milestones (consent, labs, anesthesia eval, H&P)",
    howItHelps: "Staff see remaining safety requirements at a glance. Catches missing items hours before surgery - not when patient arrives at OR",
    typicalImpact: "50% reduction in day-of cancellations due to missing items, improved on-time starts",
    tier: 'with_day_of_boards',
  },
  schedule_board: {
    name: "OR-Schedule Board",
    insightsValue: "Real-time surgical schedule with drag-and-drop adjustments. Automatically updates as cases progress. Predicts end times at 3, 5, 7, 9 PM",
    howItHelps: "Managers adjust schedules while keeping staff informed. All teams (EVS, nursing, anesthesia) see the same real-time status",
    typicalImpact: "Reduced unplanned overtime, optimized OR utilization, improved turnover coordination",
    tier: 'with_day_of_boards',
  },
  family_board: {
    name: "Family Waiting Board",
    insightsValue: "HIPAA-compliant display in waiting areas. Families receive identification codes to track their loved one's surgical progress",
    howItHelps: "Eases stress for waiting families with visual updates. Staff can focus on clinical care rather than repetitive status questions",
    typicalImpact: "Improved patient satisfaction scores, reduced nursing interruptions",
    tier: 'with_day_of_boards',
  },
}

// Analyze facility to identify priorities
function analyzeFacility(inputs) {
  if (!inputs) return { priorities: [], profile: 'standard', edgeCases: {} }

  const opportunities = []
  const edgeCases = {}

  // EDGE CASE: High OR utilization but low block utilization
  // This indicates facility is already good at backfilling - value is governance, not capacity
  const utilizationGap = (inputs.prime_time_utilization_pct || 0) - (inputs.block_utilization_pct || 0)
  if (utilizationGap > 15 && inputs.prime_time_utilization_pct >= 70) {
    edgeCases.highOrLowBlock = {
      orUtil: inputs.prime_time_utilization_pct,
      blockUtil: inputs.block_utilization_pct,
      gap: utilizationGap,
      message: `Your OR utilization (${inputs.prime_time_utilization_pct}%) is much higher than block utilization (${inputs.block_utilization_pct}%), indicating you're already good at backfilling unused block time with add-on cases. The primary value of Insights shifts from "adding more cases" to governance benefits: fairer block allocation, surgeon accountability, and data-driven committee decisions.`,
    }
  }

  // Check block utilization
  if (inputs.block_utilization_pct <= BENCHMARKS.block_utilization_pct.poor) {
    opportunities.push({
      metric: 'block_utilization',
      severity: edgeCases.highOrLowBlock ? 'medium' : 'high', // Lower severity if already backfilling
      current: inputs.block_utilization_pct,
      benchmark: BENCHMARKS.block_utilization_pct.good,
      label: edgeCases.highOrLowBlock ? 'Block Governance' : 'Block Utilization',
      dashboards: ['block_utilization', 'surgeon_scorecard'],
    })
  } else if (inputs.block_utilization_pct < BENCHMARKS.block_utilization_pct.good) {
    opportunities.push({
      metric: 'block_utilization',
      severity: 'medium',
      current: inputs.block_utilization_pct,
      benchmark: BENCHMARKS.block_utilization_pct.good,
      label: edgeCases.highOrLowBlock ? 'Block Governance' : 'Block Utilization',
      dashboards: ['block_utilization', 'surgeon_scorecard'],
    })
  }

  // Check cancellation rate
  if (inputs.cancellation_rate_pct >= BENCHMARKS.cancellation_rate_pct.poor) {
    opportunities.push({
      metric: 'cancellations',
      severity: 'high',
      current: inputs.cancellation_rate_pct,
      benchmark: BENCHMARKS.cancellation_rate_pct.good,
      label: 'Same-Day Cancellations',
      dashboards: ['cancellations'],
    })
  } else if (inputs.cancellation_rate_pct > BENCHMARKS.cancellation_rate_pct.good) {
    opportunities.push({
      metric: 'cancellations',
      severity: 'medium',
      current: inputs.cancellation_rate_pct,
      benchmark: BENCHMARKS.cancellation_rate_pct.good,
      label: 'Same-Day Cancellations',
      dashboards: ['cancellations'],
    })
  }

  // Check FCOTS
  if (inputs.fcots_pct <= BENCHMARKS.fcots_pct.poor) {
    opportunities.push({
      metric: 'fcots',
      severity: 'high',
      current: inputs.fcots_pct,
      benchmark: BENCHMARKS.fcots_pct.good,
      label: 'First Case On-Time Starts',
      dashboards: ['first_case'],
    })
  } else if (inputs.fcots_pct < BENCHMARKS.fcots_pct.good) {
    opportunities.push({
      metric: 'fcots',
      severity: 'medium',
      current: inputs.fcots_pct,
      benchmark: BENCHMARKS.fcots_pct.good,
      label: 'First Case On-Time Starts',
      dashboards: ['first_case'],
    })
  }

  // Check turnover time
  if (inputs.median_turnover_minutes >= BENCHMARKS.median_turnover_minutes.poor) {
    opportunities.push({
      metric: 'turnover',
      severity: 'high',
      current: inputs.median_turnover_minutes,
      benchmark: BENCHMARKS.median_turnover_minutes.good,
      label: 'Turnover Time',
      dashboards: ['turnover'],
    })
  } else if (inputs.median_turnover_minutes > BENCHMARKS.median_turnover_minutes.good) {
    opportunities.push({
      metric: 'turnover',
      severity: 'medium',
      current: inputs.median_turnover_minutes,
      benchmark: BENCHMARKS.median_turnover_minutes.good,
      label: 'Turnover Time',
      dashboards: ['turnover'],
    })
  }

  // Sort by severity (high first)
  opportunities.sort((a, b) => {
    if (a.severity === 'high' && b.severity !== 'high') return -1
    if (b.severity === 'high' && a.severity !== 'high') return 1
    return 0
  })

  // Determine facility profile
  let profile = 'standard'
  const highCount = opportunities.filter(o => o.severity === 'high').length
  if (edgeCases.highOrLowBlock) {
    profile = 'governance-focused' // New profile for high OR/low block scenario
  } else if (highCount >= 2) {
    profile = 'high-opportunity'
  } else if (opportunities.length === 0) {
    profile = 'optimized'
  }

  return { priorities: opportunities, profile, edgeCases }
}

// Format currency
function formatCurrency(value) {
  if (value >= 1000000) {
    return `$${(value / 1000000).toFixed(1)}M`
  } else if (value >= 1000) {
    return `$${(value / 1000).toFixed(0)}K`
  }
  return `$${value.toFixed(0)}`
}

// Generate dynamic phases based on facility analysis and selected tier
function generateDynamicPhases(inputs, results, analysis, selectedTier = 'insights_only', productTiers) {
  const { priorities, profile, edgeCases } = analysis
  const isGovernanceFocused = profile === 'governance-focused'
  const tierInfo = productTiers[selectedTier]
  const hasOrDashboard = selectedTier !== 'insights_only'
  const hasDayOfBoards = selectedTier === 'with_day_of_boards'

  // Extract ROI values from results if available
  let blockValue = 0
  let cancellationValue = 0
  let reportingValue = 0
  let totalValue = 0

  if (results?.scenarios?.realistic) {
    const realistic = results.scenarios.realistic
    blockValue = realistic.block_utilization_value || 0
    cancellationValue = realistic.cancellation_protection_value || 0
    reportingValue = realistic.reporting_savings || 0
    totalValue = realistic.annual_benefit || 0
  }

  // Get priority dashboards
  const priorityDashboards = new Set()
  priorities.forEach(p => p.dashboards.forEach(d => priorityDashboards.add(d)))

  // Phase 1: Baseline & Discovery - varies by tier
  const phase1Timeline = hasOrDashboard
    ? (inputs?.or_count > 15 ? "Weeks 1-8" : "Weeks 1-6")
    : (inputs?.or_count > 15 ? "Weeks 1-6" : "Weeks 1-4")

  const phase1Dashboards = [
    {
      name: DASHBOARD_VALUES.block_utilization.name,
      action: isGovernanceFocused
        ? `Document which surgeons underutilize blocks (${inputs?.block_utilization_pct || '--'}% overall) while ORs stay busy (${inputs?.prime_time_utilization_pct || '--'}% OR util)`
        : `Establish baseline: currently at ${inputs?.block_utilization_pct || '--'}% utilization`,
      insightsValue: DASHBOARD_VALUES.block_utilization.insightsValue,
      isPriority: priorityDashboards.has('block_utilization'),
    },
    {
      name: DASHBOARD_VALUES.executive_summary.name,
      action: "Create leadership-ready baseline across all KPIs",
      insightsValue: DASHBOARD_VALUES.executive_summary.insightsValue,
      isPriority: false,
    },
  ]

  // Add OR-Dashboard specific setup in Phase 1
  if (hasOrDashboard) {
    phase1Dashboards.push({
      name: DASHBOARD_VALUES.or_dashboard_display.name,
      action: `Install wall-mounted displays in ${inputs?.or_count || 'all'} ORs, integrate with EHR and anesthesia systems`,
      insightsValue: DASHBOARD_VALUES.or_dashboard_display.insightsValue,
      isPriority: true,
      tier: 'or_dashboard',
    })
    phase1Dashboards.push({
      name: DASHBOARD_VALUES.nurse_clicker.name,
      action: "Deploy handheld clickers, train nurses on milestone capture workflow",
      insightsValue: DASHBOARD_VALUES.nurse_clicker.insightsValue,
      isPriority: true,
      tier: 'or_dashboard',
    })
    phase1Dashboards.push({
      name: DASHBOARD_VALUES.active_timeout.name,
      action: "Configure Active Time Out checklist and integrate with existing safety protocols",
      insightsValue: DASHBOARD_VALUES.active_timeout.insightsValue,
      isPriority: true,
      tier: 'or_dashboard',
    })
  }

  // Add Day-of Boards specific setup in Phase 1
  if (hasDayOfBoards) {
    phase1Dashboards.push({
      name: DASHBOARD_VALUES.preop_board.name,
      action: "Deploy PreOp Board, configure readiness indicators from EHR (consent, labs, H&P status)",
      insightsValue: DASHBOARD_VALUES.preop_board.insightsValue,
      isPriority: true,
      tier: 'day_of_boards',
    })
    phase1Dashboards.push({
      name: DASHBOARD_VALUES.schedule_board.name,
      action: "Deploy OR-Schedule Board in charge nurse stations, control desk, and perioperative areas",
      insightsValue: DASHBOARD_VALUES.schedule_board.insightsValue,
      isPriority: true,
      tier: 'day_of_boards',
    })
    phase1Dashboards.push({
      name: DASHBOARD_VALUES.family_board.name,
      action: "Install Family Waiting Board in waiting areas, configure HIPAA-compliant patient codes",
      insightsValue: DASHBOARD_VALUES.family_board.insightsValue,
      isPriority: false,
      tier: 'day_of_boards',
    })
  }

  const phase1Outcomes = isGovernanceFocused
    ? [
        "Data validation and accuracy confirmed",
        "Surgeon-level utilization patterns documented",
        "Block committee armed with objective data for allocation decisions",
      ]
    : [
        "Data validation and accuracy confirmed",
        "Baseline metrics documented for all KPIs",
        `${priorities.length > 0 ? `${priorities.length} improvement opportunities identified` : 'Improvement opportunities identified'}`,
      ]

  if (hasOrDashboard) {
    phase1Outcomes.push("OR-Dashboard displays operational in all ORs with EHR integration")
    phase1Outcomes.push("Nurses trained on handheld clicker workflow for milestone capture")
    phase1Outcomes.push("Active Time Out checklist configured and safety protocols integrated")
  }
  if (hasDayOfBoards) {
    phase1Outcomes.push("PreOp Board showing patient readiness status with EHR integration")
    phase1Outcomes.push("OR-Schedule Board deployed to charge nurse stations and control desk")
    phase1Outcomes.push("Family Waiting Board operational in waiting areas")
  }

  const phase1 = {
    phase: 1,
    title: hasOrDashboard ? "Baseline, Discovery & Hardware Setup" : "Baseline & Discovery",
    timeline: phase1Timeline,
    description: hasOrDashboard
      ? `Connect ${inputs?.or_count || 'your'} ORs to Insights, deploy in-room displays${hasDayOfBoards ? ', and activate coordination boards' : ''}`
      : isGovernanceFocused
        ? `Connect ${inputs?.or_count || 'your'} ORs to Insights and document surgeon-level block utilization patterns`
        : `Connect ${inputs?.or_count || 'your'} ORs to Insights and establish current performance baseline`,
    dashboards: phase1Dashboards,
    outcomes: phase1Outcomes,
    roiConnection: isGovernanceFocused
      ? "Establishes objective data for governance conversations - the foundation for fair block allocation"
      : hasOrDashboard
        ? "Automated timestamps provide accurate data; in-room displays enable real-time coordination"
        : "Foundation for measuring improvement - establishes the 'before' snapshot",
    facilityNote: isGovernanceFocused
      ? edgeCases.highOrLowBlock?.message
      : profile === 'high-opportunity'
        ? "Your facility has significant improvement opportunities - expect quick wins in Phase 2"
        : profile === 'optimized'
          ? "Your metrics are strong - focus on sustaining performance and finding incremental gains"
          : null,
  }

  // Phase 2: Governance Enablement - customize based on priorities and tier
  const phase2Dashboards = [
    {
      name: DASHBOARD_VALUES.surgeon_scorecard.name,
      action: isGovernanceFocused
        ? "Identify which surgeons underutilize blocks while add-on cases fill the gaps"
        : "Share individual performance data with department chiefs for governance conversations",
      insightsValue: DASHBOARD_VALUES.surgeon_scorecard.insightsValue,
      isPriority: isGovernanceFocused || priorityDashboards.has('surgeon_scorecard'),
    },
    {
      name: DASHBOARD_VALUES.block_utilization.name,
      action: isGovernanceFocused
        ? "Show block committee WHO is underutilizing time that gets backfilled by others"
        : "Present objective utilization data in block committee meetings",
      insightsValue: DASHBOARD_VALUES.block_utilization.insightsValue,
      isPriority: priorityDashboards.has('block_utilization'),
    },
  ]

  // Add OR-Dashboard governance benefits
  if (hasOrDashboard) {
    phase2Dashboards.push({
      name: "Real-Time Data Accuracy",
      action: "Use OR-Dashboard timestamp data to validate case duration accuracy in scorecards",
      insightsValue: "With nurse-captured timestamps via clickers, case duration data is accurate to the minute - no more disputes about actual vs. scheduled times",
      isPriority: true,
      tier: 'or_dashboard',
    })
  }

  const phase2Outcomes = isGovernanceFocused
    ? [
        "Block committee has surgeon-level utilization data",
        "Identify blocks that should be reallocated vs. released earlier",
        "Reduce friction in allocation decisions with objective evidence",
      ]
    : [
        "First governance meeting using Insights data",
        "Block reallocation discussions begin with evidence",
        "Surgeon accountability established through transparency",
      ]

  if (hasOrDashboard) {
    phase2Outcomes.push("Case duration accuracy improved with real-time timestamps")
  }

  const phase2 = {
    phase: 2,
    title: isGovernanceFocused ? "Block Governance & Fairness" : "Governance Enablement",
    timeline: "Months 2-3",
    description: isGovernanceFocused
      ? "Enable fair block allocation decisions - the ORs are busy, but is the time going to the right surgeons?"
      : "Enable data-driven governance conversations with objective, defensible metrics",
    dashboards: phase2Dashboards,
    outcomes: phase2Outcomes,
    roiConnection: isGovernanceFocused
      ? "Value comes from fairer block allocation and reduced governance friction - not from adding more cases (you're already filling the time)"
      : hasOrDashboard
        ? `Block utilization drives ${blockValue > 0 ? formatCurrency(blockValue) + '/year' : 'capacity value'}. Accurate timestamps enable trusted scorecards.`
        : blockValue > 0
          ? `Block utilization improvements drive ${formatCurrency(blockValue)}/year in capacity value`
          : "Block utilization improvement drives capacity value",
    facilityNote: isGovernanceFocused
      ? "Since you're already backfilling unused blocks, the goal is giving that time to surgeons who will USE it - reducing add-on scrambling and improving predictability."
      : inputs?.block_utilization_pct < 60
        ? `At ${inputs.block_utilization_pct}% utilization, you have significant capacity to recover`
        : null,
  }

  // Phase 3: Process Improvement - heavily customized based on priorities
  const phase3Dashboards = []

  // Add dashboards based on facility priorities
  if (priorityDashboards.has('cancellations') || inputs?.cancellation_rate_pct > 5) {
    phase3Dashboards.push({
      name: DASHBOARD_VALUES.cancellations.name,
      action: `Reduce cancellations from ${inputs?.cancellation_rate_pct || '--'}% toward industry best of 3%`,
      insightsValue: DASHBOARD_VALUES.cancellations.insightsValue,
      isPriority: true,
      potentialValue: cancellationValue > 0 ? formatCurrency(cancellationValue) : null,
    })
  }

  if (priorityDashboards.has('first_case') || inputs?.fcots_pct < 85) {
    phase3Dashboards.push({
      name: DASHBOARD_VALUES.first_case.name,
      action: `Improve FCOTS from ${inputs?.fcots_pct || '--'}% toward 90%+ benchmark`,
      insightsValue: DASHBOARD_VALUES.first_case.insightsValue,
      isPriority: priorityDashboards.has('first_case'),
    })
  }

  if (priorityDashboards.has('turnover') || inputs?.median_turnover_minutes > 30) {
    phase3Dashboards.push({
      name: DASHBOARD_VALUES.turnover.name,
      action: `Reduce turnover from ${inputs?.median_turnover_minutes || '--'} min toward 25 min benchmark`,
      insightsValue: DASHBOARD_VALUES.turnover.insightsValue,
      isPriority: priorityDashboards.has('turnover'),
    })
  }

  // Always include at least one dashboard if none were priority
  if (phase3Dashboards.length === 0) {
    phase3Dashboards.push({
      name: DASHBOARD_VALUES.cancellations.name,
      action: "Monitor and maintain low cancellation rates",
      insightsValue: DASHBOARD_VALUES.cancellations.insightsValue,
      isPriority: false,
    })
    phase3Dashboards.push({
      name: DASHBOARD_VALUES.first_case.name,
      action: "Track delay patterns and maintain on-time performance",
      insightsValue: DASHBOARD_VALUES.first_case.insightsValue,
      isPriority: false,
    })
  }

  // Add OR-Dashboard specific process improvements
  if (hasOrDashboard) {
    phase3Dashboards.push({
      name: DASHBOARD_VALUES.active_timeout.name,
      action: "Monitor Active Time Out compliance and safety checklist completion rates",
      insightsValue: DASHBOARD_VALUES.active_timeout.insightsValue,
      isPriority: true,
      tier: 'or_dashboard',
    })
  }

  // Add Day-of Boards specific process improvements
  if (hasDayOfBoards) {
    phase3Dashboards.unshift({
      name: DASHBOARD_VALUES.preop_board.name,
      action: "Use readiness tracking to prevent cancellations - catch missing items 2+ hours before surgery",
      insightsValue: DASHBOARD_VALUES.preop_board.insightsValue,
      isPriority: true,
      tier: 'day_of_boards',
    })
    phase3Dashboards.push({
      name: DASHBOARD_VALUES.schedule_board.name,
      action: "Use real-time schedule visibility to coordinate turnovers and reduce overtime",
      insightsValue: DASHBOARD_VALUES.schedule_board.insightsValue,
      isPriority: true,
      tier: 'day_of_boards',
    })
  }

  const phase3Outcomes = []
  if (hasDayOfBoards) {
    phase3Outcomes.push("PreOp Board catching missing prerequisites before surgery")
    phase3Outcomes.push("OR-Schedule Board improving turnover coordination")
  } else if (inputs?.cancellation_rate_pct > 5) {
    phase3Outcomes.push("Preventable cancellations reduced through pattern identification")
  }
  if (inputs?.fcots_pct < 85) {
    phase3Outcomes.push("FCOTS improvement initiatives driving accountability")
  }
  if (hasOrDashboard && !hasDayOfBoards) {
    phase3Outcomes.push("Active Time Out compliance documented")
  } else if (inputs?.median_turnover_minutes > 30) {
    phase3Outcomes.push("Turnover best practices identified and shared")
  }
  if (phase3Outcomes.length === 0) {
    phase3Outcomes.push("Process metrics maintained at high performance")
    phase3Outcomes.push("Continuous monitoring prevents regression")
  }
  if (hasOrDashboard) {
    phase3Outcomes.push("Staff adoption of OR-Dashboard at 80%+")
  }

  const phase3 = {
    phase: 3,
    title: "Process Improvement",
    timeline: "Months 3-6",
    description: "Target specific operational improvements with pattern visibility from Insights",
    dashboards: phase3Dashboards,
    outcomes: phase3Outcomes,
    roiConnection: cancellationValue > 0
      ? `Process improvements protect ${formatCurrency(cancellationValue)}/year in revenue`
      : "Process improvements reduce waste and protect revenue",
    facilityNote: priorities.filter(p => p.severity === 'high').length >= 2
      ? "Multiple high-impact opportunities - prioritize based on leadership appetite for change"
      : null,
  }

  // Phase 4: Sustained Performance - customize based on tier
  const phase4Dashboards = [
    {
      name: DASHBOARD_VALUES.executive_summary.name,
      action: "Monthly leadership reviews with trend analysis",
      insightsValue: DASHBOARD_VALUES.executive_summary.insightsValue,
      isPriority: false,
    },
    {
      name: DASHBOARD_VALUES.automated_reporting.name,
      action: `Eliminate ${inputs?.reporting_hours_per_week || 5}+ hours/week of manual reporting`,
      insightsValue: DASHBOARD_VALUES.automated_reporting.insightsValue,
      isPriority: true,
      potentialValue: reportingValue > 0 ? formatCurrency(reportingValue) : null,
    },
  ]

  // Add OR-Dashboard sustained performance items
  if (hasOrDashboard) {
    phase4Dashboards.push({
      name: "Active Time-Out Compliance",
      action: "Enforce surgical safety protocols through prompted time-outs on OR-Dashboard",
      insightsValue: "Active Time-Out feature prompts and documents safety checklist completion, reducing Never Events and improving Joint Commission compliance",
      isPriority: true,
      tier: 'or_dashboard',
    })
  }

  // Add Day-of Boards sustained performance items
  if (hasDayOfBoards) {
    phase4Dashboards.push({
      name: DASHBOARD_VALUES.family_board.name,
      action: "Sustain patient satisfaction gains with automated family communication",
      insightsValue: DASHBOARD_VALUES.family_board.insightsValue,
      isPriority: false,
      tier: 'day_of_boards',
    })
  }

  const phase4Outcomes = [
    "Monthly governance reviews institutionalized",
    `${reportingValue > 0 ? formatCurrency(reportingValue) + '/year' : 'Significant hours'} in reporting time eliminated`,
    "Continuous improvement culture established",
  ]

  if (hasOrDashboard) {
    phase4Outcomes.push("Active Time-Out compliance documented for Joint Commission")
    phase4Outcomes.push("Data accuracy sustained at 95%+ through real-time capture")
  }

  if (hasDayOfBoards) {
    phase4Outcomes.push("Patient satisfaction scores improved via family communication")
  }

  const phase4 = {
    phase: 4,
    title: "Sustained Performance",
    timeline: "Ongoing",
    description: hasOrDashboard
      ? "Maintain gains through continuous monitoring, safety compliance, and executive visibility"
      : "Maintain gains through continuous monitoring and executive visibility",
    dashboards: phase4Dashboards,
    outcomes: phase4Outcomes,
    roiConnection: totalValue > 0
      ? `Sustained benefits deliver ${formatCurrency(totalValue * (inputs?.contract_length_years || 3))} over ${inputs?.contract_length_years || 3}-year contract`
      : "Sustained benefits compound over multi-year engagement",
    facilityNote: hasOrDashboard
      ? "OR-Dashboard's Active Time-Out feature provides ongoing safety compliance value beyond the operational ROI."
      : null,
  }

  return [phase1, phase2, phase3, phase4]
}

function ImplementationRoadmap({ isOpen, onClose, currentInputs, currentResults }) {
  const [expandedPhase, setExpandedPhase] = useState(null)
  const [showDashboardDetail, setShowDashboardDetail] = useState(null)
  const [selectedTier, setSelectedTier] = useState('insights_only')

  // Build product tiers with dynamic pricing from API results
  const pricing = currentResults?.tiered_results?.pricing
  const PRODUCT_TIERS = useMemo(() => buildProductTiers(pricing), [pricing])

  // Analyze facility and generate dynamic phases
  const analysis = useMemo(() => analyzeFacility(currentInputs), [currentInputs])
  const phases = useMemo(
    () => generateDynamicPhases(currentInputs, currentResults, analysis, selectedTier, PRODUCT_TIERS),
    [currentInputs, currentResults, analysis, selectedTier, PRODUCT_TIERS]
  )

  if (!isOpen) return null

  const togglePhase = (phaseNum) => {
    setExpandedPhase(expandedPhase === phaseNum ? null : phaseNum)
    setShowDashboardDetail(null)
  }

  const handleDashboardClick = (e, dashboardName) => {
    e.stopPropagation()
    setShowDashboardDetail(showDashboardDetail === dashboardName ? null : dashboardName)
  }

  // Calculate summary metrics based on selected tier
  const contractYears = currentInputs?.contract_length_years || 3
  const tierInfo = PRODUCT_TIERS[selectedTier]

  // Get tier-specific values from tiered_results if available
  let totalValue = 0
  let paybackMonths = 0
  let lifetimeValue = 0

  if (currentResults?.tiered_results?.scenarios?.realistic?.tiers?.[selectedTier]) {
    const tierData = currentResults.tiered_results.scenarios.realistic.tiers[selectedTier]
    totalValue = tierData.annual_benefit || 0
    paybackMonths = tierData.payback_months || 0
    // Calculate lifetime value: Year 1 full + Years 2+ at retention rate
    const retentionRate = (currentInputs?.benefit_retention_pct || 80) / 100
    lifetimeValue = totalValue + (totalValue * retentionRate * (contractYears - 1))
  } else {
    // Fallback to base calculation if tiered results not available
    const realisticScenario = currentResults?.scenarios?.realistic
    totalValue = realisticScenario?.annual_benefit || 0
    paybackMonths = realisticScenario?.payback_months || 0
    lifetimeValue = realisticScenario?.lifetime_benefit || (totalValue * contractYears)
  }

  // Timeline varies by tier due to implementation delays - but use actual payback
  const implementationDays = tierInfo.implementationDays
  const baselineMonths = (implementationDays / 30).toFixed(1)

  return (
    <div className="roadmap-overlay" onClick={onClose}>
      <div className="roadmap-modal" onClick={(e) => e.stopPropagation()}>
        <div className="roadmap-header">
          <h2>Your Implementation Roadmap</h2>
          <p className="roadmap-subtitle">
            Customized path from Insights deployment to ROI realization
            {analysis.profile === 'governance-focused' && (
              <span className="roadmap-profile governance">Governance-Focused</span>
            )}
            {analysis.profile === 'high-opportunity' && (
              <span className="roadmap-profile high">High Opportunity Facility</span>
            )}
            {analysis.profile === 'optimized' && (
              <span className="roadmap-profile optimized">Performance Leader</span>
            )}
          </p>
          <button className="roadmap-close" onClick={onClose}>
            &times;
          </button>
        </div>

        {/* Tier Selector */}
        <div className="tier-selector">
          <label className="tier-selector-label">Product Configuration:</label>
          <div className="tier-selector-buttons">
            {Object.values(PRODUCT_TIERS).map((tier) => (
              <button
                key={tier.key}
                className={`tier-selector-btn ${selectedTier === tier.key ? 'active' : ''}`}
                onClick={() => setSelectedTier(tier.key)}
              >
                <span className="tier-btn-label">{tier.label}</span>
                <span className="tier-btn-price">{tier.price}</span>
              </button>
            ))}
          </div>
          <p className="tier-selector-description">
            {PRODUCT_TIERS[selectedTier].description}
          </p>
        </div>

        {/* Priority Opportunities Banner */}
        {analysis.priorities.length > 0 && (
          <div className="roadmap-priorities">
            <h4>Your Top Opportunities</h4>
            <div className="priority-chips">
              {analysis.priorities.slice(0, 3).map((p, i) => (
                <span
                  key={i}
                  className={`priority-chip ${p.severity}`}
                  title={`Current: ${p.current}${p.metric === 'turnover' ? ' min' : '%'}`}
                >
                  {p.label}
                </span>
              ))}
            </div>
          </div>
        )}

        <div className="roadmap-content">
          <div className="roadmap-timeline">
            {phases.map((phase, index) => (
              <div
                key={phase.phase}
                className={`roadmap-phase ${expandedPhase === phase.phase ? 'expanded' : ''}`}
              >
                {/* Timeline connector */}
                {index < phases.length - 1 && (
                  <div className="phase-connector" />
                )}

                {/* Phase header - always visible */}
                <div
                  className="phase-header"
                  onClick={() => togglePhase(phase.phase)}
                >
                  <div className="phase-number">{phase.phase}</div>
                  <div className="phase-title-section">
                    <h3 className="phase-title">{phase.title}</h3>
                    <span className="phase-timeline">{phase.timeline}</span>
                  </div>
                  <span className="phase-expand-icon">
                    {expandedPhase === phase.phase ? '−' : '+'}
                  </span>
                </div>

                {/* Phase description - always visible */}
                <p className="phase-description">{phase.description}</p>

                {/* Facility-specific note */}
                {phase.facilityNote && (
                  <p className="phase-facility-note">{phase.facilityNote}</p>
                )}

                {/* Expanded content */}
                {expandedPhase === phase.phase && (
                  <div className="phase-details">
                    <div className="phase-dashboards">
                      {/* Group dashboards by tier */}
                      {(() => {
                        const insightsDashboards = phase.dashboards.filter(d => !d.tier)
                        const orDashboardItems = phase.dashboards.filter(d => d.tier === 'or_dashboard')
                        const dayOfBoardsItems = phase.dashboards.filter(d => d.tier === 'day_of_boards')

                        const renderDashboard = (dashboard, i, tierPrefix = '') => (
                          <div
                            key={`${tierPrefix}${i}`}
                            className={`dashboard-item ${dashboard.isPriority ? 'priority' : ''}`}
                            onClick={(e) => handleDashboardClick(e, `${phase.phase}-${tierPrefix}${i}`)}
                          >
                            <div className="dashboard-header">
                              <span className="dashboard-name">
                                {dashboard.isPriority && <span className="priority-indicator">★</span>}
                                {dashboard.name}
                              </span>
                              {dashboard.potentialValue && (
                                <span className="dashboard-value">{dashboard.potentialValue}/yr</span>
                              )}
                            </div>
                            <span className="dashboard-action">{dashboard.action}</span>

                            {/* Dashboard detail panel */}
                            {showDashboardDetail === `${phase.phase}-${tierPrefix}${i}` && (
                              <div className="dashboard-detail">
                                <p className="dashboard-insights-value">
                                  <strong>How LiveData Helps:</strong> {dashboard.insightsValue}
                                </p>
                              </div>
                            )}
                          </div>
                        )

                        return (
                          <>
                            {/* Insights section */}
                            {insightsDashboards.length > 0 && (
                              <>
                                <h4 className="product-tier-header insights">Insights</h4>
                                {insightsDashboards.map((d, i) => renderDashboard(d, i, 'insights-'))}
                              </>
                            )}

                            {/* OR-Dashboard section */}
                            {orDashboardItems.length > 0 && (
                              <>
                                <h4 className="product-tier-header or-dashboard">OR-Dashboard</h4>
                                {orDashboardItems.map((d, i) => renderDashboard(d, i, 'ord-'))}
                              </>
                            )}

                            {/* Day-of Boards section */}
                            {dayOfBoardsItems.length > 0 && (
                              <>
                                <h4 className="product-tier-header day-of-boards">Day-of Boards</h4>
                                {dayOfBoardsItems.map((d, i) => renderDashboard(d, i, 'dob-'))}
                              </>
                            )}
                          </>
                        )
                      })()}
                    </div>

                    <div className="phase-outcomes">
                      <h4>Expected Outcomes</h4>
                      <ul>
                        {phase.outcomes.map((outcome, i) => (
                          <li key={i}>{outcome}</li>
                        ))}
                      </ul>
                    </div>

                    <div className="phase-roi">
                      <span className="roi-label">ROI Connection:</span>
                      <span className="roi-value">{phase.roiConnection}</span>
                    </div>
                  </div>
                )}
              </div>
            ))}
          </div>

          <div className="roadmap-summary">
            <h4>Your ROI Timeline ({tierInfo.shortLabel})</h4>
            <div className="summary-metrics">
              <div className="summary-metric">
                <span className="metric-value">{baselineMonths}</span>
                <span className="metric-label">months to go-live</span>
              </div>
              <div className="summary-metric">
                <span className="metric-value">
                  {paybackMonths > 0 ? paybackMonths.toFixed(1) : '---'}
                </span>
                <span className="metric-label">months to payback</span>
              </div>
              <div className="summary-metric">
                <span className="metric-value">
                  {lifetimeValue > 0 ? formatCurrency(lifetimeValue) : '---'}
                </span>
                <span className="metric-label">{contractYears}-year projected value</span>
              </div>
            </div>
            <p className="summary-note">
              {selectedTier !== 'insights_only' && (
                <span className="tier-note">
                  {selectedTier === 'with_or_dashboard'
                    ? "OR-Dashboard adds real-time execution value through in-room displays and nurse-captured timestamps. "
                    : "Full product suite maximizes value capture through PreOp readiness tracking and real-time coordination. "}
                </span>
              )}
              {analysis.profile === 'governance-focused'
                ? "Your ORs are already busy - value comes from fairer block allocation and governance efficiency, not case volume growth."
                : analysis.profile === 'high-opportunity'
                  ? "Your facility profile suggests faster-than-average ROI realization with strong executive sponsorship."
                  : analysis.profile === 'optimized'
                    ? "As a performance leader, focus on maintaining gains and finding incremental opportunities."
                    : "Results vary based on executive sponsorship, governance engagement, and baseline metrics."}
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}

export default ImplementationRoadmap
