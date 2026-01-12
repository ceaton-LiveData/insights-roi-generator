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
  // Graph starts at negative (full Year 1 cost + implementation) then benefits accrue
  // Benefits have a 45-day delay before they start accruing
  const BENEFIT_DELAY_DAYS = 45
  const BENEFIT_DELAY_MONTHS = BENEFIT_DELAY_DAYS / 30

  const getCumulativeNetAtMonths = (scenario, months) => {
    // At month 0 (start): full upfront investment (Year 1 cost + implementation)
    const upfrontInvestment = scenario.annual_cost + implementationCost

    if (months <= 0) {
      return -upfrontInvestment
    }

    // Benefits start accruing after the delay period
    const effectiveBenefitMonths = Math.max(0, months - BENEFIT_DELAY_MONTHS)

    // Year 1: linear benefit accumulation after delay, costs already paid upfront
    if (months <= 12) {
      const benefit = scenario.annual_benefit * (effectiveBenefitMonths / 12)
      return benefit - upfrontInvestment
    }

    // After Year 1: Year 1 benefit (minus delay) + subsequent years at retention rate
    const year1Benefit = scenario.annual_benefit * ((12 - BENEFIT_DELAY_MONTHS) / 12)
    const additionalYears = (months - 12) / 12
    const additionalBenefit = scenario.annual_benefit * retentionRate * additionalYears
    const additionalCost = scenario.annual_cost * additionalYears

    return year1Benefit - upfrontInvestment + additionalBenefit - additionalCost
  }

  // Calculate break-even point in months for a scenario
  // Break-even is when cumulative net benefit crosses from negative to positive
  const calculateBreakEven = (scenario) => {
    const upfrontInvestment = scenario.annual_cost + implementationCost
    const monthlyBenefit = scenario.annual_benefit / 12

    // Benefits start after delay, need to accumulate enough to cover upfront investment
    // After delay: benefits accrue at monthly rate
    // Break-even when: monthlyBenefit * (months - delay) = upfrontInvestment

    const monthsToBreakEven = BENEFIT_DELAY_MONTHS + (upfrontInvestment / monthlyBenefit)

    // Check if break-even happens within Year 1
    if (monthsToBreakEven <= 12) {
      return monthsToBreakEven
    }

    // Check subsequent years with retention rate
    const year1Benefit = scenario.annual_benefit * ((12 - BENEFIT_DELAY_MONTHS) / 12)
    const year1Deficit = upfrontInvestment - year1Benefit

    if (year1Deficit <= 0) {
      // Already broke even in Year 1
      return monthsToBreakEven
    }

    const annualNetAfterYear1 = (scenario.annual_benefit * retentionRate) - scenario.annual_cost
    if (annualNetAfterYear1 <= 0) {
      // Never breaks even if annual net is negative or zero
      return null
    }

    // Calculate months after Year 1 needed to cover remaining deficit
    const monthsAfterYear1 = (year1Deficit / annualNetAfterYear1) * 12
    return 12 + monthsAfterYear1
  }

  const breakEvenPoints = {
    conservative: calculateBreakEven(conservative),
    realistic: calculateBreakEven(realistic),
    optimistic: calculateBreakEven(optimistic),
  }

  // Build data for each year
  const data = []
  for (let year = 0; year <= contractYears; year++) {
    data.push({
      year: year,
      conservative: Math.round(getCumulativeNetAtMonths(conservative, year * 12)),
      realistic: Math.round(getCumulativeNetAtMonths(realistic, year * 12)),
      optimistic: Math.round(getCumulativeNetAtMonths(optimistic, year * 12)),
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
            Graph starts at negative (Year 1 cost{implementationCost > 0 ? ' + implementation' : ''}) as upfront investment.
            Benefits begin accruing after ~45-day implementation period.
            Subsequent years assume {benefitRetentionPct}% benefit retention.
          </p>
        </div>
      )}
    </div>
  )
}

export default ROIGraph
