import { useState, useEffect } from 'react'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar, Legend } from 'recharts'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8100'

function AdminDashboard() {
  const [stats, setStats] = useState(null)
  const [dailyCosts, setDailyCosts] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [activeTab, setActiveTab] = useState('overview')

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    try {
      setLoading(true)
      setError(null)

      const [statsRes, costsRes] = await Promise.all([
        fetch(`${API_URL}/admin/stats`),
        fetch(`${API_URL}/admin/costs/daily?days=30`)
      ])

      const statsData = await statsRes.json()
      const costsData = await costsRes.json()

      if (statsData.error) {
        setError(statsData.error)
      } else {
        setStats(statsData)
      }

      if (costsData.daily_costs) {
        // Reverse to show oldest first for chart
        setDailyCosts(costsData.daily_costs.slice().reverse())
      }
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const formatCurrency = (value) => {
    if (value === 0) return '$0.00'
    if (value < 0.01) return `$${value.toFixed(4)}`
    return `$${value.toFixed(2)}`
  }

  const formatDate = (dateStr) => {
    if (!dateStr) return ''
    const date = new Date(dateStr)
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
  }

  if (loading) {
    return (
      <div className="admin-dashboard">
        <div className="admin-loading">Loading admin data...</div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="admin-dashboard">
        <div className="admin-error">
          <h2>Error Loading Data</h2>
          <p>{error}</p>
          <button onClick={loadData}>Retry</button>
        </div>
      </div>
    )
  }

  const costs = stats?.costs || {}
  const byEndpoint = stats?.by_endpoint || {}
  const sessions = stats?.sessions || {}
  const errors = stats?.errors || []

  return (
    <div className="admin-dashboard">
      <header className="admin-header">
        <h1>Admin Dashboard</h1>
        <div className="admin-header-actions">
          <span className="admin-updated">
            Updated: {stats?.generated_at ? new Date(stats.generated_at).toLocaleString() : 'N/A'}
          </span>
          <button className="btn-refresh" onClick={loadData}>
            Refresh
          </button>
        </div>
      </header>

      {/* Tab Navigation */}
      <nav className="admin-tabs">
        {['overview', 'costs', 'usage', 'errors'].map((tab) => (
          <button
            key={tab}
            className={`admin-tab ${activeTab === tab ? 'active' : ''}`}
            onClick={() => setActiveTab(tab)}
          >
            {tab.charAt(0).toUpperCase() + tab.slice(1)}
          </button>
        ))}
      </nav>

      {/* Overview Tab */}
      {activeTab === 'overview' && (
        <div className="admin-content">
          {/* Cost Summary Cards */}
          <section className="admin-section">
            <h2>Cost Summary</h2>
            <div className="admin-stat-grid">
              <StatCard
                label="Today"
                value={formatCurrency(costs.today?.cost_usd || 0)}
                subtitle={`${costs.today?.api_calls || 0} API calls`}
              />
              <StatCard
                label="This Week"
                value={formatCurrency(costs.week?.cost_usd || 0)}
                subtitle={`${costs.week?.api_calls || 0} API calls`}
              />
              <StatCard
                label="This Month"
                value={formatCurrency(costs.month?.cost_usd || 0)}
                subtitle={`${costs.month?.api_calls || 0} API calls`}
              />
              <StatCard
                label="All Time"
                value={formatCurrency(costs.total?.cost_usd || 0)}
                subtitle={`${costs.total?.api_calls || 0} API calls`}
              />
            </div>
          </section>

          {/* Usage Summary Cards */}
          <section className="admin-section">
            <h2>Usage Summary</h2>
            <div className="admin-stat-grid five-col">
              <StatCard
                label="Sessions"
                value={sessions.month || 0}
                subtitle={`${sessions.today || 0} today`}
              />
              <StatCard
                label="Calculations"
                value={byEndpoint.calculate?.count || 0}
                subtitle={`${byEndpoint.calculate?.avg_response_ms || 0}ms avg`}
              />
              <StatCard
                label="Analyses"
                value={byEndpoint.analyze?.count || 0}
                subtitle={formatCurrency(byEndpoint.analyze?.cost_usd || 0)}
              />
              <StatCard
                label="Chat Messages"
                value={byEndpoint.chat?.count || 0}
                subtitle={formatCurrency(byEndpoint.chat?.cost_usd || 0)}
              />
              <StatCard
                label="Pitches"
                value={byEndpoint.pitch?.count || 0}
                subtitle={formatCurrency(byEndpoint.pitch?.cost_usd || 0)}
              />
            </div>
          </section>

          {/* Token Usage */}
          <section className="admin-section">
            <h2>Token Usage (All Time)</h2>
            <div className="admin-stat-grid three-col">
              <StatCard
                label="Input Tokens"
                value={(costs.total?.input_tokens || 0).toLocaleString()}
              />
              <StatCard
                label="Output Tokens"
                value={(costs.total?.output_tokens || 0).toLocaleString()}
              />
              <StatCard
                label="Total Tokens"
                value={((costs.total?.input_tokens || 0) + (costs.total?.output_tokens || 0)).toLocaleString()}
              />
            </div>
          </section>
        </div>
      )}

      {/* Costs Tab */}
      {activeTab === 'costs' && (
        <div className="admin-content">
          {/* Cost Trend Chart */}
          <section className="admin-section">
            <h2>Daily Cost Trend (30 Days)</h2>
            <div className="admin-chart-container">
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={dailyCosts}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis
                    dataKey="date"
                    tickFormatter={formatDate}
                    stroke="#64748b"
                    fontSize={12}
                  />
                  <YAxis
                    tickFormatter={(v) => `$${v.toFixed(2)}`}
                    stroke="#64748b"
                    fontSize={12}
                  />
                  <Tooltip
                    formatter={(value) => [formatCurrency(value), 'Cost']}
                    labelFormatter={formatDate}
                  />
                  <Line
                    type="monotone"
                    dataKey="cost_usd"
                    stroke="#3b82f6"
                    strokeWidth={2}
                    dot={{ fill: '#3b82f6', r: 3 }}
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </section>

          {/* Daily Cost Table */}
          <section className="admin-section">
            <h2>Daily Breakdown</h2>
            <div className="admin-table-container">
              <table className="admin-table">
                <thead>
                  <tr>
                    <th>Date</th>
                    <th>Cost</th>
                    <th>Analyze</th>
                    <th>Chat</th>
                    <th>Pitch</th>
                    <th>Calc</th>
                  </tr>
                </thead>
                <tbody>
                  {dailyCosts.slice().reverse().slice(0, 14).map((day) => (
                    <tr key={day.date}>
                      <td>{formatDate(day.date)}</td>
                      <td>{formatCurrency(day.cost_usd)}</td>
                      <td>{day.analyze_calls || 0}</td>
                      <td>{day.chat_calls}</td>
                      <td>{day.pitch_calls}</td>
                      <td>{day.calculations}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        </div>
      )}

      {/* Usage Tab */}
      {activeTab === 'usage' && (
        <div className="admin-content">
          {/* Usage by Endpoint Chart */}
          <section className="admin-section">
            <h2>Usage by Feature</h2>
            <div className="admin-chart-container">
              <ResponsiveContainer width="100%" height={300}>
                <BarChart
                  data={[
                    { name: 'Calculate', count: byEndpoint.calculate?.count || 0, cost: 0 },
                    { name: 'Analyze', count: byEndpoint.analyze?.count || 0, cost: byEndpoint.analyze?.cost_usd || 0 },
                    { name: 'Chat', count: byEndpoint.chat?.count || 0, cost: byEndpoint.chat?.cost_usd || 0 },
                    { name: 'Pitch', count: byEndpoint.pitch?.count || 0, cost: byEndpoint.pitch?.cost_usd || 0 },
                  ]}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="name" stroke="#64748b" fontSize={12} />
                  <YAxis yAxisId="left" stroke="#64748b" fontSize={12} />
                  <YAxis yAxisId="right" orientation="right" stroke="#64748b" fontSize={12} tickFormatter={(v) => `$${v.toFixed(2)}`} />
                  <Tooltip />
                  <Legend />
                  <Bar yAxisId="left" dataKey="count" fill="#3b82f6" name="Count" />
                  <Bar yAxisId="right" dataKey="cost" fill="#10b981" name="Cost ($)" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </section>

          {/* Endpoint Details */}
          <section className="admin-section">
            <h2>Endpoint Performance</h2>
            <div className="admin-table-container">
              <table className="admin-table">
                <thead>
                  <tr>
                    <th>Endpoint</th>
                    <th>Count</th>
                    <th>Cost</th>
                    <th>Avg Response</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td>/calculate</td>
                    <td>{byEndpoint.calculate?.count || 0}</td>
                    <td>$0.00</td>
                    <td>{byEndpoint.calculate?.avg_response_ms || 0}ms</td>
                  </tr>
                  <tr>
                    <td>/analyze</td>
                    <td>{byEndpoint.analyze?.count || 0}</td>
                    <td>{formatCurrency(byEndpoint.analyze?.cost_usd || 0)}</td>
                    <td>{byEndpoint.analyze?.avg_response_ms || 0}ms</td>
                  </tr>
                  <tr>
                    <td>/chat</td>
                    <td>{byEndpoint.chat?.count || 0}</td>
                    <td>{formatCurrency(byEndpoint.chat?.cost_usd || 0)}</td>
                    <td>{byEndpoint.chat?.avg_response_ms || 0}ms</td>
                  </tr>
                  <tr>
                    <td>/pitch</td>
                    <td>{byEndpoint.pitch?.count || 0}</td>
                    <td>{formatCurrency(byEndpoint.pitch?.cost_usd || 0)}</td>
                    <td>{byEndpoint.pitch?.avg_response_ms || 0}ms</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </section>

          {/* Session Stats */}
          <section className="admin-section">
            <h2>Session Activity</h2>
            <div className="admin-stat-grid">
              <StatCard label="Today" value={sessions.today || 0} />
              <StatCard label="This Week" value={sessions.week || 0} />
              <StatCard label="This Month" value={sessions.month || 0} />
              <StatCard label="All Time" value={sessions.total || 0} />
            </div>
          </section>
        </div>
      )}

      {/* Errors Tab */}
      {activeTab === 'errors' && (
        <div className="admin-content">
          <section className="admin-section">
            <h2>Recent Errors ({errors.length})</h2>
            {errors.length === 0 ? (
              <p className="admin-no-data">No errors recorded</p>
            ) : (
              <div className="admin-table-container">
                <table className="admin-table">
                  <thead>
                    <tr>
                      <th>Time</th>
                      <th>Endpoint</th>
                      <th>Error</th>
                    </tr>
                  </thead>
                  <tbody>
                    {errors.map((err, i) => (
                      <tr key={i}>
                        <td>{err.timestamp ? new Date(err.timestamp).toLocaleString() : 'N/A'}</td>
                        <td>{err.endpoint}</td>
                        <td className="admin-error-cell">{err.error}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        </div>
      )}
    </div>
  )
}

function StatCard({ label, value, subtitle }) {
  return (
    <div className="admin-stat-card">
      <div className="admin-stat-value">{value}</div>
      <div className="admin-stat-label">{label}</div>
      {subtitle && <div className="admin-stat-subtitle">{subtitle}</div>}
    </div>
  )
}

export default AdminDashboard
