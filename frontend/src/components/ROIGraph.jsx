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

function ROIGraph({ results, contractYears, benefitRetentionPct }) {
  const [isExpanded, setIsExpanded] = useState(true)

  if (!results?.scenarios) return null

  const { conservative, realistic, optimistic } = results.scenarios

  // Build data for each year
  const data = []
  for (let year = 0; year <= contractYears; year++) {
    if (year === 0) {
      // Starting point
      data.push({
        year: 'Start',
        conservative: 0,
        realistic: 0,
        optimistic: 0,
        cost: 0,
      })
    } else {
      // Calculate cumulative values
      const retentionRate = benefitRetentionPct / 100
      const yearFactor = year === 1 ? 1 : 1 + (retentionRate * (year - 1))

      // Cumulative benefits: Year 1 full, Years 2+ at retention rate
      const getCumulativeBenefit = (scenario) => {
        if (year === 1) return scenario.annual_benefit
        // Year 1 + sum of retained benefits for years 2 to current
        let cumulative = scenario.annual_benefit
        for (let y = 2; y <= year; y++) {
          cumulative += scenario.annual_benefit * retentionRate
        }
        return cumulative
      }

      const cumulativeCost = scenario => scenario.annual_cost * year

      data.push({
        year: `Year ${year}`,
        conservative: Math.round(getCumulativeBenefit(conservative) - cumulativeCost(conservative)),
        realistic: Math.round(getCumulativeBenefit(realistic) - cumulativeCost(realistic)),
        optimistic: Math.round(getCumulativeBenefit(optimistic) - cumulativeCost(optimistic)),
      })
    }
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
      return (
        <div className="graph-tooltip">
          <p className="tooltip-label">{label}</p>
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
        <span>ROI Over Contract Term ({contractYears} Years)</span>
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
                  tick={{ fill: '#666' }}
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
                  dot={{ fill: '#6b7280', r: 4 }}
                  activeDot={{ r: 6 }}
                />
                <Line
                  type="monotone"
                  dataKey="realistic"
                  name="Realistic"
                  stroke="#2563eb"
                  strokeWidth={3}
                  dot={{ fill: '#2563eb', r: 5 }}
                  activeDot={{ r: 7 }}
                />
                <Line
                  type="monotone"
                  dataKey="optimistic"
                  name="Optimistic"
                  stroke="#059669"
                  strokeWidth={2}
                  dot={{ fill: '#059669', r: 4 }}
                  activeDot={{ r: 6 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
          <p className="graph-note">
            Cumulative net benefit over {contractYears}-year contract.
            Year 1 shows full improvement; subsequent years assume {benefitRetentionPct}% benefit retention.
          </p>
        </div>
      )}
    </div>
  )
}

export default ROIGraph
