import { useState, useRef, useEffect } from 'react'

const API_URL = import.meta.env.VITE_API_URL || ''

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
}

const AUDIENCE_OPTIONS = [
  { key: 'cfo', label: 'CFO' },
  { key: 'ceo', label: 'CEO' },
  { key: 'coo', label: 'COO' },
  { key: 'cno', label: 'CNO' },
  { key: 'chief_of_staff', label: 'Chief of Staff' },
  { key: 'or_manager', label: 'OR Manager' },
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

function ChatPanel({ currentInputs, currentResults, isOpen, onToggle }) {
  const [messages, setMessages] = useState([])
  const [conversationHistory, setConversationHistory] = useState([])
  const [inputValue, setInputValue] = useState('')
  const [loading, setLoading] = useState(false)
  const [totalCost, setTotalCost] = useState(0)
  const [showPitchModal, setShowPitchModal] = useState(false)
  const [pitchLoading, setPitchLoading] = useState(false)
  const messagesEndRef = useRef(null)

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

  const handlePreparePitch = async (audience) => {
    setShowPitchModal(false)
    setPitchLoading(true)
    setLoading(true)

    // Add a system message showing what's happening
    setMessages(prev => [...prev, {
      role: 'user',
      content: `Prepare my pitch for: ${AUDIENCE_OPTIONS.find(a => a.key === audience)?.label}`
    }])

    try {
      const response = await fetch(`${API_URL}/pitch`, {
        method: 'POST',
        headers: getSessionHeaders(),
        body: JSON.stringify({
          audience,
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
        audienceTitle: data.audience_title
      }])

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
    }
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

  return (
    <div className={`chat-panel ${isOpen ? 'open' : 'collapsed'}`}>
      <button className="chat-toggle" onClick={onToggle}>
        <span className="chat-toggle-icon">{isOpen ? '>' : '<'}</span>
        <span className="chat-toggle-text">{isOpen ? 'Close' : 'AI Assistant'}</span>
      </button>

      {isOpen && (
        <div className="chat-container">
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
            </div>
          </div>

          {/* Pitch Audience Modal */}
          {showPitchModal && (
            <div className="pitch-modal-overlay" onClick={() => setShowPitchModal(false)}>
              <div className="pitch-modal" onClick={e => e.stopPropagation()}>
                <h4>Who are you pitching to?</h4>
                <p className="pitch-modal-subtitle">Select your audience for a tailored meeting prep</p>
                <div className="audience-grid">
                  {AUDIENCE_OPTIONS.map(({ key, label }) => (
                    <button
                      key={key}
                      className="audience-option"
                      onClick={() => handlePreparePitch(key)}
                    >
                      {label}
                    </button>
                  ))}
                </div>
                <button className="pitch-modal-cancel" onClick={() => setShowPitchModal(false)}>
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
                <div className="message-content">
                  {msg.content}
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
        </div>
      )}
    </div>
  )
}

export default ChatPanel
