import { useState } from 'react'
import Tooltip from './Tooltip'

// Tier-specific tooltips for benefit categories
const TIER_BENEFIT_TOOLTIPS = {
  unlocked_capacity_revenue: {
    insights_only: "Revenue from additional cases via improved block utilization. Insights provides full governance visibility through surgeon scorecards and block analytics.",
    with_or_dashboard: "Same as Insights Only. Unlocked capacity is governance-driven, not affected by real-time products.",
    with_day_of_boards: "Same as Insights Only. Unlocked capacity is governance-driven, not affected by real-time products.",
  },
  cancellation_protection: {
    insights_only: "Revenue protected by identifying cancellation patterns. Insights captures ~45% - shows root causes but can't intervene same-day.",
    with_or_dashboard: "Same as Insights Only (~45%). OR-Dashboard focuses on in-room visibility, not pre-op intervention.",
    with_day_of_boards: "Revenue protected by PreOp Board catching missing prerequisites before surgery. Captures 95% - prevents cancellations before they happen.",
  },
  overtime_savings: {
    insights_only: "Overtime savings from accountability and visibility. Insights captures ~40% through retrospective turnover tracking.",
    with_or_dashboard: "Overtime savings improved by real-time case visibility. OR-Dashboard captures ~50% through better team coordination.",
    with_day_of_boards: "Maximum overtime savings from predictive scheduling. Day-of Boards captures 85-90% with end-time predictions and schedule optimization.",
  },
  reporting_cost_savings: {
    insights_only: "Savings from automated dashboard reporting replacing manual spreadsheets. Full value captured - this is core Insights functionality.",
    with_or_dashboard: "Same as Insights Only. Reporting automation is fully captured by the base Insights product.",
    with_day_of_boards: "Same as Insights Only. Reporting automation is fully captured by the base Insights product.",
  },
  data_accuracy: {
    insights_only: "Value from more accurate surgical timestamps. Insights relies on EHR data quality - no additional capture beyond existing accuracy.",
    with_or_dashboard: "Maximum data accuracy value. Nurse clicker captures real-time milestones directly into EHR, eliminating manual timestamp entry errors.",
    with_day_of_boards: "Same as OR-Dashboard. Data accuracy is captured by the nurse clicker in OR-Dashboard.",
  },
  surgical_safety: {
    insights_only: "Compliance documentation value. Insights has no surgical safety capture - this requires Active Time Out.",
    with_or_dashboard: "Compliance documentation from Active Time Out display. Ensures whole team sees safety checklist - reduces Never Events risk and improves audit readiness.",
    with_day_of_boards: "Same as OR-Dashboard. Surgical safety is captured by Active Time Out in OR-Dashboard.",
  },
}

const TIER_LABELS = {
  insights_only: 'Insights Only',
  with_or_dashboard: 'Insights + OR-Dashboard',
  with_day_of_boards: 'Insights + OR-Dashboard + Day-of Boards',
}

const TIER_COLORS = {
  insights_only: '#4a90a4',
  with_or_dashboard: '#6ab04c',
  with_day_of_boards: '#f0932b',
}

const CAPTURE_RATE_LABELS = {
  cancellation_reduction: 'Cancellation Reduction',
  fcots_improvement: 'FCOTS Improvement',
  turnover_reduction: 'Turnover Reduction',
  data_accuracy: 'Data Accuracy',
  surgical_safety: 'Compliance Documentation',
}

const PRODUCT_DESCRIPTIONS = {
  insights: {
    name: 'LiveData Insights',
    tagline: 'Retrospective analytics & governance',
    features: [
      'Block utilization dashboards with surgeon-level scorecards',
      'Cancellation root cause analysis and pattern detection',
      'First-case and turnover time tracking with benchmarks',
      'Automated reporting replacing manual spreadsheets',
    ],
    valueDrivers: 'Drives governance accountability through data transparency. Surgeons and administrators see performance metrics, enabling behavior change through awareness.',
  },
  orDashboard: {
    name: 'OR-Dashboard + Active Time Out',
    tagline: 'In-room visibility & surgical safety',
    features: [
      'Wall-mounted display showing real-time case status for entire surgical team',
      'Handheld clicker for nurses to capture milestones directly into EHR',
      'Active Time Out: safety checklist displayed for whole team to see',
      'Integrates EHR, anesthesia systems, and physiological monitoring',
    ],
    valueDrivers: 'Eliminates double documentation - nurses capture events in real-time via clicker. Active Time Out ensures surgical safety checklist compliance, reducing Never Events. Team stays aligned throughout the case.',
  },
  dayOfBoards: {
    name: 'Day-of Boards',
    tagline: 'Perioperative coordination & patient flow',
    features: [
      'PreOp Board: Patient readiness status (labs, consent, anesthesia eval, H&P)',
      'OR-Schedule Board: Real-time schedule with drag-and-drop adjustments',
      'Family Waiting Board: HIPAA-compliant status updates for families',
      'Predictive end times showing which rooms will be operating at 3, 5, 7, 9 PM',
    ],
    valueDrivers: 'PreOp Board catches missing prerequisites before surgery - preventing cancellations. Schedule Board gives managers real-time visibility to optimize utilization and reduce overtime. Family Board reduces nursing interruptions.',
  },
}

function TieredComparison({ tieredResults, scenario = 'realistic' }) {
  const [isExpanded, setIsExpanded] = useState(false)
  const [showCaptureRates, setShowCaptureRates] = useState(false)

  if (!tieredResults || !tieredResults.scenarios) {
    return null
  }

  const scenarioData = tieredResults.scenarios[scenario]
  if (!scenarioData) {
    return null
  }

  const formatCurrency = (value) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    }).format(value)
  }

  const formatCurrencyShort = (value) => {
    if (Math.abs(value) >= 1000000) {
      return `$${(value / 1000000).toFixed(1)}M`
    }
    if (Math.abs(value) >= 1000) {
      return `$${(value / 1000).toFixed(0)}K`
    }
    return `$${value}`
  }

  const formatPercent = (value) => {
    return `${(value * 100).toFixed(0)}%`
  }

  const tiers = scenarioData.tiers
  const incremental = scenarioData.incremental_value
  const pricing = tieredResults.pricing || {}

  // Get dynamic pricing from API results
  const insightsPrice = pricing.insights_per_or || 7500
  const orDashboardPrice = pricing.or_dashboard_per_or || 4500
  const dayOfBoardsPrice = pricing.day_of_boards_per_or || 3000

  // Short labels for hero cards
  const TIER_SHORT_LABELS = {
    insights_only: 'Insights Only',
    with_or_dashboard: '+ OR-Dashboard',
    with_day_of_boards: '+ Day-of Boards',
  }

  // Build dynamic tier prices
  const TIER_PRICES = {
    insights_only: `$${insightsPrice.toLocaleString()}/OR`,
    with_or_dashboard: `$${(insightsPrice + orDashboardPrice).toLocaleString()}/OR`,
    with_day_of_boards: `$${(insightsPrice + orDashboardPrice + dayOfBoardsPrice).toLocaleString()}/OR`,
  }

  return (
    <div className="tiered-comparison">
      {/* Section Header */}
      <div className="tiered-header">
        <h3 className="tiered-title">Product Tier Comparison</h3>
        <p className="tiered-subtitle">
          Add real-time products to increase value capture
        </p>
      </div>

      {/* Hero Cards - Always visible */}
      <div className="tiered-hero">
        {['insights_only', 'with_or_dashboard', 'with_day_of_boards'].map((tierKey) => {
          const tier = tiers[tierKey]
          if (!tier) return null

          const isBase = tierKey === 'insights_only'

          return (
            <div
              key={tierKey}
              className={`tiered-hero-card ${isBase ? 'base' : ''}`}
              style={{ '--tier-color': TIER_COLORS[tierKey] }}
            >
              <div className="tiered-hero-header">
                <span className="tiered-hero-name">{TIER_SHORT_LABELS[tierKey]}</span>
                <span className="tiered-hero-price">{TIER_PRICES[tierKey]}</span>
              </div>
              <div className="tiered-hero-metrics">
                <div className="tiered-hero-metric primary">
                  <span className="tiered-hero-value">{formatCurrencyShort(tier.net_benefit)}</span>
                  <span className="tiered-hero-label">Net Benefit</span>
                </div>
                <div className="tiered-hero-metric">
                  <span className="tiered-hero-value">{tier.roi_percent.toFixed(0)}%</span>
                  <span className="tiered-hero-label">ROI</span>
                </div>
              </div>
              {isBase && <span className="tiered-hero-badge">Base</span>}
            </div>
          )
        })}
      </div>

      {/* Expand for details */}
      <button
        className="tiered-expand-btn"
        onClick={() => setIsExpanded(!isExpanded)}
        aria-expanded={isExpanded}
      >
        <span>{isExpanded ? 'Hide Details' : 'Show Details'}</span>
        <span className="tiered-expand-icon">{isExpanded ? '−' : '+'}</span>
      </button>

      {isExpanded && (
        <div className="tiered-content">

          {/* Incremental value callout */}
          <div className="incremental-value">
            <h4>Incremental Value of Add-Ons</h4>
            <div className="incremental-items">
              <div className="incremental-item">
                <span className="incremental-product">OR-Dashboard</span>
                <span className="incremental-benefit">
                  adds {formatCurrency(incremental.or_dashboard.incremental_annual_benefit)}/yr benefit
                </span>
                <span className="incremental-cost">
                  for {formatCurrency(incremental.or_dashboard.incremental_annual_cost)}/yr cost
                </span>
                <span className={`incremental-net ${incremental.or_dashboard.incremental_net_benefit >= 0 ? 'positive' : 'negative'}`}>
                  = {formatCurrency(incremental.or_dashboard.incremental_net_benefit)} net
                </span>
              </div>
              <div className="incremental-item">
                <span className="incremental-product">Day-of Boards</span>
                <span className="incremental-benefit">
                  adds {formatCurrency(incremental.day_of_boards.incremental_annual_benefit)}/yr benefit
                </span>
                <span className="incremental-cost">
                  for {formatCurrency(incremental.day_of_boards.incremental_annual_cost)}/yr cost
                </span>
                <span className={`incremental-net ${incremental.day_of_boards.incremental_net_benefit >= 0 ? 'positive' : 'negative'}`}>
                  = {formatCurrency(incremental.day_of_boards.incremental_net_benefit)} net
                </span>
              </div>
            </div>
          </div>

          {/* Capture rates explanation */}
          <div className="capture-rates">
            <div
              className="capture-rates-header"
              onClick={() => setShowCaptureRates(!showCaptureRates)}
            >
              <span className={`collapse-icon ${showCaptureRates ? 'expanded' : ''}`}>▶</span>
              <h4>
                Why the Difference?
                <Tooltip text="Each product tier captures a different percentage of potential value. Insights enables governance; add-ons enable real-time intervention." />
              </h4>
            </div>
            <p className="capture-rates-intro">
              Each product tier captures a different % of potential value based on real-time intervention capabilities.
            </p>
            {showCaptureRates && (
              <table className="capture-rates-table">
                <thead>
                  <tr>
                    <th>Value Driver</th>
                    <th>Insights</th>
                    <th>+Dashboard</th>
                    <th>+Boards</th>
                  </tr>
                </thead>
                <tbody>
                  {Object.entries(CAPTURE_RATE_LABELS).map(([key, label]) => {
                    // Get capture rates from the tier data
                    const insightsRate = tiers.insights_only?.capture_rates_applied?.[key] || 0
                    const dashboardRate = tiers.with_or_dashboard?.capture_rates_applied?.[key] || 0
                    const boardsRate = tiers.with_day_of_boards?.capture_rates_applied?.[key] || 0

                    return (
                      <tr key={key}>
                        <td>{label}</td>
                        <td>{formatPercent(insightsRate)}</td>
                        <td>{formatPercent(dashboardRate)}</td>
                        <td>{formatPercent(boardsRate)}</td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            )}
          </div>

          {/* Financial Summary Table */}
          <div className="financial-summary">
            <h4>Financial Summary by Tier</h4>
            <table className="financial-summary-table">
              <thead>
                <tr>
                  <th>Metric</th>
                  <th>Insights Only</th>
                  <th>+ OR-Dashboard</th>
                  <th>+ Day-of Boards</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>Annual Investment</td>
                  <td>{formatCurrency(tiers.insights_only?.annual_cost || 0)}</td>
                  <td>{formatCurrency(tiers.with_or_dashboard?.annual_cost || 0)}</td>
                  <td>{formatCurrency(tiers.with_day_of_boards?.annual_cost || 0)}</td>
                </tr>
                <tr>
                  <td>Annual Benefit</td>
                  <td className="positive">{formatCurrency(tiers.insights_only?.annual_benefit || 0)}</td>
                  <td className="positive">{formatCurrency(tiers.with_or_dashboard?.annual_benefit || 0)}</td>
                  <td className="positive">{formatCurrency(tiers.with_day_of_boards?.annual_benefit || 0)}</td>
                </tr>
                <tr className="highlight">
                  <td>Year 1 Net Benefit</td>
                  <td className={tiers.insights_only?.net_benefit >= 0 ? 'positive' : 'negative'}>
                    {formatCurrency(tiers.insights_only?.net_benefit || 0)}
                  </td>
                  <td className={tiers.with_or_dashboard?.net_benefit >= 0 ? 'positive' : 'negative'}>
                    {formatCurrency(tiers.with_or_dashboard?.net_benefit || 0)}
                  </td>
                  <td className={tiers.with_day_of_boards?.net_benefit >= 0 ? 'positive' : 'negative'}>
                    {formatCurrency(tiers.with_day_of_boards?.net_benefit || 0)}
                  </td>
                </tr>
                <tr>
                  <td>ROI %</td>
                  <td className="positive">{(tiers.insights_only?.roi_percent || 0).toFixed(0)}%</td>
                  <td className="positive">{(tiers.with_or_dashboard?.roi_percent || 0).toFixed(0)}%</td>
                  <td className="positive">{(tiers.with_day_of_boards?.roi_percent || 0).toFixed(0)}%</td>
                </tr>
                <tr>
                  <td>Payback Period</td>
                  <td>{(tiers.insights_only?.payback_months || 0).toFixed(1)} mo</td>
                  <td>{(tiers.with_or_dashboard?.payback_months || 0).toFixed(1)} mo</td>
                  <td>{(tiers.with_day_of_boards?.payback_months || 0).toFixed(1)} mo</td>
                </tr>
                <tr className="highlight">
                  <td>Lifetime Net Value</td>
                  <td className={tiers.insights_only?.lifetime_net_benefit >= 0 ? 'positive' : 'negative'}>
                    {formatCurrency(tiers.insights_only?.lifetime_net_benefit || 0)}
                  </td>
                  <td className={tiers.with_or_dashboard?.lifetime_net_benefit >= 0 ? 'positive' : 'negative'}>
                    {formatCurrency(tiers.with_or_dashboard?.lifetime_net_benefit || 0)}
                  </td>
                  <td className={tiers.with_day_of_boards?.lifetime_net_benefit >= 0 ? 'positive' : 'negative'}>
                    {formatCurrency(tiers.with_day_of_boards?.lifetime_net_benefit || 0)}
                  </td>
                </tr>
                <tr>
                  <td>Lifetime ROI %</td>
                  <td className="positive">{(tiers.insights_only?.lifetime_roi_percent || 0).toFixed(0)}%</td>
                  <td className="positive">{(tiers.with_or_dashboard?.lifetime_roi_percent || 0).toFixed(0)}%</td>
                  <td className="positive">{(tiers.with_day_of_boards?.lifetime_roi_percent || 0).toFixed(0)}%</td>
                </tr>
              </tbody>
            </table>
          </div>

          {/* Benefit Breakdown by Category */}
          <div className="benefit-breakdown">
            <h4>Annual Benefit by Category</h4>
            <p className="benefit-breakdown-intro">
              Where the value comes from at each tier level
            </p>
            <table className="benefit-breakdown-table">
              <thead>
                <tr>
                  <th>Value Category</th>
                  <th>Insights Only</th>
                  <th>+ OR-Dashboard</th>
                  <th>+ Day-of Boards</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>Unlocked Capacity</td>
                  <td className="positive">
                    {formatCurrency(tiers.insights_only?.breakdown?.unlocked_capacity_revenue || 0)}
                    <Tooltip text={TIER_BENEFIT_TOOLTIPS.unlocked_capacity_revenue.insights_only} />
                  </td>
                  <td className="positive">
                    {formatCurrency(tiers.with_or_dashboard?.breakdown?.unlocked_capacity_revenue || 0)}
                    <Tooltip text={TIER_BENEFIT_TOOLTIPS.unlocked_capacity_revenue.with_or_dashboard} />
                  </td>
                  <td className="positive">
                    {formatCurrency(tiers.with_day_of_boards?.breakdown?.unlocked_capacity_revenue || 0)}
                    <Tooltip text={TIER_BENEFIT_TOOLTIPS.unlocked_capacity_revenue.with_day_of_boards} />
                  </td>
                </tr>
                <tr>
                  <td>Cancellation Protection</td>
                  <td className="positive">
                    {formatCurrency(tiers.insights_only?.breakdown?.cancellation_protection || 0)}
                    <Tooltip text={TIER_BENEFIT_TOOLTIPS.cancellation_protection.insights_only} />
                  </td>
                  <td className="positive">
                    {formatCurrency(tiers.with_or_dashboard?.breakdown?.cancellation_protection || 0)}
                    <Tooltip text={TIER_BENEFIT_TOOLTIPS.cancellation_protection.with_or_dashboard} />
                  </td>
                  <td className="positive">
                    {formatCurrency(tiers.with_day_of_boards?.breakdown?.cancellation_protection || 0)}
                    <Tooltip text={TIER_BENEFIT_TOOLTIPS.cancellation_protection.with_day_of_boards} />
                  </td>
                </tr>
                <tr>
                  <td>Overtime Savings</td>
                  <td className="positive">
                    {formatCurrency(tiers.insights_only?.breakdown?.overtime_savings || 0)}
                    <Tooltip text={TIER_BENEFIT_TOOLTIPS.overtime_savings.insights_only} />
                  </td>
                  <td className="positive">
                    {formatCurrency(tiers.with_or_dashboard?.breakdown?.overtime_savings || 0)}
                    <Tooltip text={TIER_BENEFIT_TOOLTIPS.overtime_savings.with_or_dashboard} />
                  </td>
                  <td className="positive">
                    {formatCurrency(tiers.with_day_of_boards?.breakdown?.overtime_savings || 0)}
                    <Tooltip text={TIER_BENEFIT_TOOLTIPS.overtime_savings.with_day_of_boards} />
                  </td>
                </tr>
                <tr>
                  <td>Reporting Savings</td>
                  <td className="positive">
                    {formatCurrency(tiers.insights_only?.breakdown?.reporting_cost_savings || 0)}
                    <Tooltip text={TIER_BENEFIT_TOOLTIPS.reporting_cost_savings.insights_only} />
                  </td>
                  <td className="positive">
                    {formatCurrency(tiers.with_or_dashboard?.breakdown?.reporting_cost_savings || 0)}
                    <Tooltip text={TIER_BENEFIT_TOOLTIPS.reporting_cost_savings.with_or_dashboard} />
                  </td>
                  <td className="positive">
                    {formatCurrency(tiers.with_day_of_boards?.breakdown?.reporting_cost_savings || 0)}
                    <Tooltip text={TIER_BENEFIT_TOOLTIPS.reporting_cost_savings.with_day_of_boards} />
                  </td>
                </tr>
                <tr>
                  <td>Data Accuracy</td>
                  <td className="positive">
                    {formatCurrency(tiers.insights_only?.breakdown?.data_accuracy || 0)}
                    <Tooltip text={TIER_BENEFIT_TOOLTIPS.data_accuracy.insights_only} />
                  </td>
                  <td className="positive">
                    {formatCurrency(tiers.with_or_dashboard?.breakdown?.data_accuracy || 0)}
                    <Tooltip text={TIER_BENEFIT_TOOLTIPS.data_accuracy.with_or_dashboard} />
                  </td>
                  <td className="positive">
                    {formatCurrency(tiers.with_day_of_boards?.breakdown?.data_accuracy || 0)}
                    <Tooltip text={TIER_BENEFIT_TOOLTIPS.data_accuracy.with_day_of_boards} />
                  </td>
                </tr>
                <tr>
                  <td>Surgical Safety</td>
                  <td className="positive">
                    {formatCurrency(tiers.insights_only?.breakdown?.surgical_safety || 0)}
                    <Tooltip text={TIER_BENEFIT_TOOLTIPS.surgical_safety.insights_only} />
                  </td>
                  <td className="positive">
                    {formatCurrency(tiers.with_or_dashboard?.breakdown?.surgical_safety || 0)}
                    <Tooltip text={TIER_BENEFIT_TOOLTIPS.surgical_safety.with_or_dashboard} />
                  </td>
                  <td className="positive">
                    {formatCurrency(tiers.with_day_of_boards?.breakdown?.surgical_safety || 0)}
                    <Tooltip text={TIER_BENEFIT_TOOLTIPS.surgical_safety.with_day_of_boards} />
                  </td>
                </tr>
                <tr className="total-row">
                  <td><strong>Total Annual Benefit</strong></td>
                  <td className="positive"><strong>{formatCurrency(tiers.insights_only?.annual_benefit || 0)}</strong></td>
                  <td className="positive"><strong>{formatCurrency(tiers.with_or_dashboard?.annual_benefit || 0)}</strong></td>
                  <td className="positive"><strong>{formatCurrency(tiers.with_day_of_boards?.annual_benefit || 0)}</strong></td>
                </tr>
              </tbody>
            </table>
          </div>

          {/* How Each Product Drives ROI */}
          <div className="product-explanations-modern">
            <h4>How Each Product Drives ROI</h4>

            <div className="product-cards-grid">
              {/* Insights Card */}
              <div className="product-card" style={{ '--card-color': TIER_COLORS.insights_only }}>
                <div className="product-card-header">
                  <div className="product-card-icon">📊</div>
                  <div className="product-card-title">
                    <span className="product-card-name">{PRODUCT_DESCRIPTIONS.insights.name}</span>
                    <span className="product-card-tagline">{PRODUCT_DESCRIPTIONS.insights.tagline}</span>
                  </div>
                  <div className="product-card-price">${insightsPrice.toLocaleString()}<span>/OR/yr</span></div>
                </div>
                <div className="product-card-body">
                  <div className="product-card-drivers">
                    <div className="driver-item">
                      <span className="driver-badge full">100%</span>
                      <span className="driver-text">Block utilization via surgeon scorecards</span>
                    </div>
                    <div className="driver-item">
                      <span className="driver-badge full">100%</span>
                      <span className="driver-text">Automated reporting & dashboards</span>
                    </div>
                    <div className="driver-item">
                      <span className="driver-badge partial">45%</span>
                      <span className="driver-text">Cancellation pattern analysis</span>
                    </div>
                  </div>
                  <div className="product-card-note">
                    <span className="note-icon">ℹ️</span>
                    Retrospective analytics — identifies issues after they occur
                  </div>
                </div>
              </div>

              {/* OR-Dashboard Card */}
              <div className="product-card" style={{ '--card-color': TIER_COLORS.with_or_dashboard }}>
                <div className="product-card-header">
                  <div className="product-card-icon">🖥️</div>
                  <div className="product-card-title">
                    <span className="product-card-name">{PRODUCT_DESCRIPTIONS.orDashboard.name}</span>
                    <span className="product-card-tagline">{PRODUCT_DESCRIPTIONS.orDashboard.tagline}</span>
                  </div>
                  <div className="product-card-price">+${orDashboardPrice.toLocaleString()}<span>/OR/yr</span></div>
                </div>
                <div className="product-card-body">
                  <div className="product-card-drivers">
                    <div className="driver-item">
                      <span className="driver-badge full">100%</span>
                      <span className="driver-text">Data accuracy via clicker capture</span>
                    </div>
                    <div className="driver-item">
                      <span className="driver-badge full">$15/case</span>
                      <span className="driver-text">Compliance documentation (Active Time Out)</span>
                    </div>
                    <div className="driver-item">
                      <span className="driver-badge partial">50%</span>
                      <span className="driver-text">FCOTS improvement via visibility</span>
                    </div>
                  </div>
                  <div className="product-card-note">
                    <span className="note-icon">✓</span>
                    In-room visibility — keeps surgical team aligned
                  </div>
                </div>
              </div>

              {/* Day-of Boards Card */}
              <div className="product-card" style={{ '--card-color': TIER_COLORS.with_day_of_boards }}>
                <div className="product-card-header">
                  <div className="product-card-icon">📋</div>
                  <div className="product-card-title">
                    <span className="product-card-name">{PRODUCT_DESCRIPTIONS.dayOfBoards.name}</span>
                    <span className="product-card-tagline">{PRODUCT_DESCRIPTIONS.dayOfBoards.tagline}</span>
                  </div>
                  <div className="product-card-price">+${dayOfBoardsPrice.toLocaleString()}<span>/OR/yr</span></div>
                </div>
                <div className="product-card-body">
                  <div className="product-card-drivers">
                    <div className="driver-item">
                      <span className="driver-badge full">95%</span>
                      <span className="driver-text">Cancellation prevention (PreOp Board)</span>
                    </div>
                    <div className="driver-item">
                      <span className="driver-badge full">90%</span>
                      <span className="driver-text">FCOTS via patient readiness tracking</span>
                    </div>
                    <div className="driver-item">
                      <span className="driver-badge full">85%</span>
                      <span className="driver-text">Turnover coordination & scheduling</span>
                    </div>
                  </div>
                  <div className="product-card-note">
                    <span className="note-icon">⚡</span>
                    Real-time intervention — prevents problems before they start
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* Key insights */}
          <div className="tier-insights">
            <h4>The Value Journey</h4>
            <ul>
              <li>
                <strong>Insights alone:</strong> You see the problems clearly. Governance conversations become data-driven. Block utilization improves through accountability. But operational issues are identified after the fact.
              </li>
              <li>
                <strong>Add OR-Dashboard:</strong> Data becomes trustworthy because nurses capture timestamps in real-time via clicker. Active Time Out ensures safety checklist compliance, reducing Never Events. The surgical team stays aligned throughout every case.
              </li>
              <li>
                <strong>Add Day-of Boards:</strong> Now you prevent problems before they start. PreOp Board catches missing prerequisites hours before surgery. Schedule Board gives managers real-time visibility to reduce overtime. Turnover improves because all staff see the same schedule.
              </li>
            </ul>
          </div>
        </div>
      )}
    </div>
  )
}

export default TieredComparison
