import { useState } from 'react'
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  ReferenceLine,
} from 'recharts'

function ROIGraph({ results, contractYears, benefitRetentionPct, implementationCost = 0 }) {
  const [isExpanded, setIsExpanded] = useState(false)

  if (!results?.scenarios) return null

  const { conservative, realistic, optimistic } = results.scenarios
  const retentionRate = benefitRetentionPct / 100

  // Helper to calculate cumulative net benefit at any point in time (in months)
  // Implementation cost is a one-time Year 1 cost
  const getCumulativeNetAtMonths = (scenario, months) => {
    const years = months / 12
    if (years <= 0) return 0

    // Year 1: linear accumulation (implementation cost applied proportionally)
    if (years <= 1) {
      const benefit = scenario.annual_benefit * years
      const cost = scenario.annual_cost * years
      // Implementation cost is incurred upfront, so apply it proportionally in Year 1
      const implCost = implementationCost * years
      return benefit - cost - implCost
    }

    // After Year 1: Year 1 full + subsequent years at retention rate
    // Full implementation cost only in Year 1
    const year1Net = scenario.annual_benefit - scenario.annual_cost - implementationCost
    const additionalYears = years - 1
    const additionalBenefit = scenario.annual_benefit * retentionRate * additionalYears
    const additionalCost = scenario.annual_cost * additionalYears
    return year1Net + additionalBenefit - additionalCost
  }

  // Calculate break-even point in months for a scenario
  const calculateBreakEven = (scenario) => {
    // Year 1 total cost includes implementation
    const year1TotalCost = scenario.annual_cost + implementationCost

    // Check if break-even happens in Year 1 (linear accumulation)
    const year1Net = scenario.annual_benefit - year1TotalCost
    if (year1Net > 0) {
      // Break-even in Year 1
      const monthsToBreakEven = (year1TotalCost / scenario.annual_benefit) * 12
      return monthsToBreakEven
    }

    // Check subsequent years
    const annualNetAfterYear1 = (scenario.annual_benefit * retentionRate) - scenario.annual_cost
    if (annualNetAfterYear1 <= 0) {
      // Never breaks even if annual net is negative or zero
      return null
    }

    // Linear search to find break-even after Year 1
    const year1Deficit = year1TotalCost - scenario.annual_benefit
    const monthsAfterYear1 = (year1Deficit / annualNetAfterYear1) * 12
    return 12 + monthsAfterYear1
  }

  const breakEvenPoints = {
    conservative: calculateBreakEven(conservative),
    realistic: calculateBreakEven(realistic),
    optimistic: calculateBreakEven(optimistic),
  }

  // Calculate cumulative missed opportunity (what they lose by NOT using Insights)
  // This is the realistic benefit they would have gained, shown as a negative
  const getMissedOpportunityAtMonths = (months) => {
    const years = months / 12
    if (years <= 0) return 0

    // Year 1: linear accumulation of missed benefit
    if (years <= 1) {
      return -Math.round(realistic.annual_benefit * years)
    }

    // After Year 1: Year 1 full + subsequent years at retention rate
    const year1Missed = realistic.annual_benefit
    const additionalYears = years - 1
    const additionalMissed = realistic.annual_benefit * retentionRate * additionalYears
    return -Math.round(year1Missed + additionalMissed)
  }

  // Build data for each year
  const data = []
  for (let year = 0; year <= contractYears; year++) {
    data.push({
      year: year,
      conservative: Math.round(getCumulativeNetAtMonths(conservative, year * 12)),
      realistic: Math.round(getCumulativeNetAtMonths(realistic, year * 12)),
      optimistic: Math.round(getCumulativeNetAtMonths(optimistic, year * 12)),
      statusQuo: getMissedOpportunityAtMonths(year * 12),
    })
  }

  // Format X-axis tick to show "Start" for 0, "Year N" for others
  const formatXAxis = (value) => {
    if (value === 0) return 'Start'
    return `Year ${value}`
  }

  const formatCurrency = (value) => {
    if (value >= 1000000) {
      return `$${(value / 1000000).toFixed(1)}M`
    } else if (value >= 1000) {
      return `$${(value / 1000).toFixed(0)}K`
    } else if (value <= -1000000) {
      return `-$${(Math.abs(value) / 1000000).toFixed(1)}M`
    } else if (value <= -1000) {
      return `-$${(Math.abs(value) / 1000).toFixed(0)}K`
    }
    return `$${value}`
  }

  const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
      const displayLabel = label === 0 ? 'Start' : `Year ${label}`
      return (
        <div className="graph-tooltip">
          <p className="tooltip-label">{displayLabel}</p>
          {payload.map((entry, index) => (
            <p key={index} style={{ color: entry.color }}>
              {entry.name}: {formatCurrency(entry.value)}
            </p>
          ))}
        </div>
      )
    }
    return null
  }

  return (
    <div className="collapsible-section roi-graph-section">
      <button
        className="collapsible-header"
        onClick={() => setIsExpanded(!isExpanded)}
      >
        <span>View ROI Projection Chart ({contractYears}-Year Visual)</span>
        <span className="collapse-icon">{isExpanded ? '−' : '+'}</span>
      </button>

      {isExpanded && (
        <div className="collapsible-content">
          <div className="graph-container">
            <ResponsiveContainer width="100%" height={350}>
              <LineChart
                data={data}
                margin={{ top: 20, right: 30, left: 20, bottom: 10 }}
              >
                <CartesianGrid strokeDasharray="3 3" stroke="#e0e0e0" />
                <XAxis
                  dataKey="year"
                  tickFormatter={formatXAxis}
                  tick={{ fill: '#666' }}
                  type="number"
                  domain={[0, contractYears]}
                  ticks={Array.from({ length: contractYears + 1 }, (_, i) => i)}
                />
                <YAxis
                  tickFormatter={formatCurrency}
                  tick={{ fill: '#666' }}
                />
                <Tooltip content={<CustomTooltip />} />
                <Legend />
                <ReferenceLine y={0} stroke="#999" strokeDasharray="5 5" />
                <Line
                  type="monotone"
                  dataKey="statusQuo"
                  name="Without Insights"
                  stroke="#dc2626"
                  strokeWidth={2}
                  strokeDasharray="8 4"
                  dot={false}
                  activeDot={{ r: 5 }}
                />
                <Line
                  type="monotone"
                  dataKey="conservative"
                  name="Conservative"
                  stroke="#6b7280"
                  strokeWidth={2}
                  dot={false}
                  activeDot={{ r: 5 }}
                />
                <Line
                  type="monotone"
                  dataKey="realistic"
                  name="Realistic"
                  stroke="#2563eb"
                  strokeWidth={3}
                  dot={false}
                  activeDot={{ r: 6 }}
                />
                <Line
                  type="monotone"
                  dataKey="optimistic"
                  name="Optimistic"
                  stroke="#059669"
                  strokeWidth={2}
                  dot={false}
                  activeDot={{ r: 5 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
          <div className="break-even-summary">
            <h4>Break-Even Points</h4>
            <div className="break-even-items">
              <span className="break-even-item" style={{ color: '#059669' }}>
                Optimistic: {breakEvenPoints.optimistic !== null
                  ? `${breakEvenPoints.optimistic.toFixed(1)} months`
                  : 'N/A'}
              </span>
              <span className="break-even-item" style={{ color: '#2563eb' }}>
                Realistic: {breakEvenPoints.realistic !== null
                  ? `${breakEvenPoints.realistic.toFixed(1)} months`
                  : 'N/A'}
              </span>
              <span className="break-even-item" style={{ color: '#6b7280' }}>
                Conservative: {breakEvenPoints.conservative !== null
                  ? `${breakEvenPoints.conservative.toFixed(1)} months`
                  : 'N/A'}
              </span>
            </div>
          </div>
          <p className="graph-note">
            Cumulative net benefit over {contractYears}-year contract.
            Year 1 shows full improvement; subsequent years assume {benefitRetentionPct}% benefit retention.
            The red dashed line shows the opportunity cost of not implementing Insights.
          </p>
        </div>
      )}
    </div>
  )
}

export default ROIGraph
