import { useState, useMemo } from 'react'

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

// Generate dynamic phases based on facility analysis
function generateDynamicPhases(inputs, results, analysis) {
  const { priorities, profile, edgeCases } = analysis
  const isGovernanceFocused = profile === 'governance-focused'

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

  // Phase 1: Baseline & Discovery - always the same structure but with facility context
  const phase1 = {
    phase: 1,
    title: "Baseline & Discovery",
    timeline: inputs?.or_count > 15 ? "Weeks 1-6" : "Weeks 1-4",
    description: isGovernanceFocused
      ? `Connect ${inputs?.or_count || 'your'} ORs to Insights and document surgeon-level block utilization patterns`
      : `Connect ${inputs?.or_count || 'your'} ORs to Insights and establish current performance baseline`,
    dashboards: [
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
    ],
    outcomes: isGovernanceFocused
      ? [
          "Data validation and accuracy confirmed",
          "Surgeon-level utilization patterns documented",
          "Block committee armed with objective data for allocation decisions",
        ]
      : [
          "Data validation and accuracy confirmed",
          "Baseline metrics documented for all KPIs",
          `${priorities.length > 0 ? `${priorities.length} improvement opportunities identified` : 'Improvement opportunities identified'}`,
        ],
    roiConnection: isGovernanceFocused
      ? "Establishes objective data for governance conversations - the foundation for fair block allocation"
      : "Foundation for measuring improvement - establishes the 'before' snapshot",
    facilityNote: isGovernanceFocused
      ? edgeCases.highOrLowBlock?.message
      : profile === 'high-opportunity'
        ? "Your facility has significant improvement opportunities - expect quick wins in Phase 2"
        : profile === 'optimized'
          ? "Your metrics are strong - focus on sustaining performance and finding incremental gains"
          : null,
  }

  // Phase 2: Governance Enablement - customize based on priorities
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

  const phase2 = {
    phase: 2,
    title: isGovernanceFocused ? "Block Governance & Fairness" : "Governance Enablement",
    timeline: "Months 2-3",
    description: isGovernanceFocused
      ? "Enable fair block allocation decisions - the ORs are busy, but is the time going to the right surgeons?"
      : "Enable data-driven governance conversations with objective, defensible metrics",
    dashboards: phase2Dashboards,
    outcomes: isGovernanceFocused
      ? [
          "Block committee has surgeon-level utilization data",
          "Identify blocks that should be reallocated vs. released earlier",
          "Reduce friction in allocation decisions with objective evidence",
        ]
      : [
          "First governance meeting using Insights data",
          "Block reallocation discussions begin with evidence",
          "Surgeon accountability established through transparency",
        ],
    roiConnection: isGovernanceFocused
      ? "Value comes from fairer block allocation and reduced governance friction - not from adding more cases (you're already filling the time)"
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

  const phase3Outcomes = []
  if (inputs?.cancellation_rate_pct > 5) {
    phase3Outcomes.push("Preventable cancellations reduced through pattern identification")
  }
  if (inputs?.fcots_pct < 85) {
    phase3Outcomes.push("FCOTS improvement initiatives driving accountability")
  }
  if (inputs?.median_turnover_minutes > 30) {
    phase3Outcomes.push("Turnover best practices identified and shared")
  }
  if (phase3Outcomes.length === 0) {
    phase3Outcomes.push("Process metrics maintained at high performance")
    phase3Outcomes.push("Continuous monitoring prevents regression")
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

  // Phase 4: Sustained Performance
  const phase4 = {
    phase: 4,
    title: "Sustained Performance",
    timeline: "Ongoing",
    description: "Maintain gains through continuous monitoring and executive visibility",
    dashboards: [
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
    ],
    outcomes: [
      "Monthly governance reviews institutionalized",
      `${reportingValue > 0 ? formatCurrency(reportingValue) + '/year' : 'Significant hours'} in reporting time eliminated`,
      "Continuous improvement culture established",
    ],
    roiConnection: totalValue > 0
      ? `Sustained benefits deliver ${formatCurrency(totalValue * (inputs?.contract_length_years || 3))}/year over contract`
      : "Sustained benefits compound over multi-year engagement",
    facilityNote: null,
  }

  return [phase1, phase2, phase3, phase4]
}

function ImplementationRoadmap({ isOpen, onClose, currentInputs, currentResults }) {
  const [expandedPhase, setExpandedPhase] = useState(null)
  const [showDashboardDetail, setShowDashboardDetail] = useState(null)

  // Analyze facility and generate dynamic phases
  const analysis = useMemo(() => analyzeFacility(currentInputs), [currentInputs])
  const phases = useMemo(
    () => generateDynamicPhases(currentInputs, currentResults, analysis),
    [currentInputs, currentResults, analysis]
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

  // Calculate summary metrics - field is annual_benefit, not total_annual_benefit
  const totalValue = currentResults?.scenarios?.realistic?.annual_benefit || 0
  const contractYears = currentInputs?.contract_length_years || 3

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
                      <h4>Insights Dashboards</h4>
                      {phase.dashboards.map((dashboard, i) => (
                        <div
                          key={i}
                          className={`dashboard-item ${dashboard.isPriority ? 'priority' : ''}`}
                          onClick={(e) => handleDashboardClick(e, `${phase.phase}-${i}`)}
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
                          {showDashboardDetail === `${phase.phase}-${i}` && (
                            <div className="dashboard-detail">
                              <p className="dashboard-insights-value">
                                <strong>How Insights Helps:</strong> {dashboard.insightsValue}
                              </p>
                            </div>
                          )}
                        </div>
                      ))}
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
            <h4>Your ROI Timeline</h4>
            <div className="summary-metrics">
              <div className="summary-metric">
                <span className="metric-value">1-2</span>
                <span className="metric-label">months to baseline</span>
              </div>
              <div className="summary-metric">
                <span className="metric-value">3-6</span>
                <span className="metric-label">months to measurable ROI</span>
              </div>
              <div className="summary-metric">
                <span className="metric-value">
                  {totalValue > 0 ? formatCurrency(totalValue * contractYears) : '---'}
                </span>
                <span className="metric-label">{contractYears}-year projected value</span>
              </div>
            </div>
            <p className="summary-note">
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
