import { useState } from 'react'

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

const TIER_OPTIONS = [
  {
    key: 'insights_only',
    label: 'Insights Only',
    price: '$7,500/OR',
    description: 'Retrospective analytics & governance',
    color: '#4a90a4',
  },
  {
    key: 'with_or_dashboard',
    label: 'Insights + OR-Dashboard',
    price: '$12,000/OR',
    description: 'In-room visibility & surgical safety',
    color: '#6ab04c',
  },
  {
    key: 'with_day_of_boards',
    label: 'Insights + OR-Dashboard + Day-of Boards',
    price: '$15,000/OR',
    description: 'Perioperative coordination & patient flow',
    color: '#f0932b',
  },
]

function ExportModal({ isOpen, onClose, onExport }) {
  const [selectedTier, setSelectedTier] = useState('insights_only')
  const [selectedFormat, setSelectedFormat] = useState('full')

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
            {TIER_OPTIONS.map((tier) => (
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
