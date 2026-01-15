import { useState, useMemo } from 'react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip as RechartsTooltip, ResponsiveContainer, Cell } from 'recharts'
import Tooltip from './Tooltip'
import { TOOLTIPS } from '../data/tooltips'

// Industry benchmarks for warning messages
const BENCHMARKS = {
  blockUtilCeiling: 85,        // % - max realistic block utilization
  cancellationFloor: 2,        // % - best-in-class cancellation rate
  fcotsCeiling: 90,            // % - best-in-class FCOTS
  turnoverFloor: 25,           // min - best-in-class turnover time
}

// Default improvement assumptions (cancellation is set dynamically based on inputs)
const DEFAULT_IMPROVEMENTS = {
  blockUtilImprovement: 4,     // pp
  cancellationRateTarget: null, // Set dynamically from inputs - 30% reduction as default
  fcotsImprovement: 5,         // pp
  turnoverReduction: 4,        // min
}

// Turnover -> additional cases constants
const MIN_TIME_FOR_ADDITIONAL_CASE = 60  // minutes freed per OR to potentially add a case
const TURNOVER_CASE_FILL_RATE = 0.20     // 20% of qualified slots actually get filled

// Block utilization fill rate - not all freed capacity gets filled
const BLOCK_UTIL_FILL_RATE = 0.40        // 40% of newly available hours get filled with cases

// Cancellation recovery rate - avoided cancellations don't yield full case revenue
// Accounts for: partial backfills, prep costs already incurred, schedule disruption
const CANCELLATION_RECOVERY_RATE = 0.50  // 50% of case value recovered per avoided cancellation

function ValueOpportunityExplorer({ inputs }) {
  const [isExpanded, setIsExpanded] = useState(false)

  // Initialize with defaults, setting cancellation target based on current rate (30% reduction)
  const getDefaultImprovements = () => ({
    ...DEFAULT_IMPROVEMENTS,
    cancellationRateTarget: Math.round(inputs.cancellation_rate_pct * 0.7 * 4) / 4, // Round to nearest 0.25
  })

  const [improvements, setImprovements] = useState(getDefaultImprovements)

  // Calculate values based on inputs and improvement sliders
  const calculations = useMemo(() => {
    const {
      or_count,
      or_days_per_year,
      annual_cases,
      or_cost_per_minute,
      revenue_per_case,
      block_utilization_pct,
      fcots_pct,
      median_turnover_minutes,
      cancellation_rate_pct,
      use_contribution_margin,
      contribution_margin_pct,
    } = inputs

    const {
      blockUtilImprovement,
      cancellationRateTarget,
      fcotsImprovement,
      turnoverReduction,
    } = improvements

    // Use current rate if target is null (shouldn't happen, but fallback)
    const effectiveCancellationTarget = cancellationRateTarget ?? cancellation_rate_pct

    // Revenue per case (use contribution margin if enabled)
    const effectiveRevenuePerCase = use_contribution_margin && contribution_margin_pct
      ? revenue_per_case * (contribution_margin_pct / 100)
      : revenue_per_case

    // Derived values
    const casesPerOrPerDay = annual_cases / (or_count * or_days_per_year)
    const turnoversPerOrPerDay = Math.max(casesPerOrPerDay - 1, 0)
    const avgCaseDurationMinutes = 90 // Assume ~90 min avg case for calculations
    const hoursPerOrPerDay = 8 // Standard OR day

    // 1. CAPACITY VALUE (Block Utilization)
    // Each pp improvement = more hours available per year, but only a portion gets filled
    const currentUnusedPct = 100 - block_utilization_pct
    const ppToCapture = Math.min(blockUtilImprovement, currentUnusedPct)
    const additionalHoursPerOrPerYear = (ppToCapture / 100) * hoursPerOrPerDay * or_days_per_year
    const potentialCasesFromBlockUtil = additionalHoursPerOrPerYear / (avgCaseDurationMinutes / 60)
    const additionalCasesFromBlockUtil = potentialCasesFromBlockUtil * BLOCK_UTIL_FILL_RATE
    const capacityValueBlockUtil = additionalCasesFromBlockUtil * or_count * effectiveRevenuePerCase

    // 2. CANCELLATION SAVINGS
    // Calculate based on target rate vs current rate
    // Apply recovery rate - avoided cancellations don't yield full case revenue
    // (accounts for partial backfills, prep costs, schedule disruption)
    const currentCancellations = annual_cases * (cancellation_rate_pct / 100)
    const targetCancellations = annual_cases * (effectiveCancellationTarget / 100)
    const cancellationsAvoided = Math.max(0, currentCancellations - targetCancellations)
    const cancellationSavings = cancellationsAvoided * effectiveRevenuePerCase * CANCELLATION_RECOVERY_RATE

    // 3. OVERTIME SAVINGS (FCOTS + Turnover)
    // Match main calculator methodology: use regular OR cost, not 1.5x
    // FCOTS: Each PP of improvement saves ~2 min per OR per day (from calculator.py)
    const FCOTS_MINUTES_PER_PP = 2
    // Reality check: most time savings don't actually reduce overtime - days just end
    // earlier within scheduled block. Only a small fraction truly prevents OT.
    const OVERTIME_CAPTURE_RATE = 0.05  // 5% of time savings converts to actual OT savings

    // FCOTS minutes saved
    const fcotsMinutesSavedPerDay = or_count * fcotsImprovement * FCOTS_MINUTES_PER_PP
    const fcotsMinutesSavedPerYear = fcotsMinutesSavedPerDay * or_days_per_year
    const fcotsOvertimeSavings = fcotsMinutesSavedPerYear * or_cost_per_minute * OVERTIME_CAPTURE_RATE

    // Turnover: faster turnovers = less overtime
    const turnoverMinutesSavedPerOrPerDay = turnoversPerOrPerDay * turnoverReduction
    const turnoverMinutesSavedTotal = turnoverMinutesSavedPerOrPerDay * or_count * or_days_per_year
    const turnoverOvertimeSavings = turnoverMinutesSavedTotal * or_cost_per_minute * OVERTIME_CAPTURE_RATE

    const totalOvertimeSavings = fcotsOvertimeSavings + turnoverOvertimeSavings

    // 4. CAPACITY VALUE FROM TURNOVER (only if significant time freed)
    // Check if time saved per OR per day >= 60 min threshold
    const timeFreedPerOrPerDay = turnoverMinutesSavedPerOrPerDay
    let turnoverCapacityValue = 0
    let qualifiedOrs = 0

    if (timeFreedPerOrPerDay >= MIN_TIME_FOR_ADDITIONAL_CASE) {
      qualifiedOrs = or_count // All ORs qualify if per-OR savings meet threshold
      const potentialSlotsPerDay = qualifiedOrs
      const actualCasesPerDay = potentialSlotsPerDay * TURNOVER_CASE_FILL_RATE
      const additionalCasesPerYear = actualCasesPerDay * or_days_per_year
      turnoverCapacityValue = additionalCasesPerYear * effectiveRevenuePerCase
    }

    // Benchmark warnings
    const warnings = []
    const newBlockUtil = block_utilization_pct + blockUtilImprovement
    if (newBlockUtil > BENCHMARKS.blockUtilCeiling) {
      warnings.push({
        metric: 'blockUtil',
        message: `Target of ${newBlockUtil}% block utilization exceeds industry best-in-class (${BENCHMARKS.blockUtilCeiling}%). This level is achievable but rare.`
      })
    }

    if (effectiveCancellationTarget < BENCHMARKS.cancellationFloor) {
      warnings.push({
        metric: 'cancellation',
        message: `Target cancellation rate of ${effectiveCancellationTarget}% is below industry best-in-class (${BENCHMARKS.cancellationFloor}%). This is aspirational.`
      })
    }

    const newFcots = fcots_pct + fcotsImprovement
    if (newFcots > BENCHMARKS.fcotsCeiling) {
      warnings.push({
        metric: 'fcots',
        message: `Target FCOTS of ${newFcots}% exceeds industry best-in-class (${BENCHMARKS.fcotsCeiling}%). This level is achievable but rare.`
      })
    }

    const newTurnover = median_turnover_minutes - turnoverReduction
    if (newTurnover < BENCHMARKS.turnoverFloor) {
      warnings.push({
        metric: 'turnover',
        message: `Target turnover of ${newTurnover} min is below industry best-in-class (${BENCHMARKS.turnoverFloor} min). This level is achievable but rare.`
      })
    }

    // Total
    const totalValue = capacityValueBlockUtil + cancellationSavings + totalOvertimeSavings + turnoverCapacityValue

    // Calculate total minutes saved for display
    const totalFcotsMinutesSaved = Math.round(fcotsMinutesSavedPerYear)
    const totalTurnoverMinutesSaved = Math.round(turnoverMinutesSavedTotal)

    return {
      capacityValueBlockUtil,
      cancellationSavings,
      overtimeSavings: totalOvertimeSavings,
      turnoverCapacityValue,
      totalValue,
      warnings,
      // Additional context
      additionalCasesFromBlockUtil: Math.round(additionalCasesFromBlockUtil * or_count),
      cancellationsAvoided: Math.round(cancellationsAvoided),
      qualifiedOrs,
      timeFreedPerOrPerDay,
      totalFcotsMinutesSaved,
      totalTurnoverMinutesSaved,
      fcotsOvertimeSavings,
      turnoverOvertimeSavings,
    }
  }, [inputs, improvements])

  // Helper to format minutes as hours if large
  const formatMinutes = (mins) => {
    if (mins >= 60) {
      const hours = Math.round(mins / 60)
      return `${hours.toLocaleString()} hrs`
    }
    return `${mins} min`
  }

  // Chart data
  const chartData = [
    {
      name: 'Block Utilization',
      value: calculations.capacityValueBlockUtil,
      fill: '#3b82f6', // blue
      subtitle: `+${calculations.additionalCasesFromBlockUtil} cases/year (${Math.round(BLOCK_UTIL_FILL_RATE * 100)}% fill rate)`
    },
    {
      name: 'Cancellation Reduction',
      value: calculations.cancellationSavings,
      fill: '#10b981', // green
      subtitle: `${calculations.cancellationsAvoided} avoided × ${Math.round(CANCELLATION_RECOVERY_RATE * 100)}% recovery`
    },
    {
      name: 'Overtime Reduction',
      value: calculations.overtimeSavings,
      fill: '#f59e0b', // amber
      subtitle: `${formatMinutes(calculations.totalFcotsMinutesSaved + calculations.totalTurnoverMinutesSaved)} saved → 5% converts to OT savings`
    },
  ]

  // Only add turnover capacity if there's value
  if (calculations.turnoverCapacityValue > 0) {
    chartData.push({
      name: 'Turnover → Cases',
      value: calculations.turnoverCapacityValue,
      fill: '#8b5cf6', // purple
      subtitle: `${calculations.qualifiedOrs} ORs with 60+ min freed`
    })
  }

  const formatCurrency = (value) => {
    if (value >= 1000000) {
      return `$${(value / 1000000).toFixed(2)}M`
    }
    if (value >= 1000) {
      return `$${(value / 1000).toFixed(0)}K`
    }
    return `$${value.toFixed(0)}`
  }

  const handleSliderChange = (field, value) => {
    setImprovements(prev => ({ ...prev, [field]: parseFloat(value) }))
  }

  const getWarningForMetric = (metric) => {
    return calculations.warnings.find(w => w.metric === metric)
  }

  return (
    <div className="value-explorer">
      <button
        className="value-explorer-toggle"
        onClick={() => setIsExpanded(!isExpanded)}
      >
        <span className="value-explorer-toggle-icon">
          {isExpanded ? '▼' : '▶'}
        </span>
        <span className="value-explorer-toggle-title">
          Value Opportunity Explorer
        </span>
        <span className="value-explorer-toggle-subtitle">
          Visualize operational improvement potential
        </span>
      </button>

      {isExpanded && (
        <div className="value-explorer-content">
          <p className="value-explorer-description">
            Adjust the improvement assumptions below to see how operational changes
            could impact your facility's bottom line. This shows total opportunity
            regardless of how it's achieved.
          </p>

          <div className="value-explorer-layout">
            {/* Sliders */}
            <div className="value-explorer-sliders">
              <div className="value-slider-group">
                <label className="value-slider-label">
                  <span>Block Utilization</span>
                  <span className="value-slider-value">
                    {inputs.block_utilization_pct + improvements.blockUtilImprovement}%
                    <span className="value-slider-delta">(+{improvements.blockUtilImprovement} pp<Tooltip text={TOOLTIPS.percentage_points} />)</span>
                  </span>
                </label>
                <div className="value-slider-context">
                  Current: {inputs.block_utilization_pct}%
                </div>
                <input
                  type="range"
                  min="0"
                  max="20"
                  step="1"
                  value={improvements.blockUtilImprovement}
                  onChange={(e) => handleSliderChange('blockUtilImprovement', e.target.value)}
                  className="value-slider"
                />
                <div className="value-slider-range">
                  <span>{inputs.block_utilization_pct}%</span>
                  <span>{inputs.block_utilization_pct + 20}%</span>
                </div>
                {getWarningForMetric('blockUtil') && (
                  <div className="value-slider-warning">
                    {getWarningForMetric('blockUtil').message}
                  </div>
                )}
              </div>

              <div className="value-slider-group">
                <label className="value-slider-label">
                  <span>Cancellation Rate</span>
                  <span className="value-slider-value">
                    {improvements.cancellationRateTarget}%
                    <span className="value-slider-delta">
                      ({inputs.cancellation_rate_pct - improvements.cancellationRateTarget > 0 ? '-' : '+'}{Math.abs(inputs.cancellation_rate_pct - improvements.cancellationRateTarget).toFixed(1)} pp<Tooltip text={TOOLTIPS.percentage_points} />)
                    </span>
                  </span>
                </label>
                <div className="value-slider-context">
                  Current: {inputs.cancellation_rate_pct}%
                </div>
                <input
                  type="range"
                  min="0"
                  max={inputs.cancellation_rate_pct}
                  step="0.25"
                  value={inputs.cancellation_rate_pct - improvements.cancellationRateTarget}
                  onChange={(e) => handleSliderChange('cancellationRateTarget', inputs.cancellation_rate_pct - parseFloat(e.target.value))}
                  className="value-slider"
                />
                <div className="value-slider-range">
                  <span>{inputs.cancellation_rate_pct}%</span>
                  <span>0%</span>
                </div>
                {getWarningForMetric('cancellation') && (
                  <div className="value-slider-warning">
                    {getWarningForMetric('cancellation').message}
                  </div>
                )}
              </div>

              <div className="value-slider-group">
                <label className="value-slider-label">
                  <span>First Case On-Time Starts</span>
                  <span className="value-slider-value">
                    {Math.min(100, inputs.fcots_pct + improvements.fcotsImprovement)}%
                    <span className="value-slider-delta">(+{improvements.fcotsImprovement} pp<Tooltip text={TOOLTIPS.percentage_points} />)</span>
                  </span>
                </label>
                <div className="value-slider-context">
                  Current: {inputs.fcots_pct}%
                </div>
                <input
                  type="range"
                  min="0"
                  max="20"
                  step="1"
                  value={improvements.fcotsImprovement}
                  onChange={(e) => handleSliderChange('fcotsImprovement', e.target.value)}
                  className="value-slider"
                />
                <div className="value-slider-range">
                  <span>{inputs.fcots_pct}%</span>
                  <span>{Math.min(100, inputs.fcots_pct + 20)}%</span>
                </div>
                {getWarningForMetric('fcots') && (
                  <div className="value-slider-warning">
                    {getWarningForMetric('fcots').message}
                  </div>
                )}
              </div>

              <div className="value-slider-group">
                <label className="value-slider-label">
                  <span>Turnover Time</span>
                  <span className="value-slider-value">
                    {Math.max(0, inputs.median_turnover_minutes - improvements.turnoverReduction)} min
                    <span className="value-slider-delta">(-{improvements.turnoverReduction} min)</span>
                  </span>
                </label>
                <div className="value-slider-context">
                  Current: {inputs.median_turnover_minutes} min
                </div>
                <input
                  type="range"
                  min="0"
                  max="20"
                  step="1"
                  value={improvements.turnoverReduction}
                  onChange={(e) => handleSliderChange('turnoverReduction', e.target.value)}
                  className="value-slider"
                />
                <div className="value-slider-range">
                  <span>{inputs.median_turnover_minutes} min</span>
                  <span>{Math.max(0, inputs.median_turnover_minutes - 20)} min</span>
                </div>
                {getWarningForMetric('turnover') && (
                  <div className="value-slider-warning">
                    {getWarningForMetric('turnover').message}
                  </div>
                )}
                {calculations.timeFreedPerOrPerDay >= MIN_TIME_FOR_ADDITIONAL_CASE && (
                  <div className="value-slider-info">
                    {Math.round(calculations.timeFreedPerOrPerDay)} min freed per OR/day enables additional case opportunities
                  </div>
                )}
              </div>
            </div>

            {/* Chart */}
            <div className="value-explorer-chart">
              <div className="value-explorer-total">
                <span className="value-explorer-total-label">Total Annual Opportunity</span>
                <span className="value-explorer-total-value">{formatCurrency(calculations.totalValue)}</span>
              </div>

              <ResponsiveContainer width="100%" height={280}>
                <BarChart
                  data={chartData}
                  layout="vertical"
                  margin={{ top: 10, right: 30, left: 20, bottom: 10 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" horizontal={true} vertical={false} />
                  <XAxis
                    type="number"
                    tickFormatter={(v) => formatCurrency(v)}
                    stroke="#64748b"
                    fontSize={12}
                  />
                  <YAxis
                    type="category"
                    dataKey="name"
                    stroke="#64748b"
                    fontSize={12}
                    width={140}
                  />
                  <RechartsTooltip
                    formatter={(value) => [formatCurrency(value), 'Value']}
                    contentStyle={{
                      backgroundColor: '#fff',
                      border: '1px solid #e2e8f0',
                      borderRadius: '8px',
                    }}
                  />
                  <Bar dataKey="value" radius={[0, 4, 4, 0]}>
                    {chartData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.fill} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>

              {/* Legend with subtitles */}
              <div className="value-explorer-legend">
                {chartData.map((item, index) => (
                  <div key={index} className="value-explorer-legend-item">
                    <span
                      className="value-explorer-legend-color"
                      style={{ backgroundColor: item.fill }}
                    />
                    <span className="value-explorer-legend-text">
                      <span className="value-explorer-legend-name">{item.name}</span>
                      <span className="value-explorer-legend-value">{formatCurrency(item.value)}</span>
                      <span className="value-explorer-legend-subtitle">{item.subtitle}</span>
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default ValueOpportunityExplorer
