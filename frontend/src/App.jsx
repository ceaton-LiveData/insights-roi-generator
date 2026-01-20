import { useState, useEffect } from 'react'
import liveDataLogo from './assets/LiveData-logo.png'
import InputForm from './components/InputForm'
import ROISummary from './components/ROISummary'
import ROIGraph from './components/ROIGraph'
import ResultsDisplay from './components/ResultsDisplay'
import AnalysisDisplay from './components/AnalysisDisplay'
import HowItWorks from './components/HowItWorks'
import BenchmarkSources from './components/BenchmarkSources'
import ChatPanel from './components/ChatPanel'
import ImplementationRoadmap from './components/ImplementationRoadmap'
import TieredComparison from './components/TieredComparison'
import ExportModal from './components/ExportModal'
import ExportView from './components/ExportView'
import AdminDashboard from './components/AdminDashboard'
import ValueOpportunityExplorer from './components/ValueOpportunityExplorer'

const API_URL = import.meta.env.VITE_API_URL || ''

const DEFAULT_INPUTS = {
  or_count: 10,
  or_days_per_year: 250,
  annual_cases: 10000,
  or_cost_per_minute: 50,
  revenue_per_case: 2500,
  block_utilization_pct: 55,
  prime_time_utilization_pct: 65,
  fcots_pct: 70,
  median_turnover_minutes: 35,
  cancellation_rate_pct: 8,
  use_contribution_margin: false,
  contribution_margin_pct: null,
  // FTE/Reporting savings
  reporting_hours_per_week: 5,
  reporting_hourly_cost: 45,
  // Contract and projections
  contract_length_years: 3,
  benefit_retention_pct: 80,
  implementation_cost: 0,
  // OR-Dashboard specific (for tiered comparison)
  compliance_documentation_value_per_case: null,  // Default $15/case if null
  // Tier pricing (adjustable by sales)
  insights_price_per_or: 7500,
  or_dashboard_price_per_or: 4500,
  day_of_boards_price_per_or: 3000,
}

// Generate or retrieve session ID for usage tracking
function getSessionId() {
  const STORAGE_KEY = 'roi_session_id'
  let sessionId = sessionStorage.getItem(STORAGE_KEY)
  if (!sessionId) {
    // Generate a unique session ID
    sessionId = `${Date.now()}-${Math.random().toString(36).substring(2, 11)}`
    sessionStorage.setItem(STORAGE_KEY, sessionId)
  }
  return sessionId
}

// Helper to add session headers to fetch requests
function getSessionHeaders() {
  return {
    'Content-Type': 'application/json',
    'X-Session-ID': getSessionId(),
  }
}

// Check if we're on the admin page
function isAdminPage() {
  const params = new URLSearchParams(window.location.search)
  return params.get('admin') === 'true'
}

function App() {
  const [inputs, setInputs] = useState(DEFAULT_INPUTS)
  const [results, setResults] = useState(null)
  const [analysis, setAnalysis] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [chatOpen, setChatOpen] = useState(false)
  const [roadmapOpen, setRoadmapOpen] = useState(false)
  const [exportModalOpen, setExportModalOpen] = useState(false)
  const [exportViewOpen, setExportViewOpen] = useState(false)
  const [exportTier, setExportTier] = useState('insights_only')
  const [exportFormat, setExportFormat] = useState('full')
  const [lastPitch, setLastPitch] = useState(null)

  // Initialize session ID on mount
  useEffect(() => {
    getSessionId()
  }, [])

  // If admin page, render admin dashboard
  if (isAdminPage()) {
    return <AdminDashboard />
  }

  const handleInputChange = (field, value) => {
    setInputs(prev => ({ ...prev, [field]: value }))
  }

  const handleCalculate = async () => {
    setLoading(true)
    setError(null)
    try {
      const response = await fetch(`${API_URL}/calculate?include_tiers=true`, {
        method: 'POST',
        headers: getSessionHeaders(),
        body: JSON.stringify(inputs),
      })
      if (!response.ok) {
        const err = await response.json()
        throw new Error(err.detail || 'Calculation failed')
      }
      const data = await response.json()
      setResults(data)
      setAnalysis(null)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleAnalyze = async () => {
    setLoading(true)
    setError(null)
    try {
      const response = await fetch(`${API_URL}/analyze`, {
        method: 'POST',
        headers: getSessionHeaders(),
        body: JSON.stringify(inputs),
      })
      if (!response.ok) {
        const err = await response.json()
        throw new Error(err.detail || 'Analysis failed')
      }
      const data = await response.json()
      setResults({
        scenarios: data.scenarios,
        inputs_used: data.inputs_used,
        benchmarks_used: data.benchmarks_used,
        tiered_results: data.tiered_results,
      })
      setAnalysis({
        analysis: data.analysis,
        recommended_scenario: data.recommended_scenario,
        narrative: data.narrative,
        talking_points: data.talking_points,
        objection_responses: data.objection_responses,
        token_usage: data.token_usage,
      })
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleExport = (selectedTier, selectedFormat) => {
    setExportTier(selectedTier)
    setExportFormat(selectedFormat)
    setExportViewOpen(true)
  }

  // If export view is open, show only the export view
  if (exportViewOpen) {
    return (
      <ExportView
        inputs={inputs}
        results={results}
        analysis={analysis}
        pitch={lastPitch}
        highlightedTier={exportTier}
        exportFormat={exportFormat}
        onClose={() => setExportViewOpen(false)}
      />
    )
  }

  return (
    <div className="app">
      <header className="app-header">
        <div className="app-header-brand">
          <img src={liveDataLogo} alt="LiveData" className="app-header-logo" />
          <div className="app-header-text">
            <h1>ROI Calculator</h1>
            <p className="subtitle">Calculate the financial impact of OR efficiency improvements</p>
          </div>
        </div>
      </header>

      <main className={`app-main ${chatOpen ? 'chat-open' : ''}`}>
        <section className="input-section">
          <InputForm
            inputs={inputs}
            onChange={handleInputChange}
            onCalculate={handleCalculate}
            onAnalyze={handleAnalyze}
            loading={loading}
          />
        </section>

        {error && (
          <div className="error-message">
            <strong>Error:</strong> {error}
          </div>
        )}

        {results && (
          <>
            <section className="summary-section">
              <ROISummary
                results={results}
                recommendedScenario={analysis?.recommended_scenario || 'realistic'}
                contractYears={inputs.contract_length_years}
                implementationCost={inputs.implementation_cost}
                inputs={inputs}
              />
              <div className="summary-actions">
                <button
                  className="btn-roadmap"
                  onClick={() => setRoadmapOpen(true)}
                >
                  <span className="btn-roadmap-icon">&#x1F4C8;</span>
                  View Implementation Roadmap
                </button>
                <button
                  className="btn-export-summary"
                  onClick={() => setExportModalOpen(true)}
                >
                  <span className="btn-export-summary-icon">&#x1F4C4;</span>
                  Export Summary
                </button>
              </div>
            </section>

            {/* Product Tier Comparison - right after hero */}
            {results.tiered_results && (
              <section id="tiered-comparison" className="tiered-section">
                <TieredComparison
                  tieredResults={results.tiered_results}
                  scenario="realistic"
                />
              </section>
            )}

            <section className="graph-section">
              <ROIGraph
                results={results}
                contractYears={inputs.contract_length_years}
                benefitRetentionPct={inputs.benefit_retention_pct}
                implementationCost={inputs.implementation_cost}
              />
            </section>

            <section className="results-section">
              <ResultsDisplay
                results={results}
                recommendedScenario={analysis?.recommended_scenario}
                contractYears={inputs.contract_length_years}
                implementationCost={inputs.implementation_cost}
                inputs={inputs}
              />
            </section>

            <section className="value-explorer-section">
              <ValueOpportunityExplorer inputs={inputs} />
            </section>
          </>
        )}

        {analysis && (
          <section className="analysis-section">
            <AnalysisDisplay analysis={analysis} />
          </section>
        )}

        <section className="info-section">
          <HowItWorks />
          <BenchmarkSources />
        </section>
      </main>

      <footer className="app-footer">
        <p>&copy; {new Date().getFullYear()} LiveData. All rights reserved.</p>
      </footer>

      <ChatPanel
        currentInputs={inputs}
        currentResults={results}
        isOpen={chatOpen}
        onToggle={() => setChatOpen(!chatOpen)}
        onPitchGenerated={setLastPitch}
      />

      <ImplementationRoadmap
        isOpen={roadmapOpen}
        onClose={() => setRoadmapOpen(false)}
        currentInputs={inputs}
        currentResults={results}
      />

      <ExportModal
        isOpen={exportModalOpen}
        onClose={() => setExportModalOpen(false)}
        onExport={handleExport}
        pricing={results?.tiered_results?.pricing}
      />
    </div>
  )
}

export default App
