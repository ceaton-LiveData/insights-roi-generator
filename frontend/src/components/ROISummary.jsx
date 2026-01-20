import Tooltip from './Tooltip'
import { TOOLTIPS } from '../data/tooltips'

function ROISummary({ results, recommendedScenario, contractYears, implementationCost = 0, inputs }) {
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

  // Get Insights price from inputs (tier pricing)
  const insightsPrice = inputs?.insights_price_per_or || 7500
  const orCount = inputs?.or_count || 1

  // Calculate annual cost using dynamic pricing
  const annualCost = insightsPrice * orCount
  const year1TotalCost = annualCost + implementationCost

  // Recalculate net benefit and ROI with dynamic pricing
  const netBenefit = scenario.annual_benefit - year1TotalCost
  const roiPercent = year1TotalCost > 0 ? (netBenefit / year1TotalCost) * 100 : 0

  // Recalculate lifetime values with dynamic pricing
  const contractYearsNum = contractYears || 3
  const benefitRetention = (inputs?.benefit_retention_pct || 80) / 100
  const lifetimeBenefit = contractYearsNum === 1
    ? scenario.annual_benefit
    : scenario.annual_benefit + (scenario.annual_benefit * benefitRetention * (contractYearsNum - 1))
  const lifetimeCost = (annualCost * contractYearsNum) + implementationCost
  const lifetimeNetBenefit = lifetimeBenefit - lifetimeCost

  // Get assumptions from scenario
  const assumptions = scenario.assumptions || {}
  const blockImprovementPp = assumptions.block_utilization_improvement_pp_applied || assumptions.block_utilization_improvement_pp || 4
  const cancellationReductionPct = assumptions.cancellation_rate_reduction_pct_applied || assumptions.cancellation_rate_reduction_pct || 25
  const timelineMonths = assumptions.timeline_months || 9

  // Current facility metrics for context
  const currentBlockUtil = inputs?.block_utilization_pct || 55
  const currentCancellation = inputs?.cancellation_rate_pct || 8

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
          <div className={`roi-summary-value ${netBenefit >= 0 ? 'positive' : 'negative'}`}>
            {formatCurrency(netBenefit)}
          </div>
          <div className="roi-summary-label">
            Year 1 Net Benefit
            <Tooltip text={TOOLTIPS.net_benefit} />
          </div>
        </div>

        <div className="roi-summary-card">
          <div className={`roi-summary-value ${roiPercent >= 0 ? 'positive' : 'negative'}`}>
            {roiPercent.toFixed(0)}%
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
          <div className={`roi-summary-value ${lifetimeNetBenefit >= 0 ? 'positive' : 'negative'}`}>
            {formatCurrency(lifetimeNetBenefit)}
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
          Based on <strong>Insights Only</strong> ({formatCurrency(insightsPrice)}/OR)
        </span>
      </div>

      <div className="roi-summary-assumptions">
        <span className="assumptions-label">Assumptions:</span>
        <span className="assumption-item">
          Block Util: {currentBlockUtil}% → {Math.min(currentBlockUtil + blockImprovementPp, 85)}%
        </span>
        <span className="assumption-divider">•</span>
        <span className="assumption-item">
          Cancellations: {currentCancellation}% → {(currentCancellation * (1 - cancellationReductionPct / 100)).toFixed(1)}%
        </span>
        <span className="assumption-divider">•</span>
        <span className="assumption-item">
          Time to Value: {timelineMonths} mo
        </span>
      </div>
    </div>
  )
}

export default ROISummary
