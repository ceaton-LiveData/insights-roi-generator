import { useState } from 'react'
import { CALCULATION_EXPLANATION } from '../data/tooltips'

function HowItWorks() {
  const [isExpanded, setIsExpanded] = useState(false)

  return (
    <div className="collapsible-section">
      <button
        className="collapsible-header"
        onClick={() => setIsExpanded(!isExpanded)}
      >
        <span>How the Calculation Works</span>
        <span className="collapse-icon">{isExpanded ? '−' : '+'}</span>
      </button>

      {isExpanded && (
        <div className="collapsible-content">
          <div className="explanation-section">
            <h3>Overview</h3>
            <p>{CALCULATION_EXPLANATION.overview}</p>
          </div>

          <div className="explanation-section">
            <h3>Primary Value Drivers</h3>
            {CALCULATION_EXPLANATION.primary_drivers.map((driver, index) => (
              <div key={index} className="driver-card">
                <h4>{driver.name}</h4>
                <p>{driver.explanation}</p>
                <div className="formula">
                  <strong>Formula:</strong> {driver.formula}
                </div>
                {driver.evidence && driver.evidence.length > 0 && (
                  <div className="evidence-block">
                    <strong>Supporting Evidence:</strong>
                    <ul>
                      {driver.evidence.map((e, i) => (
                        <li key={i}>
                          <a href={e.url} target="_blank" rel="noopener noreferrer">
                            {e.study} ({e.year})
                          </a>: {e.finding}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            ))}
          </div>

          <div className="explanation-section">
            <h3>Secondary Value Drivers</h3>
            {CALCULATION_EXPLANATION.secondary_drivers.map((driver, index) => (
              <div key={index} className="driver-card">
                <h4>{driver.name}</h4>
                <p>{driver.explanation}</p>
                <div className="formula">
                  <strong>Formula:</strong> {driver.formula}
                </div>
                {driver.evidence && driver.evidence.length > 0 && (
                  <div className="evidence-block">
                    <strong>Supporting Evidence:</strong>
                    <ul>
                      {driver.evidence.map((e, i) => (
                        <li key={i}>
                          <a href={e.url} target="_blank" rel="noopener noreferrer">
                            {e.study} ({e.year})
                          </a>: {e.finding}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            ))}
          </div>

          {/* Tier-Specific Additional Value */}
          {CALCULATION_EXPLANATION.tier_additional_value && (
            <div className="explanation-section">
              <h3>Tier-Specific Additional Value</h3>
              {CALCULATION_EXPLANATION.tier_additional_value.map((driver, index) => (
                <div key={index} className="driver-card">
                  <h4>{driver.name}</h4>
                  <p>{driver.explanation}</p>
                  <div className="formula">
                    <strong>Formula:</strong> {driver.formula}
                  </div>
                </div>
              ))}
            </div>
          )}

          {/* Edge Case Handling */}
          {CALCULATION_EXPLANATION.edge_case_handling && (
            <div className="explanation-section">
              <h3>{CALCULATION_EXPLANATION.edge_case_handling.title}</h3>
              <p>{CALCULATION_EXPLANATION.edge_case_handling.description}</p>
              <div className="edge-cases-list">
                {CALCULATION_EXPLANATION.edge_case_handling.rules.map((rule, index) => (
                  <div key={index} className="edge-case-card">
                    <h4>{rule.name}</h4>
                    <p><strong>When:</strong> {rule.trigger}</p>
                    <p><strong>Effect:</strong> {rule.effect}</p>
                    <p className="edge-case-rationale">{rule.rationale}</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          <div className="explanation-section">
            <h3>Key Assumptions</h3>
            <table className="assumptions-table">
              <thead>
                <tr>
                  <th>Assumption</th>
                  <th>Value</th>
                  <th>Rationale</th>
                  <th>Evidence</th>
                </tr>
              </thead>
              <tbody>
                {CALCULATION_EXPLANATION.key_assumptions.map((assumption, index) => (
                  <tr key={index}>
                    <td>{assumption.name}</td>
                    <td><strong>{assumption.value}</strong></td>
                    <td>{assumption.rationale}</td>
                    <td className="evidence-cell">{assumption.evidence}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Scenario Methodology */}
          {CALCULATION_EXPLANATION.scenario_methodology && (
            <div className="explanation-section">
              <h3>{CALCULATION_EXPLANATION.scenario_methodology.title}</h3>
              <p>{CALCULATION_EXPLANATION.scenario_methodology.description}</p>
              <table className="assumptions-table">
                <thead>
                  <tr>
                    <th>Scenario</th>
                    <th>Block Util</th>
                    <th>Cancellation</th>
                    <th>FCOTS</th>
                    <th>Turnover</th>
                    <th>Timeline</th>
                  </tr>
                </thead>
                <tbody>
                  {CALCULATION_EXPLANATION.scenario_methodology.scenarios.map((s, index) => (
                    <tr key={index}>
                      <td><strong>{s.name}</strong><br/><small>{s.adoption}</small></td>
                      <td>{s.block_util}</td>
                      <td>{s.cancellation}</td>
                      <td>{s.fcots}</td>
                      <td>{s.turnover}</td>
                      <td>{s.timeline}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
              <p className="evidence-context">{CALCULATION_EXPLANATION.scenario_methodology.evidence_context}</p>
              <p><strong>Cancellation model:</strong> {CALCULATION_EXPLANATION.scenario_methodology.cancellation_model}</p>
            </div>
          )}

          {/* Why Value Differs by Product Tier */}
          <div className="explanation-section">
            <h3>{CALCULATION_EXPLANATION.tier_capture_rates.title}</h3>
            <p>{CALCULATION_EXPLANATION.tier_capture_rates.description}</p>

            <div className="tier-capture-rates">
              {CALCULATION_EXPLANATION.tier_capture_rates.tiers.map((tier, tierIndex) => (
                <div key={tierIndex} className="tier-capture-card">
                  <h4>{tier.name}</h4>
                  <p className="tier-description">{tier.description}</p>
                  <table className="capture-rates-table">
                    <thead>
                      <tr>
                        <th>Value Driver</th>
                        <th>Capture Rate</th>
                        <th>Why</th>
                      </tr>
                    </thead>
                    <tbody>
                      {tier.rates.map((rate, rateIndex) => (
                        <tr key={rateIndex}>
                          <td>{rate.driver}</td>
                          <td><strong>{rate.rate}</strong></td>
                          <td>{rate.reason}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              ))}
            </div>
          </div>

          <div className="explanation-section">
            <h3>What This Tool Does</h3>
            <p>{CALCULATION_EXPLANATION.what_this_tool_does}</p>
          </div>

          <div className="explanation-section">
            <h3>What Drives Results</h3>
            <p>{CALCULATION_EXPLANATION.what_drives_results}</p>
          </div>
        </div>
      )}
    </div>
  )
}

export default HowItWorks
