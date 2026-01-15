import { useState, useMemo } from 'react'

const EXPORT_FORMATS = [
  {
    key: 'full',
    label: 'Full Report',
    description: 'Detailed analysis with benchmarks, value drivers, and sources',
  },
  {
    key: 'board',
    label: 'Board Summary',
    description: 'Executive 1-page view with key financials only',
  },
]

// Base tier info (prices computed dynamically)
const TIER_OPTIONS_BASE = [
  {
    key: 'insights_only',
    label: 'Insights Only',
    description: 'Retrospective analytics & governance',
    color: '#4a90a4',
  },
  {
    key: 'with_or_dashboard',
    label: 'Insights + OR-Dashboard',
    description: 'In-room visibility & surgical safety',
    color: '#6ab04c',
  },
  {
    key: 'with_day_of_boards',
    label: 'Insights + OR-Dashboard + Day-of Boards',
    description: 'Perioperative coordination & patient flow',
    color: '#f0932b',
  },
]

function ExportModal({ isOpen, onClose, onExport, pricing }) {
  const [selectedTier, setSelectedTier] = useState('insights_only')
  const [selectedFormat, setSelectedFormat] = useState('full')

  // Build tier options with dynamic pricing
  const tierOptions = useMemo(() => {
    const insightsPrice = pricing?.insights_per_or || 7500
    const orDashboardPrice = pricing?.or_dashboard_per_or || 4500
    const dayOfBoardsPrice = pricing?.day_of_boards_per_or || 3000

    return TIER_OPTIONS_BASE.map((tier) => {
      let price
      if (tier.key === 'insights_only') {
        price = `$${insightsPrice.toLocaleString()}/OR`
      } else if (tier.key === 'with_or_dashboard') {
        price = `$${(insightsPrice + orDashboardPrice).toLocaleString()}/OR`
      } else {
        price = `$${(insightsPrice + orDashboardPrice + dayOfBoardsPrice).toLocaleString()}/OR`
      }
      return { ...tier, price }
    })
  }, [pricing])

  if (!isOpen) return null

  const handleExport = () => {
    onExport(selectedTier, selectedFormat)
    onClose()
  }

  return (
    <div className="export-modal-overlay" onClick={onClose}>
      <div className="export-modal" onClick={(e) => e.stopPropagation()}>
        <div className="export-modal-header">
          <h2>Export ROI Summary</h2>
          <button className="export-modal-close" onClick={onClose}>
            &times;
          </button>
        </div>

        <div className="export-modal-body">
          {/* Export Format Selection */}
          <p className="export-modal-instruction">
            Select export format:
          </p>

          <div className="format-selector">
            {EXPORT_FORMATS.map((format) => (
              <button
                key={format.key}
                className={`format-option ${selectedFormat === format.key ? 'selected' : ''}`}
                onClick={() => setSelectedFormat(format.key)}
              >
                <span className="format-option-label">{format.label}</span>
                <span className="format-option-description">{format.description}</span>
                {selectedFormat === format.key && (
                  <span className="format-option-check">&#x2714;</span>
                )}
              </button>
            ))}
          </div>

          {/* Product Tier Selection */}
          <p className="export-modal-instruction" style={{ marginTop: '1.5rem' }}>
            Select a product tier to highlight:
          </p>

          <div className="tier-selector">
            {tierOptions.map((tier) => (
              <button
                key={tier.key}
                className={`tier-option ${selectedTier === tier.key ? 'selected' : ''}`}
                onClick={() => setSelectedTier(tier.key)}
                style={{ '--tier-color': tier.color }}
              >
                <div className="tier-option-header">
                  <span className="tier-option-label">{tier.label}</span>
                  <span className="tier-option-price">{tier.price}</span>
                </div>
                <span className="tier-option-description">{tier.description}</span>
                {selectedTier === tier.key && (
                  <span className="tier-option-check">&#x2714;</span>
                )}
              </button>
            ))}
          </div>
        </div>

        <div className="export-modal-footer">
          <button className="btn-cancel" onClick={onClose}>
            Cancel
          </button>
          <button className="btn-export" onClick={handleExport}>
            {selectedFormat === 'board' ? 'Export Board Summary' : 'Export Full Report'}
          </button>
        </div>
      </div>
    </div>
  )
}

export default ExportModal
