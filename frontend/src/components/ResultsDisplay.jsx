import Tooltip from './Tooltip'
import { TOOLTIPS } from '../data/tooltips'

function ResultsDisplay({ results, recommendedScenario }) {
  if (!results || !results.scenarios) {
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
    return `${value.toFixed(1)}%`
  }

  const scenarioOrder = ['conservative', 'realistic', 'optimistic']

  return (
    <div className="results-display">
      <h2 className="section-title">ROI Results</h2>

      <div className="scenarios-grid">
        {scenarioOrder.map((scenarioName) => {
          const scenario = results.scenarios[scenarioName]
          const isRecommended = recommendedScenario === scenarioName

          return (
            <div
              key={scenarioName}
              className={`scenario-card ${isRecommended ? 'recommended' : ''}`}
            >
              <h3>
                {scenarioName}
                {isRecommended && <span> (Recommended)</span>}
              </h3>
              <p className="description">{scenario.scenario_description}</p>

              <div className="metric-row">
                <span className="metric-label">
                  Timeline
                  <Tooltip text={TOOLTIPS.timeline_months} />
                </span>
                <span className="metric-value">{scenario.timeline_months} months</span>
              </div>

              <div className="metric-row">
                <span className="metric-label">
                  Annual Benefit
                  <Tooltip text={TOOLTIPS.annual_benefit} />
                </span>
                <span className="metric-value positive">
                  {formatCurrency(scenario.annual_benefit)}
                </span>
              </div>

              <div className="metric-row">
                <span className="metric-label">
                  Annual Cost
                  <Tooltip text={TOOLTIPS.annual_cost} />
                </span>
                <span className="metric-value">{formatCurrency(scenario.annual_cost)}</span>
              </div>

              <div className="metric-row">
                <span className="metric-label">
                  Net Benefit
                  <Tooltip text={TOOLTIPS.net_benefit} />
                </span>
                <span className="metric-value positive">
                  {formatCurrency(scenario.net_benefit)}
                </span>
              </div>

              <div className="metric-row">
                <span className="metric-label">
                  ROI
                  <Tooltip text={TOOLTIPS.roi_percent} />
                </span>
                <span className="metric-value positive">
                  {formatPercent(scenario.roi_percent)}
                </span>
              </div>

              <div className="metric-row">
                <span className="metric-label">
                  Payback Period
                  <Tooltip text={TOOLTIPS.payback_months} />
                </span>
                <span className="metric-value">{scenario.payback_months.toFixed(1)} months</span>
              </div>

              <h4 style={{ marginTop: '1rem', marginBottom: '0.5rem', fontSize: '0.9rem' }}>
                Value Breakdown
              </h4>

              <div className="metric-row">
                <span className="metric-label">
                  Unlocked Capacity
                  <Tooltip text={TOOLTIPS.unlocked_capacity_revenue} />
                </span>
                <span className="metric-value">
                  {formatCurrency(scenario.breakdown.unlocked_capacity_revenue)}
                </span>
              </div>

              <div className="metric-row">
                <span className="metric-label">
                  Cancel Protection
                  <Tooltip text={TOOLTIPS.cancellation_protection} />
                </span>
                <span className="metric-value">
                  {formatCurrency(scenario.breakdown.cancellation_protection)}
                </span>
              </div>

              <div className="metric-row">
                <span className="metric-label">
                  Overtime Savings
                  <Tooltip text={TOOLTIPS.overtime_savings} />
                </span>
                <span className="metric-value">
                  {formatCurrency(scenario.breakdown.overtime_savings)}
                </span>
              </div>

              <h4 style={{ marginTop: '1rem', marginBottom: '0.5rem', fontSize: '0.9rem' }}>
                Impact Details
              </h4>

              <div className="metric-row">
                <span className="metric-label">Hours Unlocked/yr</span>
                <span className="metric-value">{scenario.detail.hours_unlocked.toFixed(0)}</span>
              </div>

              <div className="metric-row">
                <span className="metric-label">Cases Added/yr</span>
                <span className="metric-value">{scenario.detail.cases_added}</span>
              </div>

              <div className="metric-row">
                <span className="metric-label">Cancels Avoided/yr</span>
                <span className="metric-value">{scenario.detail.cancellations_avoided}</span>
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}

export default ResultsDisplay
