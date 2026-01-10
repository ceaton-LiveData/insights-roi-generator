import Tooltip from './Tooltip'
import TieredComparison from './TieredComparison'
import { TOOLTIPS } from '../data/tooltips'

function ResultsDisplay({ results, recommendedScenario, contractYears, implementationCost = 0 }) {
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

      <p className="results-intro">
        Based on <strong>Insights Only</strong> ($7,500/OR). See "Product Tier Comparison" below for add-on products.
      </p>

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

              {implementationCost > 0 && (
                <div className="metric-row">
                  <span className="metric-label">
                    Year 1 Implementation
                    <Tooltip text={TOOLTIPS.implementation_cost_result} />
                  </span>
                  <span className="metric-value">{formatCurrency(implementationCost)}</span>
                </div>
              )}

              <div className="metric-row year-1-total">
                <span className="metric-label">
                  Year 1 Total Cost
                  <Tooltip text={TOOLTIPS.year_1_total_cost} />
                </span>
                <span className="metric-value">{formatCurrency(scenario.annual_cost + implementationCost)}</span>
              </div>

              <div className="metric-row">
                <span className="metric-label">
                  Net Benefit (Year 1)
                  <Tooltip text={TOOLTIPS.net_benefit} />
                </span>
                <span className={`metric-value ${scenario.net_benefit >= 0 ? 'positive' : 'negative'}`}>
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

              <div className="breakdown-item">
                <div className="metric-row">
                  <span className="metric-label">
                    Unlocked Capacity
                    <Tooltip text={TOOLTIPS.unlocked_capacity_revenue} />
                  </span>
                  <span className="metric-value">
                    {formatCurrency(scenario.breakdown.unlocked_capacity_revenue)}
                  </span>
                </div>
                <div className="dashboard-callout">
                  Driven by: Block Utilization Dashboard, Surgeon Scorecards
                </div>
              </div>

              <div className="breakdown-item">
                <div className="metric-row">
                  <span className="metric-label">
                    Cancel Protection
                    <Tooltip text={TOOLTIPS.cancellation_protection} />
                  </span>
                  <span className="metric-value">
                    {formatCurrency(scenario.breakdown.cancellation_protection)}
                  </span>
                </div>
                <div className="dashboard-callout">
                  Driven by: Cancellation Root Cause Analysis, Pattern Detection
                </div>
              </div>

              <div className="breakdown-item">
                <div className="metric-row">
                  <span className="metric-label">
                    Overtime Savings
                    <Tooltip text={TOOLTIPS.overtime_savings} />
                  </span>
                  <span className="metric-value">
                    {formatCurrency(scenario.breakdown.overtime_savings)}
                  </span>
                </div>
                <div className="dashboard-callout">
                  Driven by: First Case Dashboard, Turnover Tracking
                </div>
              </div>

              <div className="breakdown-item">
                <div className="metric-row">
                  <span className="metric-label">
                    Reporting Savings
                    <Tooltip text={TOOLTIPS.reporting_cost_savings} />
                  </span>
                  <span className="metric-value">
                    {formatCurrency(scenario.breakdown.reporting_cost_savings || 0)}
                  </span>
                </div>
                <div className="dashboard-callout">
                  Driven by: Automated Reports, Custom Dashboards
                </div>
              </div>

              <h4 style={{ marginTop: '1rem', marginBottom: '0.5rem', fontSize: '0.9rem' }}>
                {contractYears}-Year Contract Value
              </h4>

              <div className="metric-row">
                <span className="metric-label">
                  Lifetime Benefit
                  <Tooltip text={TOOLTIPS.lifetime_benefit} />
                </span>
                <span className="metric-value positive">
                  {formatCurrency(scenario.lifetime_benefit || 0)}
                </span>
              </div>

              <div className="metric-row">
                <span className="metric-label">
                  Lifetime Cost
                  <Tooltip text={TOOLTIPS.lifetime_cost} />
                </span>
                <span className="metric-value">
                  {formatCurrency(scenario.lifetime_cost || 0)}
                </span>
              </div>

              <div className="metric-row">
                <span className="metric-label">
                  Lifetime Net Benefit
                  <Tooltip text={TOOLTIPS.lifetime_net_benefit} />
                </span>
                <span className="metric-value positive">
                  {formatCurrency(scenario.lifetime_net_benefit || 0)}
                </span>
              </div>

              <div className="metric-row">
                <span className="metric-label">
                  Lifetime ROI
                  <Tooltip text={TOOLTIPS.lifetime_roi_percent} />
                </span>
                <span className="metric-value positive">
                  {formatPercent(scenario.lifetime_roi_percent || 0)}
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

              {/* Scenario Assumptions Section */}
              {scenario.assumptions && (
                <>
                  <h4 style={{ marginTop: '1rem', marginBottom: '0.5rem', fontSize: '0.9rem' }}>
                    Scenario Assumptions
                    <Tooltip text="The improvement assumptions used for this scenario. Shows both the base assumption and the actual value applied after any scaling or caps." />
                  </h4>

                  <div className="assumptions-grid">
                    <div className="assumption-item">
                      <span className="assumption-label">
                        Block Util Improvement
                        <Tooltip text={TOOLTIPS.block_util_improvement} />
                      </span>
                      <span className="assumption-value">
                        {scenario.assumptions.block_utilization_improvement_pp_applied !== scenario.assumptions.block_utilization_improvement_pp ? (
                          <>
                            <span className="assumption-base">{scenario.assumptions.block_utilization_improvement_pp}pp</span>
                            <span className="assumption-arrow">→</span>
                            <span className="assumption-applied">{scenario.assumptions.block_utilization_improvement_pp_applied}pp</span>
                          </>
                        ) : (
                          <span>{scenario.assumptions.block_utilization_improvement_pp}pp</span>
                        )}
                      </span>
                    </div>

                    <div className="assumption-item">
                      <span className="assumption-label">
                        Cancel Rate Reduction
                        <Tooltip text={TOOLTIPS.cancel_rate_reduction} />
                      </span>
                      <span className="assumption-value">
                        {scenario.assumptions.cancellation_rate_reduction_pct_applied !== scenario.assumptions.cancellation_rate_reduction_pct ? (
                          <>
                            <span className="assumption-base">{scenario.assumptions.cancellation_rate_reduction_pct}%</span>
                            <span className="assumption-arrow">→</span>
                            <span className="assumption-applied">{scenario.assumptions.cancellation_rate_reduction_pct_applied}%</span>
                          </>
                        ) : (
                          <span>{scenario.assumptions.cancellation_rate_reduction_pct}%</span>
                        )}
                      </span>
                    </div>

                    <div className="assumption-item">
                      <span className="assumption-label">
                        FCOTS Improvement
                        <Tooltip text={TOOLTIPS.fcots_improvement} />
                      </span>
                      <span className="assumption-value">
                        {scenario.assumptions.fcots_improvement_pp_applied !== scenario.assumptions.fcots_improvement_pp ? (
                          <>
                            <span className="assumption-base">{scenario.assumptions.fcots_improvement_pp}pp</span>
                            <span className="assumption-arrow">→</span>
                            <span className="assumption-applied">{scenario.assumptions.fcots_improvement_pp_applied}pp</span>
                          </>
                        ) : (
                          <span>{scenario.assumptions.fcots_improvement_pp}pp</span>
                        )}
                      </span>
                    </div>

                    <div className="assumption-item">
                      <span className="assumption-label">
                        Turnover Reduction
                        <Tooltip text={TOOLTIPS.turnover_reduction} />
                      </span>
                      <span className="assumption-value">
                        {scenario.assumptions.turnover_reduction_min_applied !== scenario.assumptions.turnover_reduction_min ? (
                          <>
                            <span className="assumption-base">{scenario.assumptions.turnover_reduction_min}min</span>
                            <span className="assumption-arrow">→</span>
                            <span className="assumption-applied">{scenario.assumptions.turnover_reduction_min_applied}min</span>
                          </>
                        ) : (
                          <span>{scenario.assumptions.turnover_reduction_min}min</span>
                        )}
                      </span>
                    </div>
                  </div>

                  {scenario.assumptions.notes && scenario.assumptions.notes.length > 0 && (
                    <div className="assumption-notes">
                      {scenario.assumptions.notes.map((note, index) => (
                        <p key={index} className="assumption-note">{note}</p>
                      ))}
                    </div>
                  )}
                </>
              )}
            </div>
          )
        })}
      </div>

      {/* Tiered Product Comparison Section */}
      {results.tiered_results && (
        <TieredComparison
          tieredResults={results.tiered_results}
          scenario="realistic"
        />
      )}
    </div>
  )
}

export default ResultsDisplay
