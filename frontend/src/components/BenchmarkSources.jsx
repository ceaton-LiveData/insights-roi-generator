import { useState } from 'react'
import { BENCHMARK_SOURCES } from '../data/tooltips'

function BenchmarkSources() {
  const [isExpanded, setIsExpanded] = useState(false)

  const benchmarkLabels = {
    or_cost_per_minute: 'OR Cost per Minute',
    block_utilization: 'Block Utilization',
    fcots: 'First Case On-Time Start (FCOTS)',
    turnover: 'Turnover Time',
    cancellation_rate: 'Cancellation Rate',
    revenue_per_case: 'Revenue per Case'
  }

  return (
    <div className="collapsible-section">
      <button
        className="collapsible-header"
        onClick={() => setIsExpanded(!isExpanded)}
      >
        <span>Benchmark Sources</span>
        <span className="collapse-icon">{isExpanded ? '−' : '+'}</span>
      </button>

      {isExpanded && (
        <div className="collapsible-content">
          <p className="sources-intro">
            All benchmarks used in this calculator are sourced from peer-reviewed literature
            and industry reports. Values can be adjusted based on your facility's specific data.
          </p>

          <table className="benchmarks-table">
            <thead>
              <tr>
                <th>Metric</th>
                <th>Benchmark</th>
                <th>Source</th>
                <th>Detail</th>
              </tr>
            </thead>
            <tbody>
              {Object.entries(BENCHMARK_SOURCES).map(([key, data]) => (
                data.sources.map((source, index) => (
                  <tr key={`${key}-${index}`}>
                    {index === 0 && (
                      <>
                        <td rowSpan={data.sources.length}>
                          {benchmarkLabels[key]}
                        </td>
                        <td rowSpan={data.sources.length}>
                          <strong>{data.target || data.range}</strong>
                        </td>
                      </>
                    )}
                    <td>
                      {source.url ? (
                        <a href={source.url} target="_blank" rel="noopener noreferrer">
                          {source.name} ({source.year})
                        </a>
                      ) : (
                        `${source.name} (${source.year})`
                      )}
                    </td>
                    <td>{source.detail}</td>
                  </tr>
                ))
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}

export default BenchmarkSources
