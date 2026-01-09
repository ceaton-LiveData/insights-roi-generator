import { useState } from 'react'

const ROADMAP_PHASES = [
  {
    phase: 1,
    title: "Baseline & Discovery",
    timeline: "Weeks 1-4",
    description: "Connect data sources and establish current performance baseline",
    dashboards: [
      {
        name: "Block Utilization",
        action: "Identify underperforming blocks and utilization patterns",
      },
      {
        name: "Executive Summary",
        action: "Establish baseline metrics across all KPIs",
      },
    ],
    outcomes: [
      "Data validation complete",
      "Baseline metrics documented",
      "Initial opportunities identified",
    ],
    roiConnection: "Foundation for measuring improvement",
  },
  {
    phase: 2,
    title: "Governance Enablement",
    timeline: "Months 2-3",
    description: "Enable data-driven governance conversations with objective metrics",
    dashboards: [
      {
        name: "Surgeon Scorecard",
        action: "Share individual performance with department chiefs",
      },
      {
        name: "Block Utilization",
        action: "Present utilization data in block committee meetings",
      },
    ],
    outcomes: [
      "First governance meeting with Insights data",
      "Block reallocation conversations begin",
      "Surgeon accountability established",
    ],
    roiConnection: "Block utilization improvement drives capacity value",
  },
  {
    phase: 3,
    title: "Process Improvement",
    timeline: "Months 3-6",
    description: "Target specific operational improvements with pattern visibility",
    dashboards: [
      {
        name: "Cancellations",
        action: "Identify cancellation patterns and root causes",
      },
      {
        name: "First Case On-Time Starts",
        action: "Track delay reasons and drive accountability",
      },
      {
        name: "Turnover Analysis",
        action: "Benchmark and improve turnover times",
      },
    ],
    outcomes: [
      "Preventable cancellations reduced",
      "FCOTS improvement initiatives launched",
      "Turnover best practices shared",
    ],
    roiConnection: "Cancellation protection + overtime savings",
  },
  {
    phase: 4,
    title: "Sustained Performance",
    timeline: "Ongoing",
    description: "Maintain gains and drive continuous improvement",
    dashboards: [
      {
        name: "Executive Summary",
        action: "Monthly reviews with leadership",
      },
      {
        name: "Automated Reporting",
        action: "Self-service access replaces manual reports",
      },
    ],
    outcomes: [
      "Monthly governance reviews institutionalized",
      "Manual reporting hours eliminated",
      "Continuous improvement culture established",
    ],
    roiConnection: "Sustained benefits + reporting FTE savings",
  },
]

function ImplementationRoadmap({ isOpen, onClose }) {
  const [expandedPhase, setExpandedPhase] = useState(null)

  if (!isOpen) return null

  const togglePhase = (phaseNum) => {
    setExpandedPhase(expandedPhase === phaseNum ? null : phaseNum)
  }

  return (
    <div className="roadmap-overlay" onClick={onClose}>
      <div className="roadmap-modal" onClick={(e) => e.stopPropagation()}>
        <div className="roadmap-header">
          <h2>Implementation Roadmap</h2>
          <p className="roadmap-subtitle">
            Your journey from purchase to ROI realization
          </p>
          <button className="roadmap-close" onClick={onClose}>
            &times;
          </button>
        </div>

        <div className="roadmap-content">
          <div className="roadmap-timeline">
            {ROADMAP_PHASES.map((phase, index) => (
              <div
                key={phase.phase}
                className={`roadmap-phase ${expandedPhase === phase.phase ? 'expanded' : ''}`}
              >
                {/* Timeline connector */}
                {index < ROADMAP_PHASES.length - 1 && (
                  <div className="phase-connector" />
                )}

                {/* Phase header - always visible */}
                <div
                  className="phase-header"
                  onClick={() => togglePhase(phase.phase)}
                >
                  <div className="phase-number">{phase.phase}</div>
                  <div className="phase-title-section">
                    <h3 className="phase-title">{phase.title}</h3>
                    <span className="phase-timeline">{phase.timeline}</span>
                  </div>
                  <span className="phase-expand-icon">
                    {expandedPhase === phase.phase ? '−' : '+'}
                  </span>
                </div>

                {/* Phase description - always visible */}
                <p className="phase-description">{phase.description}</p>

                {/* Expanded content */}
                {expandedPhase === phase.phase && (
                  <div className="phase-details">
                    <div className="phase-dashboards">
                      <h4>Key Dashboards</h4>
                      {phase.dashboards.map((dashboard, i) => (
                        <div key={i} className="dashboard-item">
                          <span className="dashboard-name">{dashboard.name}</span>
                          <span className="dashboard-action">{dashboard.action}</span>
                        </div>
                      ))}
                    </div>

                    <div className="phase-outcomes">
                      <h4>Expected Outcomes</h4>
                      <ul>
                        {phase.outcomes.map((outcome, i) => (
                          <li key={i}>{outcome}</li>
                        ))}
                      </ul>
                    </div>

                    <div className="phase-roi">
                      <span className="roi-label">ROI Connection:</span>
                      <span className="roi-value">{phase.roiConnection}</span>
                    </div>
                  </div>
                )}
              </div>
            ))}
          </div>

          <div className="roadmap-summary">
            <h4>Typical Timeline to Full ROI</h4>
            <div className="summary-metrics">
              <div className="summary-metric">
                <span className="metric-value">1-2</span>
                <span className="metric-label">months to baseline</span>
              </div>
              <div className="summary-metric">
                <span className="metric-value">3-6</span>
                <span className="metric-label">months to measurable improvement</span>
              </div>
              <div className="summary-metric">
                <span className="metric-value">6-12</span>
                <span className="metric-label">months to full governance adoption</span>
              </div>
            </div>
            <p className="summary-note">
              Results vary based on executive sponsorship, governance engagement,
              and baseline metrics. Facilities with active block committees see
              faster improvements.
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}

export default ImplementationRoadmap
