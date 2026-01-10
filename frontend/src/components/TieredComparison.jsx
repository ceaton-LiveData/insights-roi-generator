import { useState } from 'react'
import Tooltip from './Tooltip'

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

  const formatPercent = (value) => {
    return `${(value * 100).toFixed(0)}%`
  }

  const tiers = scenarioData.tiers
  const incremental = scenarioData.incremental_value

  return (
    <div className="tiered-comparison">
      <button
        className="tiered-toggle"
        onClick={() => setIsExpanded(!isExpanded)}
        aria-expanded={isExpanded}
      >
        <span className="tiered-toggle-icon">{isExpanded ? '▼' : '▶'}</span>
        <span className="tiered-toggle-text">
          Product Tier Comparison
          <Tooltip text="Compare ROI across product configurations: Insights alone vs. with OR-Dashboard and Day-of Boards add-ons." />
        </span>
      </button>

      {isExpanded && (
        <div className="tiered-content">
          <p className="tiered-intro">
            See how adding OR-Dashboard and Day-of Boards increases value capture for each improvement area.
          </p>

          {/* Tier comparison cards */}
          <div className="tier-cards">
            {['insights_only', 'with_or_dashboard', 'with_day_of_boards'].map((tierKey) => {
              const tier = tiers[tierKey]
              if (!tier) return null

              return (
                <div
                  key={tierKey}
                  className="tier-card"
                  style={{ borderTopColor: TIER_COLORS[tierKey] }}
                >
                  <h4 className="tier-card-title" style={{ color: TIER_COLORS[tierKey] }}>
                    {TIER_LABELS[tierKey]}
                  </h4>
                  <div className="tier-card-cost">
                    {formatCurrency(tier.annual_cost)}/year
                  </div>

                  <div className="tier-card-metrics">
                    <div className="tier-metric">
                      <span className="tier-metric-label">Annual Benefit</span>
                      <span className="tier-metric-value positive">
                        {formatCurrency(tier.annual_benefit)}
                      </span>
                    </div>
                    <div className="tier-metric">
                      <span className="tier-metric-label">Net Benefit</span>
                      <span className={`tier-metric-value ${tier.net_benefit >= 0 ? 'positive' : 'negative'}`}>
                        {formatCurrency(tier.net_benefit)}
                      </span>
                    </div>
                    <div className="tier-metric">
                      <span className="tier-metric-label">ROI</span>
                      <span className="tier-metric-value positive">
                        {tier.roi_percent.toFixed(0)}%
                      </span>
                    </div>
                  </div>
                </div>
              )
            })}
          </div>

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
                  <div className="product-card-price">$7,500<span>/OR/yr</span></div>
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
                  <div className="product-card-price">+$4,500<span>/OR/yr</span></div>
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
                  <div className="product-card-price">+$3,000<span>/OR/yr</span></div>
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
