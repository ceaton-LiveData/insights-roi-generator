import { useMemo } from 'react'
import liveDataLogo from '../assets/LiveData-logo.png'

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

// Build dynamic tier prices from API pricing
function buildTierPrices(pricing) {
  const insightsPrice = pricing?.insights_per_or || 7500
  const orDashboardPrice = pricing?.or_dashboard_per_or || 4500
  const dayOfBoardsPrice = pricing?.day_of_boards_per_or || 3000

  return {
    insights_only: `$${insightsPrice.toLocaleString()}/OR/year`,
    with_or_dashboard: `$${(insightsPrice + orDashboardPrice).toLocaleString()}/OR/year`,
    with_day_of_boards: `$${(insightsPrice + orDashboardPrice + dayOfBoardsPrice).toLocaleString()}/OR/year`,
  }
}

const BENEFIT_LABELS = {
  unlocked_capacity_revenue: 'Unlocked Capacity',
  cancellation_protection: 'Cancellation Protection',
  overtime_savings: 'Overtime Savings',
  reporting_cost_savings: 'Reporting Savings',
  data_accuracy: 'Data Accuracy',
  surgical_safety: 'Surgical Safety',
}

const OBJECTION_LABELS = {
  ehr_reports: 'How is this different from our EHR reports?',
  timeline: 'How long until we see results?',
  surgeon_engagement: "What if our surgeons don't engage?",
  numbers_seem_high: 'These ROI numbers seem optimistic',
}

// Helper to render inline markdown (bold text) for print
function renderInlineMarkdown(text) {
  if (!text) return text
  const parts = []
  let remaining = text
  let partKey = 0

  while (remaining.length > 0) {
    const boldMatch = remaining.match(/\*\*(.+?)\*\*/)
    if (boldMatch) {
      const beforeBold = remaining.substring(0, boldMatch.index)
      if (beforeBold) {
        parts.push(<span key={partKey++}>{beforeBold}</span>)
      }
      parts.push(<strong key={partKey++}>{boldMatch[1]}</strong>)
      remaining = remaining.substring(boldMatch.index + boldMatch[0].length)
    } else {
      parts.push(<span key={partKey++}>{remaining}</span>)
      break
    }
  }
  return parts.length > 0 ? parts : text
}

// Simple markdown renderer for pitch content in export
function renderPitchMarkdown(text) {
  if (!text) return null

  const lines = text.split('\n')
  const elements = []
  let currentList = []
  let keyIndex = 0

  const flushList = () => {
    if (currentList.length > 0) {
      elements.push(
        <ul key={`list-${keyIndex++}`} className="export-pitch-list">
          {currentList.map((item, i) => (
            <li key={i}>{renderInlineMarkdown(item)}</li>
          ))}
        </ul>
      )
      currentList = []
    }
  }

  for (const line of lines) {
    const trimmed = line.trim()

    if (!trimmed) {
      flushList()
      continue
    }

    // Headers
    if (trimmed.startsWith('# ') && !trimmed.startsWith('## ')) {
      flushList()
      elements.push(
        <h3 key={`h3-${keyIndex++}`} className="export-pitch-header">
          {trimmed.substring(2)}
        </h3>
      )
      continue
    }

    if (trimmed.startsWith('## ')) {
      flushList()
      elements.push(
        <h4 key={`h4-${keyIndex++}`} className="export-pitch-subheader">
          {trimmed.substring(3)}
        </h4>
      )
      continue
    }

    // Bullet points
    if (trimmed.startsWith('- ') || trimmed.startsWith('* ') || trimmed.startsWith('• ')) {
      currentList.push(trimmed.substring(2))
      continue
    }

    // Numbered list
    if (/^\d+\.\s/.test(trimmed)) {
      currentList.push(trimmed.replace(/^\d+\.\s/, ''))
      continue
    }

    // Regular paragraph
    flushList()
    elements.push(
      <p key={`p-${keyIndex++}`} className="export-pitch-paragraph">
        {renderInlineMarkdown(trimmed)}
      </p>
    )
  }

  flushList()
  return elements
}

function ExportView({ inputs, results, analysis, pitch, highlightedTier, exportFormat = 'full', onClose }) {
  // Build dynamic tier prices from API results
  const pricing = results?.tiered_results?.pricing
  const TIER_PRICES = useMemo(() => buildTierPrices(pricing), [pricing])

  if (!results) return null

  const formatCurrency = (value) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    }).format(value)
  }

  const formatCurrencyShort = (value) => {
    if (Math.abs(value) >= 1000000) {
      return `$${(value / 1000000).toFixed(1)}M`
    }
    if (Math.abs(value) >= 1000) {
      return `$${(value / 1000).toFixed(0)}K`
    }
    return `$${value}`
  }

  const formatPercent = (value) => `${value}%`

  // Get tiered data for all scenarios
  const realisticTiers = results.tiered_results?.scenarios?.realistic?.tiers
  const conservativeTiers = results.tiered_results?.scenarios?.conservative?.tiers
  const highlightedData = realisticTiers?.[highlightedTier]
  const conservativeData = conservativeTiers?.[highlightedTier]

  // Get scenario data for the highlighted tier
  const realisticScenario = results.scenarios?.realistic
  const conservativeScenario = results.scenarios?.conservative

  const handlePrint = () => {
    window.print()
  }

  // Board Summary - 1 page executive view
  if (exportFormat === 'board') {
    // Get top 3 value drivers from the breakdown
    const breakdown = highlightedData?.breakdown || {}
    const valueDrivers = Object.entries(breakdown)
      .filter(([_, value]) => value > 0)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 3)
      .map(([key, value]) => ({
        key,
        value,
        label: BENEFIT_LABELS[key] || key,
      }))

    // Calculate max value for bar scaling
    const maxDriverValue = Math.max(...valueDrivers.map(d => d.value), 1)

    // Get actual assumptions from scenario data
    const realisticAssumptions = realisticScenario?.assumptions || {}
    const blockImprovementPp = realisticAssumptions.block_utilization_improvement_pp_applied || 4
    const cancellationReductionPct = realisticAssumptions.cancellation_rate_reduction_pct_applied || 25
    const timelineMonths = realisticAssumptions.timeline_months || 9

    // Current facility metrics for context
    const currentBlockUtil = inputs.block_utilization_pct || 55
    const currentCancellation = inputs.cancellation_rate_pct || 8

    return (
      <div className="export-view board-summary-v2">
        {/* Print controls */}
        <div className="export-controls no-print">
          <button className="btn-back" onClick={onClose}>
            &larr; Back to Calculator
          </button>
          <button className="btn-print" onClick={handlePrint}>
            Print / Save PDF
          </button>
        </div>

        {/* Header with branding */}
        <header className="bs-header">
          <div className="bs-brand">
            <img src={liveDataLogo} alt="LiveData" className="bs-logo-img" />
            <h1 className="bs-title">Operational Impact Projection</h1>
          </div>
          <div className="bs-header-right">
            <div className="bs-facility-badge">
              {inputs.or_count} ORs • {inputs.annual_cases?.toLocaleString()} cases/year
            </div>
            <div className="bs-date">
              {new Date().toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric' })}
            </div>
          </div>
        </header>

        {/* Hero Section - ROI Front and Center */}
        <section className="bs-hero">
          <div className="bs-hero-main">
            <div className="bs-roi-display">
              <span className="bs-roi-value">{(highlightedData?.roi_percent || 0).toFixed(0)}%</span>
              <span className="bs-roi-label">Year 1 ROI</span>
            </div>
            <div className="bs-hero-stats">
              <div className="bs-stat">
                <span className="bs-stat-value">{formatCurrencyShort(highlightedData?.net_benefit || 0)}</span>
                <span className="bs-stat-label">Net Benefit Year 1</span>
              </div>
              <div className="bs-stat">
                <span className="bs-stat-value">{(highlightedData?.payback_months || 0).toFixed(1)} mo</span>
                <span className="bs-stat-label">Payback Period</span>
              </div>
              <div className="bs-stat primary">
                <span className="bs-stat-value">{formatCurrencyShort(highlightedData?.lifetime_net_benefit || 0)}</span>
                <span className="bs-stat-label">{inputs.contract_length_years}-Year Net Value</span>
              </div>
            </div>
          </div>
          <div className="bs-hero-context">
            <div className="bs-range-indicator">
              <span className="bs-range-label">Expected Range:</span>
              <div className="bs-range-bar">
                <div className="bs-range-fill" style={{
                  '--conservative-pct': `${Math.min((conservativeData?.roi_percent || 0) / (highlightedData?.roi_percent || 1) * 100, 100)}%`
                }}>
                  <span className="bs-range-conservative">{(conservativeData?.roi_percent || 0).toFixed(0)}%</span>
                  <span className="bs-range-realistic">{(highlightedData?.roi_percent || 0).toFixed(0)}%</span>
                </div>
              </div>
              <span className="bs-range-note">Conservative to Realistic</span>
            </div>
          </div>
        </section>

        {/* Two Column Layout: Financials + Value Drivers */}
        <section className="bs-main-content">
          {/* Left: Financial Summary */}
          <div className="bs-financials">
            <h2>Investment Summary</h2>
            <table className="bs-table">
              <thead>
                <tr>
                  <th></th>
                  <th>Conservative</th>
                  <th>Realistic</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>Annual Benefit</td>
                  <td>{formatCurrencyShort(conservativeData?.annual_benefit || 0)}</td>
                  <td className="highlight">{formatCurrencyShort(highlightedData?.annual_benefit || 0)}</td>
                </tr>
                <tr>
                  <td>Annual Investment</td>
                  <td>{formatCurrencyShort(conservativeData?.annual_cost || 0)}</td>
                  <td>{formatCurrencyShort(highlightedData?.annual_cost || 0)}</td>
                </tr>
                <tr className="total-row">
                  <td>Net Benefit</td>
                  <td>{formatCurrencyShort(conservativeData?.net_benefit || 0)}</td>
                  <td className="highlight">{formatCurrencyShort(highlightedData?.net_benefit || 0)}</td>
                </tr>
                <tr>
                  <td>{inputs.contract_length_years}-Year Value</td>
                  <td>{formatCurrencyShort(conservativeData?.lifetime_net_benefit || 0)}</td>
                  <td className="highlight">{formatCurrencyShort(highlightedData?.lifetime_net_benefit || 0)}</td>
                </tr>
              </tbody>
            </table>
            <div className="bs-tier-badge">
              {TIER_LABELS[highlightedTier]}
            </div>
          </div>

          {/* Right: Value Drivers with Bars */}
          <div className="bs-drivers">
            <h2>Where Value Comes From</h2>
            <div className="bs-driver-list">
              {valueDrivers.map((driver, index) => (
                <div key={driver.key} className="bs-driver-item">
                  <div className="bs-driver-header">
                    <span className="bs-driver-name">{driver.label}</span>
                    <span className="bs-driver-amount">{formatCurrencyShort(driver.value)}/yr</span>
                  </div>
                  <div className="bs-driver-bar-container">
                    <div
                      className="bs-driver-bar"
                      style={{ '--bar-width': `${(driver.value / maxDriverValue) * 100}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Assumptions Row */}
        <section className="bs-assumptions">
          <div className="bs-assumption-item">
            <span className="bs-assumption-label">Block Utilization</span>
            <span className="bs-assumption-change">{currentBlockUtil}% → {Math.min(currentBlockUtil + blockImprovementPp, 85)}%</span>
          </div>
          <div className="bs-assumption-divider" />
          <div className="bs-assumption-item">
            <span className="bs-assumption-label">Cancellation Rate</span>
            <span className="bs-assumption-change">{currentCancellation}% → {(currentCancellation * (1 - cancellationReductionPct / 100)).toFixed(1)}%</span>
          </div>
          <div className="bs-assumption-divider" />
          <div className="bs-assumption-item">
            <span className="bs-assumption-label">Time to Value</span>
            <span className="bs-assumption-change">{timelineMonths} months</span>
          </div>
          <div className="bs-assumption-divider" />
          <div className="bs-assumption-item">
            <span className="bs-assumption-label">Contract Term</span>
            <span className="bs-assumption-change">{inputs.contract_length_years} years</span>
          </div>
        </section>

        {/* Footer */}
        <footer className="bs-footer">
          <p className="bs-disclaimer">
            Based on peer-reviewed benchmarks (JAMA Surgery, OR Benchmark Collaborative). Results vary by implementation.
          </p>
        </footer>
      </div>
    )
  }

  // Full Report - existing view
  return (
    <div className="export-view">
      {/* Print controls - hidden in print */}
      <div className="export-controls no-print">
        <button className="btn-back" onClick={onClose}>
          &larr; Back to Calculator
        </button>
        <button className="btn-print" onClick={handlePrint}>
          Print / Save PDF
        </button>
      </div>

      {/* Header */}
      <header className="export-header">
        <div className="export-header-brand">
          <img src={liveDataLogo} alt="LiveData" className="export-header-logo" />
          <div className="export-header-text">
            <h1>Operational Impact Projection</h1>
            <p className="export-date">Generated: {new Date().toLocaleDateString()}</p>
          </div>
        </div>
      </header>

      {/* Facility Overview */}
      <section className="export-section">
        <h2>Facility Overview</h2>
        <div className="export-facility-grid">
          <div className="facility-stat">
            <span className="facility-value">{inputs.or_count}</span>
            <span className="facility-label">Operating Rooms</span>
          </div>
          <div className="facility-stat">
            <span className="facility-value">{inputs.annual_cases?.toLocaleString()}</span>
            <span className="facility-label">Annual Cases</span>
          </div>
          <div className="facility-stat">
            <span className="facility-value">{inputs.block_utilization_pct}%</span>
            <span className="facility-label">Block Utilization</span>
          </div>
          <div className="facility-stat">
            <span className="facility-value">{inputs.fcots_pct}%</span>
            <span className="facility-label">FCOTS</span>
          </div>
          <div className="facility-stat">
            <span className="facility-value">{inputs.median_turnover_minutes} min</span>
            <span className="facility-label">Median Turnover</span>
          </div>
          <div className="facility-stat">
            <span className="facility-value">{inputs.cancellation_rate_pct}%</span>
            <span className="facility-label">Cancellation Rate</span>
          </div>
        </div>
      </section>

      {/* Selected Tier Hero */}
      {highlightedData && (
        <section className="export-section export-hero-section">
          <h2>Recommended Solution: {TIER_LABELS[highlightedTier]}</h2>
          <div
            className="export-hero-card"
            style={{ borderColor: TIER_COLORS[highlightedTier] }}
          >
            <div className="export-hero-price">
              {TIER_PRICES[highlightedTier]}
            </div>
            <div className="export-hero-metrics">
              <div className="hero-metric">
                <span className="hero-value">{formatCurrency(highlightedData.annual_benefit)}</span>
                <span className="hero-label">Annual Benefit</span>
              </div>
              <div className="hero-metric">
                <span className="hero-value">{formatCurrency(highlightedData.net_benefit)}</span>
                <span className="hero-label">Net Benefit (Year 1)</span>
              </div>
              <div className="hero-metric primary">
                <span className="hero-value">{highlightedData.roi_percent.toFixed(0)}%</span>
                <span className="hero-label">ROI</span>
              </div>
              <div className="hero-metric">
                <span className="hero-value">{highlightedData.payback_months.toFixed(1)} mo</span>
                <span className="hero-label">Payback</span>
              </div>
            </div>
            <div className="export-hero-lifetime">
              <span className="lifetime-label">{inputs.contract_length_years}-Year Contract Value:</span>
              <span className="lifetime-value">{formatCurrency(highlightedData.lifetime_net_benefit)}</span>
            </div>
          </div>
        </section>
      )}

      {/* Tier Comparison Table */}
      {realisticTiers && (
        <section className="export-section">
          <h2>{highlightedTier === 'insights_only' ? 'Product Tier' : 'Product Tier Comparison'}</h2>
          <table className="export-comparison-table">
            <thead>
              <tr>
                <th>Metric</th>
                {(highlightedTier === 'insights_only'
                  ? ['insights_only']
                  : ['insights_only', 'with_or_dashboard', 'with_day_of_boards']
                ).map((tierKey) => (
                  <th
                    key={tierKey}
                    className={tierKey === highlightedTier ? 'highlighted-column' : ''}
                    style={tierKey === highlightedTier ? { backgroundColor: `${TIER_COLORS[tierKey]}20` } : {}}
                  >
                    {TIER_LABELS[tierKey]}
                    {tierKey === highlightedTier && highlightedTier !== 'insights_only' && <span className="selected-badge">Selected</span>}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              <tr>
                <td>Annual Investment</td>
                {(highlightedTier === 'insights_only'
                  ? ['insights_only']
                  : ['insights_only', 'with_or_dashboard', 'with_day_of_boards']
                ).map((tierKey) => (
                  <td
                    key={tierKey}
                    className={tierKey === highlightedTier ? 'highlighted-column' : ''}
                  >
                    {formatCurrency(realisticTiers[tierKey]?.annual_cost || 0)}
                  </td>
                ))}
              </tr>
              <tr>
                <td>Annual Benefit</td>
                {(highlightedTier === 'insights_only'
                  ? ['insights_only']
                  : ['insights_only', 'with_or_dashboard', 'with_day_of_boards']
                ).map((tierKey) => (
                  <td
                    key={tierKey}
                    className={`positive ${tierKey === highlightedTier ? 'highlighted-column' : ''}`}
                  >
                    {formatCurrency(realisticTiers[tierKey]?.annual_benefit || 0)}
                  </td>
                ))}
              </tr>
              <tr className="highlight-row">
                <td>Net Benefit (Year 1)</td>
                {(highlightedTier === 'insights_only'
                  ? ['insights_only']
                  : ['insights_only', 'with_or_dashboard', 'with_day_of_boards']
                ).map((tierKey) => {
                  const value = realisticTiers[tierKey]?.net_benefit || 0
                  return (
                    <td
                      key={tierKey}
                      className={`${value >= 0 ? 'positive' : 'negative'} ${tierKey === highlightedTier ? 'highlighted-column' : ''}`}
                    >
                      {formatCurrency(value)}
                    </td>
                  )
                })}
              </tr>
              <tr>
                <td>ROI</td>
                {(highlightedTier === 'insights_only'
                  ? ['insights_only']
                  : ['insights_only', 'with_or_dashboard', 'with_day_of_boards']
                ).map((tierKey) => (
                  <td
                    key={tierKey}
                    className={`positive ${tierKey === highlightedTier ? 'highlighted-column' : ''}`}
                  >
                    {(realisticTiers[tierKey]?.roi_percent || 0).toFixed(0)}%
                  </td>
                ))}
              </tr>
              <tr>
                <td>Payback Period</td>
                {(highlightedTier === 'insights_only'
                  ? ['insights_only']
                  : ['insights_only', 'with_or_dashboard', 'with_day_of_boards']
                ).map((tierKey) => (
                  <td
                    key={tierKey}
                    className={tierKey === highlightedTier ? 'highlighted-column' : ''}
                  >
                    {(realisticTiers[tierKey]?.payback_months || 0).toFixed(1)} mo
                  </td>
                ))}
              </tr>
              <tr className="highlight-row">
                <td>Lifetime Net Value ({inputs.contract_length_years} yr)</td>
                {(highlightedTier === 'insights_only'
                  ? ['insights_only']
                  : ['insights_only', 'with_or_dashboard', 'with_day_of_boards']
                ).map((tierKey) => {
                  const value = realisticTiers[tierKey]?.lifetime_net_benefit || 0
                  return (
                    <td
                      key={tierKey}
                      className={`${value >= 0 ? 'positive' : 'negative'} ${tierKey === highlightedTier ? 'highlighted-column' : ''}`}
                    >
                      {formatCurrency(value)}
                    </td>
                  )
                })}
              </tr>
            </tbody>
          </table>
        </section>
      )}

      {/* Benefit Breakdown Table - Shows only selected tier */}
      {realisticTiers && highlightedData && (
        <section className="export-section">
          <h2>Annual Benefit by Category ({TIER_LABELS[highlightedTier]})</h2>
          <table className="export-comparison-table export-single-tier">
            <thead>
              <tr>
                <th>Value Category</th>
                <th
                  className="highlighted-column"
                  style={{ backgroundColor: `${TIER_COLORS[highlightedTier]}20` }}
                >
                  Annual Value
                </th>
              </tr>
            </thead>
            <tbody>
              {Object.entries(BENEFIT_LABELS).map(([key, label]) => {
                const value = highlightedData?.breakdown?.[key] || 0
                // Only show rows with non-zero values
                if (value === 0) return null
                return (
                  <tr key={key}>
                    <td>{label}</td>
                    <td className="positive highlighted-column">
                      {formatCurrency(value)}
                    </td>
                  </tr>
                )
              })}
              <tr className="total-row">
                <td><strong>Total Annual Benefit</strong></td>
                <td className="positive highlighted-column">
                  <strong>{formatCurrency(highlightedData?.annual_benefit || 0)}</strong>
                </td>
              </tr>
            </tbody>
          </table>
        </section>
      )}

      {/* Industry Benchmarks & Assumptions Section */}
      <section className="export-section export-benchmarks-section">
        <h2>Industry Benchmarks & ROI Assumptions</h2>
        <div className="export-benchmarks-grid">
          <div className="benchmark-card">
            <h3>Your Facility vs. Industry Targets</h3>
            <table className="benchmark-table">
              <thead>
                <tr>
                  <th>Metric</th>
                  <th>Your Facility</th>
                  <th>Industry Target</th>
                  <th>Gap</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>Block Utilization</td>
                  <td>{inputs.block_utilization_pct}%</td>
                  <td>75-85%</td>
                  <td className={inputs.block_utilization_pct < 75 ? 'gap-opportunity' : 'gap-good'}>
                    {inputs.block_utilization_pct < 75 ? `${75 - inputs.block_utilization_pct}pp opportunity` : 'At/above target'}
                  </td>
                </tr>
                <tr>
                  <td>First Case On-Time Start</td>
                  <td>{inputs.fcots_pct}%</td>
                  <td>90%</td>
                  <td className={inputs.fcots_pct < 90 ? 'gap-opportunity' : 'gap-good'}>
                    {inputs.fcots_pct < 90 ? `${90 - inputs.fcots_pct}pp opportunity` : 'At/above target'}
                  </td>
                </tr>
                <tr>
                  <td>Median Turnover Time</td>
                  <td>{inputs.median_turnover_minutes} min</td>
                  <td>25 min</td>
                  <td className={inputs.median_turnover_minutes > 25 ? 'gap-opportunity' : 'gap-good'}>
                    {inputs.median_turnover_minutes > 25 ? `${inputs.median_turnover_minutes - 25} min opportunity` : 'At/below target'}
                  </td>
                </tr>
                <tr>
                  <td>Cancellation Rate</td>
                  <td>{inputs.cancellation_rate_pct}%</td>
                  <td>5%</td>
                  <td className={inputs.cancellation_rate_pct > 5 ? 'gap-opportunity' : 'gap-good'}>
                    {inputs.cancellation_rate_pct > 5 ? `${(inputs.cancellation_rate_pct - 5).toFixed(1)}pp opportunity` : 'At/below target'}
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
          <div className="benchmark-card">
            <h3>Realistic Scenario Assumptions</h3>
            <table className="benchmark-table assumptions-table">
              <thead>
                <tr>
                  <th>Improvement Area</th>
                  <th>Assumption</th>
                  <th>Your Impact</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>Block Utilization</td>
                  <td>+{realisticScenario?.assumptions?.block_utilization_improvement_pp_applied?.toFixed(1) || 4} pp</td>
                  <td className="your-impact-value">
                    {formatCurrency(highlightedData?.breakdown?.unlocked_capacity_revenue || 0)}
                  </td>
                </tr>
                <tr>
                  <td>Cancellation Reduction</td>
                  <td>{realisticScenario?.assumptions?.cancellation_rate_reduction_pct_applied?.toFixed(0) || 25}% of rate</td>
                  <td className="your-impact-value">
                    {formatCurrency(highlightedData?.breakdown?.cancellation_protection || 0)}
                  </td>
                </tr>
                <tr>
                  <td>FCOTS / Turnover</td>
                  <td>+{realisticScenario?.assumptions?.fcots_improvement_pp_applied?.toFixed(1) || 2} pp / -{realisticScenario?.assumptions?.turnover_reduction_min_applied?.toFixed(1) || 2} min</td>
                  <td className="your-impact-value">
                    {formatCurrency(highlightedData?.breakdown?.overtime_savings || 0)}
                  </td>
                </tr>
                <tr>
                  <td>Reporting Efficiency</td>
                  <td>—</td>
                  <td className="your-impact-value">
                    {formatCurrency(highlightedData?.breakdown?.reporting_cost_savings || 0)}
                  </td>
                </tr>
                <tr>
                  <td>Time to Full Value</td>
                  <td>{realisticScenario?.assumptions?.timeline_months || 9} months</td>
                  <td className="your-impact-value">—</td>
                </tr>
              </tbody>
            </table>
            <p className="pp-footnote">* pp = percentage points (absolute change in percentage)</p>
          </div>
        </div>
        <div className="benchmark-sources-detailed">
          <h4>Benchmark Sources</h4>
          <div className="sources-grid">
            <div className="source-category">
              <span className="source-metric">OR Cost ($36-62/min):</span>
              <a href="https://jamanetwork.com/journals/jamasurgery/fullarticle/2673385" target="_blank" rel="noopener noreferrer">JAMA Surgery 2018</a>,{' '}
              <a href="https://jorthobusiness.org/index.php/jorthobusiness/article/view/23" target="_blank" rel="noopener noreferrer">J Ortho Business 2022</a>
            </div>
            <div className="source-category">
              <span className="source-metric">Block Utilization (75-80%):</span>
              <a href="https://www.surgicaldirections.com/insights/whitepaper/2017/10/03/whats-the-capacity-of-my-or-how-can-i-maximize-block-utilization/" target="_blank" rel="noopener noreferrer">Surgical Directions</a>,{' '}
              <a href="https://www.impact-advisors.com/article/surgical-block-utilization/" target="_blank" rel="noopener noreferrer">Impact Advisors 2025</a>
            </div>
            <div className="source-category">
              <span className="source-metric">FCOTS (90%):</span>
              <a href="https://www.plantemoran.com/explore-our-thinking/insight/2023/01/first-case-ontime-a-proven-strategy-to-improve-your-or-efficiency" target="_blank" rel="noopener noreferrer">Plante Moran 2023</a>,{' '}
              <a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC9448658/" target="_blank" rel="noopener noreferrer">OR Benchmark Collaborative</a>
            </div>
            <div className="source-category">
              <span className="source-metric">Turnover (20-25 min):</span>
              <a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC5256645/" target="_blank" rel="noopener noreferrer">31-Hospital Study 2016</a>,{' '}
              <a href="https://www.plantemoran.com/explore-our-thinking/insight/2019/10/have-you-compared-your-operating-room-performance-to-industry-benchmarks" target="_blank" rel="noopener noreferrer">Plante Moran 2019</a>
            </div>
            <div className="source-category">
              <span className="source-metric">Cancellation (&lt;5%):</span>
              <a href="https://www.iise.org/SHS/Details.aspx?id=18724" target="_blank" rel="noopener noreferrer">IISE Six Sigma 2022</a>,{' '}
              <a href="https://enhancehc.com/wp-content/uploads/2018/12/OR-Efficiency-and-Throughput-Presentation.pdf" target="_blank" rel="noopener noreferrer">Macario/Anesthesiology</a>
            </div>
            <div className="source-category">
              <span className="source-metric">Revenue/Case ($2K-6K):</span>
              <a href="https://www.hstpathways.com/resources/surgery-center-industry-report/" target="_blank" rel="noopener noreferrer">HST Pathways 2024</a>,{' '}
              <a href="https://www.beckersasc.com/asc-transactions-and-valuation-issues/which-asc-specialty-has-the-highest-case-revenue/" target="_blank" rel="noopener noreferrer">Becker's ASC 2025</a>
            </div>
          </div>
        </div>
      </section>

      {/* How LiveData Delivers Value Section */}
      <section className="export-section export-livedata-section">
        <h2>How LiveData Delivers Value</h2>
        <p className="livedata-intro">
          LiveData Insights provides the visibility, scorecards, and governance tools your OR leadership
          team needs to drive measurable improvements. Here's how each capability contributes to ROI:
        </p>
        <div className="livedata-capabilities-grid">
          <div className="capability-card">
            <div className="capability-header">
              <span className="capability-icon">📊</span>
              <h3>Block Utilization Scorecards</h3>
            </div>
            <p className="capability-impact">Primary driver of unlocked capacity value</p>
            <ul className="capability-features">
              <li><strong>Surgeon-level performance tracking</strong> enables data-driven governance conversations about block allocation</li>
              <li><strong>Release/reallocation patterns</strong> identify which blocks are consistently underutilized</li>
              <li><strong>Service line dashboards</strong> support fair, transparent block management decisions</li>
            </ul>
            <p className="capability-outcome">
              Outcome: Underperforming blocks are reallocated or released, opening time for surgeons with demand
            </p>
          </div>

          <div className="capability-card">
            <div className="capability-header">
              <span className="capability-icon">🚫</span>
              <h3>Cancellation Root Cause Analysis</h3>
            </div>
            <p className="capability-impact">Protects revenue from preventable cancellations</p>
            <ul className="capability-features">
              <li><strong>Cancellation reason tracking</strong> identifies patterns (patient no-shows, medical clearance, scheduling conflicts)</li>
              <li><strong>Day-of vs. advance cancellation trends</strong> reveal where process changes will have impact</li>
              <li><strong>Service line and surgeon patterns</strong> enable targeted interventions</li>
            </ul>
            <p className="capability-outcome">
              Outcome: Preventable cancellations decrease through better pre-op processes and scheduling practices
            </p>
          </div>

          <div className="capability-card">
            <div className="capability-header">
              <span className="capability-icon">⏱️</span>
              <h3>First Case & Turnover Analytics</h3>
            </div>
            <p className="capability-impact">Reduces overtime and captures more prime time</p>
            <ul className="capability-features">
              <li><strong>FCOTS tracking by surgeon, service, and day</strong> identifies systematic delays</li>
              <li><strong>Turnover time benchmarking</strong> shows variation between rooms, teams, and case types</li>
              <li><strong>Root cause visibility</strong> distinguishes equipment, staffing, and process issues</li>
            </ul>
            <p className="capability-outcome">
              Outcome: Reduced delays mean more cases in prime time, less overtime, and better staff satisfaction
            </p>
          </div>

          <div className="capability-card">
            <div className="capability-header">
              <span className="capability-icon">📈</span>
              <h3>Automated Reporting & Analytics</h3>
            </div>
            <p className="capability-impact">Eliminates manual report generation</p>
            <ul className="capability-features">
              <li><strong>Auto-generated scorecards</strong> replace hours of manual Excel/EHR report building</li>
              <li><strong>Scheduled distribution</strong> ensures stakeholders get timely data</li>
              <li><strong>Consistent methodology</strong> ends debates about how metrics are calculated</li>
            </ul>
            <p className="capability-outcome">
              Outcome: OR leadership spends time on improvement initiatives, not report generation
            </p>
          </div>
        </div>

        {/* Additional Product Capabilities - show for higher tiers */}
        {(highlightedTier === 'with_or_dashboard' || highlightedTier === 'with_day_of_boards') && (
          <>
            <div className="livedata-tier-divider">
              <span>Additional Capabilities in Your Selected Tier</span>
            </div>
            <div className="livedata-capabilities-grid">
              <div className="capability-card tier-addon or-dashboard">
                <div className="capability-header">
                  <span className="capability-icon">🖥️</span>
                  <h3>OR-Dashboard: In-Room Displays</h3>
                </div>
                <p className="capability-impact">Real-time surgical safety & compliance</p>
                <ul className="capability-features">
                  <li><strong>Wall-mounted OR displays</strong> show real-time case status, team roles, and procedure details</li>
                  <li><strong>Active Time Out integration</strong> ensures surgical safety checklist compliance with documentation</li>
                  <li><strong>Nurse clicker workflow</strong> captures milestones directly into EHR without manual data entry</li>
                </ul>
                <p className="capability-outcome">
                  Outcome: Improved safety compliance, reduced documentation burden, and accurate case timing data
                </p>
              </div>

              {highlightedTier === 'with_day_of_boards' && (
                <div className="capability-card tier-addon day-of-boards">
                  <div className="capability-header">
                    <span className="capability-icon">📋</span>
                    <h3>Day-of Boards: Perioperative Coordination</h3>
                  </div>
                  <p className="capability-impact">Proactive patient flow management</p>
                  <ul className="capability-features">
                    <li><strong>PreOp Board</strong> tracks patient readiness, missing labs, and prep status in real-time</li>
                    <li><strong>OR-Schedule Board</strong> shows live schedule with predictive end times and delay alerts</li>
                    <li><strong>Family Waiting Board</strong> provides HIPAA-compliant status updates for waiting families</li>
                    <li><strong>PACU visibility</strong> enables proactive discharge planning and bed management</li>
                  </ul>
                  <p className="capability-outcome">
                    Outcome: Staff sees problems before they cascade, preventing delays and improving patient experience
                  </p>
                </div>
              )}
            </div>
          </>
        )}
      </section>

      {/* AI Analysis Section - only if analysis was run */}
      {analysis && (analysis.narrative || (analysis.talking_points && analysis.talking_points.length > 0)) && (
        <section className="export-section export-analysis-section">
          <h2>AI Analysis</h2>

          {analysis.narrative && (
            <div className="export-analysis-card">
              <h3>Executive Summary</h3>
              <p className="export-narrative">{renderInlineMarkdown(analysis.narrative)}</p>
            </div>
          )}

          {analysis.talking_points && analysis.talking_points.length > 0 && (
            <div className="export-analysis-card">
              <h3>Key Talking Points</h3>
              <ul className="export-talking-points">
                {analysis.talking_points.map((point, index) => (
                  <li key={index}>{renderInlineMarkdown(point)}</li>
                ))}
              </ul>
            </div>
          )}

          {analysis.objection_responses && Object.keys(analysis.objection_responses).length > 0 && (
            <div className="export-analysis-card">
              <h3>Objection Handling</h3>
              <div className="export-objections">
                {Object.entries(analysis.objection_responses).map(([key, response]) => (
                  <div key={key} className="export-objection-item">
                    <h4>{OBJECTION_LABELS[key] || key}</h4>
                    <p>{renderInlineMarkdown(response)}</p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </section>
      )}

      {/* Pitch Section - only if pitch was generated */}
      {pitch && pitch.content && (
        <section className="export-section export-pitch-section">
          <h2>
            Meeting Prep: {pitch.audienceTitle || 'Sales Pitch'}
            {pitch.tierLabel && pitch.tier !== 'insights_only' && (
              <span className="export-pitch-tier"> ({pitch.tierLabel})</span>
            )}
          </h2>
          {pitch.focusAreaLabels && pitch.focusAreaLabels.length > 0 && (
            <p className="export-pitch-focus">Focus: {pitch.focusAreaLabels.join(', ')}</p>
          )}
          <div className="export-pitch-content">
            {renderPitchMarkdown(pitch.content)}
          </div>
        </section>
      )}

      {/* Footer */}
      <footer className="export-footer">
        <p className="export-disclaimer">
          ROI projections are based on industry benchmarks and facility-specific inputs.
          Actual results may vary based on implementation and adoption.
        </p>
        <p className="export-copyright">&copy; {new Date().getFullYear()} LiveData. All rights reserved.</p>
      </footer>
    </div>
  )
}

export default ExportView
