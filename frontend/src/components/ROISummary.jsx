import Tooltip from './Tooltip'
import { TOOLTIPS } from '../data/tooltips'

function ROISummary({ results, recommendedScenario, contractYears, implementationCost = 0 }) {
  if (!results?.scenarios) return null

  const scenario = results.scenarios[recommendedScenario] || results.scenarios.realistic
  if (!scenario) return null

  const formatCurrency = (value) => {
    if (Math.abs(value) >= 1000000) {
      return `$${(value / 1000000).toFixed(1)}M`
    }
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    }).format(value)
  }

  const year1TotalCost = scenario.annual_cost + implementationCost

  return (
    <div className="roi-summary">
      <div className="roi-summary-header">
        <h2>Insights Only ROI Summary</h2>
        <span className="roi-summary-scenario">
          {recommendedScenario.charAt(0).toUpperCase() + recommendedScenario.slice(1)} Scenario
        </span>
      </div>

      <div className="roi-summary-grid">
        <div className="roi-summary-card primary">
          <div className="roi-summary-value positive">
            {formatCurrency(scenario.net_benefit)}
          </div>
          <div className="roi-summary-label">
            Year 1 Net Benefit
            <Tooltip text={TOOLTIPS.net_benefit} />
          </div>
        </div>

        <div className="roi-summary-card">
          <div className="roi-summary-value positive">
            {scenario.roi_percent.toFixed(0)}%
          </div>
          <div className="roi-summary-label">
            ROI
            <Tooltip text={TOOLTIPS.roi_percent} />
          </div>
        </div>

        <div className="roi-summary-card">
          <div className="roi-summary-value">
            {scenario.payback_months.toFixed(1)} mo
          </div>
          <div className="roi-summary-label">
            Payback Period
            <Tooltip text={TOOLTIPS.payback_months} />
          </div>
        </div>

        <div className="roi-summary-card">
          <div className="roi-summary-value positive">
            {formatCurrency(scenario.lifetime_net_benefit || 0)}
          </div>
          <div className="roi-summary-label">
            {contractYears}-Year Net Value
            <Tooltip text={TOOLTIPS.lifetime_net_benefit} />
          </div>
        </div>
      </div>

      <div className="roi-summary-context">
        <span className="context-item">
          <strong>{formatCurrency(scenario.annual_benefit)}</strong> annual benefit
        </span>
        <span className="context-divider">|</span>
        <span className="context-item">
          <strong>{formatCurrency(year1TotalCost)}</strong> Year 1 cost
        </span>
        <span className="context-divider">|</span>
        <span className="context-item">
          Based on <strong>Insights Only</strong> ($7,500/OR)
        </span>
      </div>
    </div>
  )
}

export default ROISummary
