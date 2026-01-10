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
}

function TieredComparison({ tieredResults, scenario = 'realistic' }) {
  const [isExpanded, setIsExpanded] = useState(false)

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
            <h4>
              Why the Difference? (Capture Rates)
              <Tooltip text="Each product tier captures a different percentage of potential value. Insights enables governance; add-ons enable real-time intervention." />
            </h4>
            <p className="capture-rates-intro">
              Each product tier captures a different % of potential value:
            </p>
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
          </div>

          {/* Key insights */}
          <div className="tier-insights">
            <h4>Key Insights</h4>
            <ul>
              <li>
                <strong>Block utilization</strong> is 100% captured by Insights alone (governance-driven)
              </li>
              <li>
                <strong>OR-Dashboard</strong> adds real-time in-room visibility and automated timestamps
              </li>
              <li>
                <strong>Day-of Boards</strong> enables PreOp readiness tracking to prevent cancellations
              </li>
            </ul>
          </div>
        </div>
      )}
    </div>
  )
}

export default TieredComparison
