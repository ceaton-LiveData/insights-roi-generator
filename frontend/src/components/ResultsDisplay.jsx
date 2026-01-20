import { useState } from 'react'
import Tooltip from './Tooltip'
import { TOOLTIPS } from '../data/tooltips'

function ResultsDisplay({ results, recommendedScenario, contractYears, implementationCost = 0, inputs }) {
  const [expandedScenario, setExpandedScenario] = useState(null)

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

  // Get Insights price from inputs (tier pricing)
  const insightsPrice = inputs?.insights_price_per_or || 7500
  const orCount = inputs?.or_count || 1
  const benefitRetention = (inputs?.benefit_retention_pct || 80) / 100

  // Calculate dynamic annual cost
  const annualCost = insightsPrice * orCount
  const year1TotalCost = annualCost + implementationCost

  // Helper to recalculate scenario values with dynamic pricing
  const getScenarioValues = (scenario) => {
    const netBenefit = scenario.annual_benefit - year1TotalCost
    const roiPercent = year1TotalCost > 0 ? (netBenefit / year1TotalCost) * 100 : 0

    // Recalculate lifetime values
    const lifetimeBenefit = contractYears === 1
      ? scenario.annual_benefit
      : scenario.annual_benefit + (scenario.annual_benefit * benefitRetention * (contractYears - 1))
    const lifetimeCost = (annualCost * contractYears) + implementationCost
    const lifetimeNetBenefit = lifetimeBenefit - lifetimeCost
    const lifetimeRoiPercent = lifetimeCost > 0 ? (lifetimeNetBenefit / lifetimeCost) * 100 : 0

    return {
      netBenefit,
      roiPercent,
      lifetimeBenefit,
      lifetimeCost,
      lifetimeNetBenefit,
      lifetimeRoiPercent
    }
  }

  const scenarioOrder = ['conservative', 'realistic', 'optimistic']

  return (
    <div className="results-display">
      {/* Simplified scenario comparison */}
      <div className="scenario-comparison">
        <h3 className="comparison-title">Scenario Comparison</h3>
        <p className="comparison-subtitle">
          Based on <strong>Insights Only</strong> ({formatCurrency(insightsPrice)}/OR) - click any scenario for details
        </p>

        <div className="scenarios-compact">
          {scenarioOrder.map((scenarioName) => {
            const scenario = results.scenarios[scenarioName]
            const isRecommended = recommendedScenario === scenarioName
            const isExpanded = expandedScenario === scenarioName
            const values = getScenarioValues(scenario)

            return (
              <div key={scenarioName} className="scenario-compact-wrapper">
                {/* Compact card - always visible */}
                <div
                  className={`scenario-compact ${isRecommended ? 'recommended' : ''} ${isExpanded ? 'expanded' : ''}`}
                  onClick={() => setExpandedScenario(isExpanded ? null : scenarioName)}
                >
                  <div className="scenario-compact-header">
                    <span className="scenario-name">
                      {scenarioName.charAt(0).toUpperCase() + scenarioName.slice(1)}
                      {isRecommended && <span className="recommended-badge">Recommended</span>}
                    </span>
                    <span className="expand-icon">{isExpanded ? '−' : '+'}</span>
                  </div>

                  <div className="scenario-compact-metrics">
                    <div className="compact-metric">
                      <span className={`compact-value ${values.netBenefit >= 0 ? 'positive' : 'negative'}`}>
                        {formatCurrency(values.netBenefit)}
                      </span>
                      <span className="compact-label">Net Benefit</span>
                    </div>
                    <div className="compact-metric">
                      <span className={`compact-value ${values.roiPercent >= 0 ? 'positive' : 'negative'}`}>{formatPercent(values.roiPercent)}</span>
                      <span className="compact-label">ROI</span>
                    </div>
                    <div className="compact-metric">
                      <span className="compact-value">{scenario.payback_months.toFixed(1)} mo</span>
                      <span className="compact-label">Payback</span>
                    </div>
                  </div>
                </div>

                {/* Expanded details */}
                {isExpanded && (
                  <div className="scenario-details">
                    <p className="scenario-description">{scenario.scenario_description}</p>

                    {/* Financial Summary */}
                    <div className="details-section">
                      <h4>Year 1 Financial Summary</h4>
                      <div className="details-grid">
                        <div className="detail-row">
                          <span className="detail-label">
                            Annual Benefit <Tooltip text={TOOLTIPS.annual_benefit} />
                          </span>
                          <span className="detail-value positive">{formatCurrency(scenario.annual_benefit)}</span>
                        </div>
                        <div className="detail-row">
                          <span className="detail-label">
                            Annual Cost <Tooltip text={TOOLTIPS.annual_cost} />
                          </span>
                          <span className="detail-value">{formatCurrency(annualCost)}</span>
                        </div>
                        {implementationCost > 0 && (
                          <div className="detail-row">
                            <span className="detail-label">
                              Implementation <Tooltip text={TOOLTIPS.implementation_cost_result} />
                            </span>
                            <span className="detail-value">{formatCurrency(implementationCost)}</span>
                          </div>
                        )}
                        <div className="detail-row highlight">
                          <span className="detail-label">
                            Year 1 Total Cost <Tooltip text={TOOLTIPS.year_1_total_cost} />
                          </span>
                          <span className="detail-value">{formatCurrency(year1TotalCost)}</span>
                        </div>
                      </div>
                    </div>

                    {/* Value Breakdown */}
                    <div className="details-section">
                      <h4>Value Breakdown</h4>
                      <div className="details-grid">
                        <div className="detail-row">
                          <span className="detail-label">
                            Unlocked Capacity <Tooltip text={TOOLTIPS.unlocked_capacity_revenue} />
                          </span>
                          <span className="detail-value">{formatCurrency(scenario.breakdown.unlocked_capacity_revenue)}</span>
                        </div>
                        <div className="detail-row">
                          <span className="detail-label">
                            Cancel Protection <Tooltip text={TOOLTIPS.cancellation_protection} />
                          </span>
                          <span className="detail-value">{formatCurrency(scenario.breakdown.cancellation_protection)}</span>
                        </div>
                        <div className="detail-row">
                          <span className="detail-label">
                            Overtime Savings <Tooltip text={TOOLTIPS.overtime_savings} />
                          </span>
                          <span className="detail-value">{formatCurrency(scenario.breakdown.overtime_savings)}</span>
                        </div>
                        <div className="detail-row">
                          <span className="detail-label">
                            Reporting Savings <Tooltip text={TOOLTIPS.reporting_cost_savings} />
                          </span>
                          <span className="detail-value">{formatCurrency(scenario.breakdown.reporting_cost_savings || 0)}</span>
                        </div>
                      </div>
                    </div>

                    {/* Lifetime Value */}
                    <div className="details-section">
                      <h4>{contractYears}-Year Contract Value</h4>
                      <div className="details-grid">
                        <div className="detail-row">
                          <span className="detail-label">
                            Lifetime Benefit <Tooltip text={TOOLTIPS.lifetime_benefit} />
                          </span>
                          <span className="detail-value positive">{formatCurrency(values.lifetimeBenefit)}</span>
                        </div>
                        <div className="detail-row">
                          <span className="detail-label">
                            Lifetime Cost <Tooltip text={TOOLTIPS.lifetime_cost} />
                          </span>
                          <span className="detail-value">{formatCurrency(values.lifetimeCost)}</span>
                        </div>
                        <div className="detail-row highlight">
                          <span className="detail-label">
                            Lifetime Net <Tooltip text={TOOLTIPS.lifetime_net_benefit} />
                          </span>
                          <span className={`detail-value ${values.lifetimeNetBenefit >= 0 ? 'positive' : 'negative'}`}>{formatCurrency(values.lifetimeNetBenefit)}</span>
                        </div>
                        <div className="detail-row">
                          <span className="detail-label">
                            Lifetime ROI <Tooltip text={TOOLTIPS.lifetime_roi_percent} />
                          </span>
                          <span className={`detail-value ${values.lifetimeRoiPercent >= 0 ? 'positive' : 'negative'}`}>{formatPercent(values.lifetimeRoiPercent)}</span>
                        </div>
                      </div>
                    </div>

                    {/* Impact Details */}
                    <div className="details-section">
                      <h4>Operational Impact</h4>
                      <div className="impact-chips">
                        <span className="impact-chip">
                          <strong>{scenario.detail.hours_unlocked.toFixed(0)}</strong> hrs unlocked/yr
                        </span>
                        <span className="impact-chip">
                          <strong>{scenario.detail.cases_added}</strong> cases added/yr
                        </span>
                        <span className="impact-chip">
                          <strong>{scenario.detail.cancellations_avoided}</strong> cancels avoided/yr
                        </span>
                      </div>
                    </div>

                    {/* Assumptions (if different from base) */}
                    {scenario.assumptions && scenario.assumptions.notes && scenario.assumptions.notes.length > 0 && (
                      <div className="details-section assumptions-section">
                        <h4>Calculation Notes</h4>
                        <ul className="assumption-notes-list">
                          {scenario.assumptions.notes.map((note, index) => (
                            <li key={index}>{note}</li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>
                )}
              </div>
            )
          })}
        </div>
      </div>
    </div>
  )
}

export default ResultsDisplay
