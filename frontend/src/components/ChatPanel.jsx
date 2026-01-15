import { useState, useRef, useEffect } from 'react'

const API_URL = import.meta.env.VITE_API_URL || ''

// Hook to detect mobile viewport
function useIsMobile(breakpoint = 768) {
  const [isMobile, setIsMobile] = useState(
    typeof window !== 'undefined' ? window.innerWidth < breakpoint : false
  )

  useEffect(() => {
    const handleResize = () => {
      setIsMobile(window.innerWidth < breakpoint)
    }
    window.addEventListener('resize', handleResize)
    return () => window.removeEventListener('resize', handleResize)
  }, [breakpoint])

  return isMobile
}

// Friendly names for tools
const TOOL_LABELS = {
  calculate_what_if: 'Calculated scenario',
  compare_scenarios: 'Compared scenarios',
  get_current_inputs: 'Checked inputs',
  get_benchmark: 'Looked up benchmark',
  explain_assumption: 'Explained assumption',
  generate_objection_response: 'Generated response',
  find_biggest_opportunity: 'Analyzed opportunities',
  analyze_facility: 'Analyzed facility',
  get_dashboard_guidance: 'Retrieved dashboard guide',
  explain_how_insights_helps: 'Explained how Insights helps',
}

const AUDIENCE_OPTIONS = [
  { key: 'cfo', label: 'CFO' },
  { key: 'ceo', label: 'CEO' },
  { key: 'coo', label: 'COO' },
  { key: 'cno', label: 'CNO' },
  { key: 'chief_of_staff', label: 'Chief of Staff' },
  { key: 'or_manager', label: 'OR Manager' },
]

const FOCUS_AREA_OPTIONS = [
  { key: 'surgeon_governance', label: 'Surgeon governance & block optimization' },
  { key: 'cancellations', label: 'Same-day cancellations' },
  { key: 'fcots', label: 'First case delays / FCOTS' },
  { key: 'overtime', label: 'Staff overtime & turnover time' },
  { key: 'executive_visibility', label: 'Executive visibility & reporting' },
  { key: 'general_efficiency', label: 'General OR efficiency' },
]

const TIER_OPTIONS = [
  { key: 'insights_only', label: 'Insights Only', price: '$7,500/OR', description: 'Retrospective analytics & governance' },
  { key: 'with_or_dashboard', label: 'Insights + OR-Dashboard', price: '$12,000/OR', description: 'Add in-room visibility & surgical safety' },
  { key: 'with_day_of_boards', label: 'Full Suite', price: '$15,000/OR', description: 'Add perioperative coordination & patient flow' },
]

// Get session ID from sessionStorage (created in App.jsx)
function getSessionId() {
  const STORAGE_KEY = 'roi_session_id'
  let sessionId = sessionStorage.getItem(STORAGE_KEY)
  if (!sessionId) {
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

// Helper to render inline markdown (bold text) - reusable
function renderInlineMarkdownText(text) {
  if (!text) return null

  // Handle **bold** text inline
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

// Simple markdown renderer for pitch content
function renderMarkdown(text) {
  if (!text) return null

  const lines = text.split('\n')
  const elements = []
  let currentList = []
  let keyIndex = 0

  const flushList = () => {
    if (currentList.length > 0) {
      elements.push(
        <ul key={`list-${keyIndex++}`} className="pitch-list">
          {currentList.map((item, i) => (
            <li key={i}>{renderInlineMarkdownText(item)}</li>
          ))}
        </ul>
      )
      currentList = []
    }
  }

  for (const line of lines) {
    const trimmed = line.trim()

    // Skip empty lines but flush any pending list
    if (!trimmed) {
      flushList()
      continue
    }

    // Headers (# Header or ## Header)
    if (trimmed.startsWith('# ') && !trimmed.startsWith('## ')) {
      flushList()
      elements.push(
        <h2 key={`h2-${keyIndex++}`} className="pitch-main-header">
          {trimmed.substring(2)}
        </h2>
      )
      continue
    }

    if (trimmed.startsWith('## ')) {
      flushList()
      elements.push(
        <h3 key={`h-${keyIndex++}`} className="pitch-section-header">
          {trimmed.substring(3)}
        </h3>
      )
      continue
    }

    // Bullet points (- item, * item, or • item)
    if (trimmed.startsWith('- ') || trimmed.startsWith('* ') || trimmed.startsWith('• ')) {
      const bulletContent = trimmed.startsWith('• ') ? trimmed.substring(2) : trimmed.substring(2)
      currentList.push(bulletContent)
      continue
    }

    // Numbered list (1. item)
    if (/^\d+\.\s/.test(trimmed)) {
      currentList.push(trimmed.replace(/^\d+\.\s/, ''))
      continue
    }

    // Regular paragraph
    flushList()
    elements.push(
      <p key={`p-${keyIndex++}`} className="pitch-paragraph">
        {renderInlineMarkdownText(trimmed)}
      </p>
    )
  }

  flushList()
  return elements
}

function ChatPanel({ currentInputs, currentResults, isOpen, onToggle, onPitchGenerated }) {
  const [messages, setMessages] = useState([])
  const [conversationHistory, setConversationHistory] = useState([])
  const [inputValue, setInputValue] = useState('')
  const [loading, setLoading] = useState(false)
  const [totalCost, setTotalCost] = useState(0)
  const [showPitchModal, setShowPitchModal] = useState(false)
  const [pitchStep, setPitchStep] = useState('audience') // 'audience', 'focus', or 'tier'
  const [selectedAudience, setSelectedAudience] = useState(null)
  const [selectedFocusAreas, setSelectedFocusAreas] = useState([])
  const [selectedTier, setSelectedTier] = useState('insights_only')
  const [pitchLoading, setPitchLoading] = useState(false)
  const messagesEndRef = useRef(null)
  const isMobile = useIsMobile()

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!inputValue.trim() || loading) return

    const userMessage = inputValue.trim()
    setInputValue('')
    setLoading(true)

    // Add user message to display
    setMessages(prev => [...prev, { role: 'user', content: userMessage }])

    try {
      const response = await fetch(`${API_URL}/chat`, {
        method: 'POST',
        headers: getSessionHeaders(),
        body: JSON.stringify({
          message: userMessage,
          conversation_history: conversationHistory,
          current_inputs: currentInputs,
          current_results: currentResults,
        }),
      })

      if (!response.ok) {
        const err = await response.json()
        throw new Error(err.detail || 'Chat request failed')
      }

      const data = await response.json()

      // Add assistant response to display (with tools used info)
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: data.response,
        toolsUsed: data.tools_used || []
      }])

      // Update conversation history for context
      setConversationHistory(data.conversation_history)

      // Update total cost
      if (data.token_usage?.cost_usd) {
        setTotalCost(prev => prev + data.token_usage.cost_usd)
      }
    } catch (err) {
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: `Error: ${err.message}. Please try again.`,
        isError: true
      }])
    } finally {
      setLoading(false)
    }
  }

  const handleSelectAudience = (audience) => {
    setSelectedAudience(audience)
    setSelectedFocusAreas([])
    setPitchStep('focus')
  }

  const handleToggleFocusArea = (focusKey) => {
    setSelectedFocusAreas(prev =>
      prev.includes(focusKey)
        ? prev.filter(k => k !== focusKey)
        : [...prev, focusKey]
    )
  }

  const handleProceedToTier = () => {
    setPitchStep('tier')
  }

  const handleSelectTier = (tierKey) => {
    setSelectedTier(tierKey)
  }

  const handlePreparePitch = async () => {
    setShowPitchModal(false)
    setPitchStep('audience')
    setPitchLoading(true)
    setLoading(true)

    const audienceLabel = AUDIENCE_OPTIONS.find(a => a.key === selectedAudience)?.label
    const tierLabel = TIER_OPTIONS.find(t => t.key === selectedTier)?.label
    const focusLabels = selectedFocusAreas.map(key =>
      FOCUS_AREA_OPTIONS.find(f => f.key === key)?.label
    ).filter(Boolean)

    // Add a system message showing what's happening
    const messageParts = [`Prepare my pitch for: ${audienceLabel}`]
    if (tierLabel && selectedTier !== 'insights_only') {
      messageParts.push(`Product: ${tierLabel}`)
    }
    if (focusLabels.length > 0) {
      messageParts.push(`Focus: ${focusLabels.join(', ')}`)
    }
    setMessages(prev => [...prev, {
      role: 'user',
      content: messageParts.join(' | ')
    }])

    try {
      const response = await fetch(`${API_URL}/pitch`, {
        method: 'POST',
        headers: getSessionHeaders(),
        body: JSON.stringify({
          audience: selectedAudience,
          focus_areas: selectedFocusAreas.length > 0 ? selectedFocusAreas : null,
          product_tier: selectedTier,
          current_inputs: currentInputs,
          current_results: currentResults,
        }),
      })

      if (!response.ok) {
        const err = await response.json()
        throw new Error(err.detail || 'Pitch preparation failed')
      }

      const data = await response.json()

      // Add the pitch as a special message type
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: data.pitch,
        toolsUsed: data.tools_used || [],
        isPitch: true,
        audienceTitle: data.audience_title,
        focusAreaLabels: data.focus_area_labels || []
      }])

      // Notify parent of the pitch for export
      if (onPitchGenerated) {
        onPitchGenerated({
          content: data.pitch,
          audienceTitle: data.audience_title,
          focusAreaLabels: data.focus_area_labels || [],
          tier: selectedTier,
          tierLabel: TIER_OPTIONS.find(t => t.key === selectedTier)?.label || 'Insights Only'
        })
      }

      // Update total cost
      if (data.token_usage?.cost_usd) {
        setTotalCost(prev => prev + data.token_usage.cost_usd)
      }
    } catch (err) {
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: `Error: ${err.message}. Please try again.`,
        isError: true
      }])
    } finally {
      setPitchLoading(false)
      setLoading(false)
      setSelectedAudience(null)
      setSelectedFocusAreas([])
      setSelectedTier('insights_only')
    }
  }

  const handleClosePitchModal = () => {
    setShowPitchModal(false)
    setPitchStep('audience')
    setSelectedAudience(null)
    setSelectedFocusAreas([])
    setSelectedTier('insights_only')
  }

  const handleClearChat = () => {
    setMessages([])
    setConversationHistory([])
    setTotalCost(0)
  }

  const suggestedQuestions = [
    "How does our facility compare to benchmarks?",
    "What if we had 15 ORs instead of 10?",
    "What's our biggest ROI opportunity?",
    "How do I respond if they say the ROI is too high?",
  ]

  const handleSuggestedQuestion = (question) => {
    setInputValue(question)
  }

  // Chat content (shared between desktop panel and mobile modal)
  const chatContent = (
    <>
      <div className="chat-header">
        <h3>ROI Assistant</h3>
        <div className="chat-header-buttons">
          <button
            className="btn-pitch"
            onClick={() => setShowPitchModal(true)}
            disabled={loading}
            title="Prepare meeting pitch"
          >
            Prepare Pitch
          </button>
          <button className="btn-clear" onClick={handleClearChat} title="Clear chat">
            Clear
          </button>
          {isMobile && (
            <button className="btn-close-mobile" onClick={onToggle} title="Close">
              &times;
            </button>
          )}
        </div>
      </div>

      {/* Pitch Modal - Three Steps: Audience, Focus Area, then Tier */}
      {showPitchModal && (
        <div className="pitch-modal-overlay" onClick={handleClosePitchModal}>
          <div className="pitch-modal" onClick={e => e.stopPropagation()}>
            {pitchStep === 'audience' && (
              <>
                <h4>Who are you pitching to?</h4>
                <p className="pitch-modal-subtitle">Select your audience for a tailored meeting prep</p>
                <div className="audience-grid">
                  {AUDIENCE_OPTIONS.map(({ key, label }) => (
                    <button
                      key={key}
                      className="audience-option"
                      onClick={() => handleSelectAudience(key)}
                    >
                      {label}
                    </button>
                  ))}
                </div>
              </>
            )}
            {pitchStep === 'focus' && (
              <>
                <h4>What are their priorities?</h4>
                <p className="pitch-modal-subtitle">
                  Pitching to: <strong>{AUDIENCE_OPTIONS.find(a => a.key === selectedAudience)?.label}</strong>
                  <br />
                  <span className="pitch-modal-hint">Select one or more (optional)</span>
                </p>
                <div className="focus-area-grid">
                  {FOCUS_AREA_OPTIONS.map(({ key, label }) => (
                    <button
                      key={key}
                      className={`focus-area-option ${selectedFocusAreas.includes(key) ? 'selected' : ''}`}
                      onClick={() => handleToggleFocusArea(key)}
                    >
                      <span className="focus-checkbox">{selectedFocusAreas.includes(key) ? '✓' : ''}</span>
                      {label}
                    </button>
                  ))}
                </div>
                <button
                  className="pitch-modal-generate"
                  onClick={handleProceedToTier}
                >
                  Next: Select Product
                </button>
                <button
                  className="pitch-modal-back"
                  onClick={() => setPitchStep('audience')}
                >
                  ← Back to audience
                </button>
              </>
            )}
            {pitchStep === 'tier' && (
              <>
                <h4>Which product tier?</h4>
                <p className="pitch-modal-subtitle">
                  Pitching to: <strong>{AUDIENCE_OPTIONS.find(a => a.key === selectedAudience)?.label}</strong>
                  <br />
                  <span className="pitch-modal-hint">Select the product tier for your pitch</span>
                </p>
                <div className="tier-grid">
                  {TIER_OPTIONS.map(({ key, label, price, description }) => (
                    <button
                      key={key}
                      className={`tier-option ${selectedTier === key ? 'selected' : ''}`}
                      onClick={() => handleSelectTier(key)}
                    >
                      <span className="tier-label">{label}</span>
                      <span className="tier-price">{price}</span>
                      <span className="tier-description">{description}</span>
                    </button>
                  ))}
                </div>
                <button
                  className="pitch-modal-generate"
                  onClick={handlePreparePitch}
                >
                  Generate {TIER_OPTIONS.find(t => t.key === selectedTier)?.label} Pitch
                </button>
                <button
                  className="pitch-modal-back"
                  onClick={() => setPitchStep('focus')}
                >
                  ← Back to focus areas
                </button>
              </>
            )}
            <button className="pitch-modal-cancel" onClick={handleClosePitchModal}>
              Cancel
            </button>
          </div>
        </div>
      )}

      <div className="chat-messages">
        {messages.length === 0 && (
          <div className="chat-welcome">
            <p>Ask me about your ROI calculation:</p>
            <div className="suggested-questions">
              {suggestedQuestions.map((q, i) => (
                <button
                  key={i}
                  className="suggested-question"
                  onClick={() => handleSuggestedQuestion(q)}
                >
                  {q}
                </button>
              ))}
            </div>
            <div className="pitch-cta">
              <p>Or prepare for a meeting:</p>
              <button
                className="btn-pitch-large"
                onClick={() => setShowPitchModal(true)}
              >
                Prepare My Pitch
              </button>
            </div>
          </div>
        )}

        {messages.map((msg, index) => (
          <div
            key={index}
            className={`chat-message ${msg.role} ${msg.isError ? 'error' : ''} ${msg.isPitch ? 'pitch' : ''}`}
          >
            {msg.isPitch && (
              <div className="pitch-header">
                Meeting Prep: {msg.audienceTitle}
                {msg.focusAreaLabels && msg.focusAreaLabels.length > 0 && (
                  <span className="pitch-focus-label"> • {msg.focusAreaLabels.join(', ')}</span>
                )}
              </div>
            )}
            {msg.toolsUsed && msg.toolsUsed.length > 0 && (
              <div className="tools-used">
                {msg.toolsUsed.map((tool, i) => (
                  <span key={i} className="tool-badge">
                    {TOOL_LABELS[tool] || tool}
                  </span>
                ))}
              </div>
            )}
            <div className={`message-content ${msg.isPitch ? 'pitch-content' : ''}`}>
              {msg.isPitch ? renderMarkdown(msg.content) : renderInlineMarkdownText(msg.content)}
            </div>
          </div>
        ))}

        {loading && (
          <div className="chat-message assistant loading-message">
            <div className="message-content">
              <span className="loading"></span>
              {pitchLoading ? 'Preparing your pitch...' : 'Thinking...'}
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      <form className="chat-input-form" onSubmit={handleSubmit}>
        <input
          type="text"
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          placeholder="Ask about ROI, what-if scenarios, or objections..."
          disabled={loading}
        />
        <button type="submit" disabled={loading || !inputValue.trim()}>
          Send
        </button>
      </form>

      {totalCost > 0 && (
        <div className="chat-cost">
          Session cost: ${totalCost.toFixed(4)}
        </div>
      )}
    </>
  )

  // Mobile: Floating action button + full-screen modal
  if (isMobile) {
    return (
      <>
        {/* Floating Action Button */}
        {!isOpen && (
          <button className="chat-fab" onClick={onToggle} title="Open AI Assistant">
            <span className="chat-fab-icon">💬</span>
          </button>
        )}

        {/* Full-screen modal */}
        {isOpen && (
          <div className="chat-modal-overlay" onClick={onToggle}>
            <div className="chat-modal" onClick={e => e.stopPropagation()}>
              {chatContent}
            </div>
          </div>
        )}
      </>
    )
  }

  // Desktop: Side panel (original behavior)
  return (
    <div className={`chat-panel ${isOpen ? 'open' : 'collapsed'}`}>
      <button className="chat-toggle" onClick={onToggle}>
        <span className="chat-toggle-icon">{isOpen ? '>' : '<'}</span>
        <span className="chat-toggle-text">{isOpen ? 'Close' : 'AI Assistant'}</span>
      </button>

      {isOpen && (
        <div className="chat-container">
          {chatContent}
        </div>
      )}
    </div>
  )
}

export default ChatPanel
