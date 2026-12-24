import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { useEffect, useState } from 'react'
import {
  LayoutDashboard, Bot, ClipboardList, Boxes, FileText,
  Activity, Search, Bell, ChevronDown, ArrowUpRight,
  AlertTriangle, ShieldCheck, Gauge, Clock3, Sparkles,
  ArrowRight, CircleCheck, CircleAlert, Database,
  Wrench, TrendingUp, CalendarDays
} from 'lucide-react'

import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid,
  Tooltip, ResponsiveContainer, PieChart, Pie, Cell
} from 'recharts'

import './App.css'


const navigation = [
  { label: 'Overview', icon: LayoutDashboard },
  { label: 'AI Investigation', icon: Bot },
  { label: 'Incidents', icon: ClipboardList },
  { label: 'Batch Impact', icon: Boxes },
  { label: 'Reports', icon: FileText },
  { label: 'Activity Logs', icon: Activity },
]
const API_URL = 'http://127.0.0.1:8000'

async function authenticatedFetch(url, options = {}) {
  const token = localStorage.getItem('qualisense_token')

  return fetch(url, {
    ...options,
    headers: {
      ...options.headers,
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
  })
}
function Login({ onLogin, error ,setError}) {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [loading, setLoading] = useState(false)

  async function handleLogin(e) {
    e.preventDefault()
    setLoading(true)

    try {
 const response = await authenticatedFetch(
  'http://127.0.0.1:8000/api/auth/login',
  {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      email,
      password,
    }),
  }
)

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Login failed')
      }

      onLogin(data.access_token)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="login-page">
      <form className="login-card" onSubmit={handleLogin}>
        <h1>QualiSense<span>.</span></h1>
        <p>QUALITY INTELLIGENCE</p>
        <h2>Welcome Back</h2>
        <p>Sign in to access your dashboard.</p>

        <label>Email</label>
        <input
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          placeholder="Enter admin email"
          required
        />

        <label>Password</label>
        <input
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          placeholder="Enter password"
          required
        />

        {error && <p className="login-error">{error}</p>}

        <button type="submit" disabled={loading}>
          {loading ? 'Signing in...' : 'Sign In'}
        </button>
      </form>
    </div>
  )
}

function App() {
  const [activePage, setActivePage] = useState('Overview')
  const [stats, setStats] = useState(null)
  const [apiError, setApiError] = useState('')
  const [isLoggedIn, setIsLoggedIn] = useState(
  Boolean(localStorage.getItem('qualisense_token'))
)
const [loginError, setLoginError] = useState('')

    useEffect(() => {
    if (!isLoggedIn) return

    authenticatedFetch('http://127.0.0.1:8000/api/dashboard/stats')
      .then((response) => {
        if (!response.ok) {
          throw new Error('API request failed')
        }
        return response.json()
      })
      .then((result) => {
        setStats(result.data)
        setApiError('')
      })
      .catch(() => {
        setApiError('Unable to connect to backend API')
      })
  }, [isLoggedIn])
  function handleLogin(token) {
    localStorage.setItem('qualisense_token', token)
    setIsLoggedIn(true)
    setLoginError('')
  }

  function handleLogout() {
    localStorage.removeItem('qualisense_token')
    setIsLoggedIn(false)
    setActivePage('Overview')
    setStats(null)
  }
  if (!isLoggedIn) {
    return (
      <Login
        onLogin={handleLogin}
        error={loginError}
        setError={setLoginError}
      />
    )
  }

  return (
    <div className="app-layout">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">
            <ShieldCheck size={23} />
          </div>
          <div>
            <h2>QualiSense<span>.</span></h2>
            <p>QUALITY INTELLIGENCE</p>
          </div>
        </div>

        <div className="workspace-label">WORKSPACE</div>

        <nav className="navigation">
          {navigation.map(({ label, icon: Icon }) => (
            <button
              key={label}
              className={`nav-item ${activePage === label ? 'active' : ''}`}
              onClick={() => setActivePage(label)}
            >
              <Icon size={18} strokeWidth={1.8} />
              <span>{label}</span>
              {label === 'Incidents' && (
                <span className="nav-count">10</span>
              )}
            </button>
          ))}
        </nav>

        <div className="sidebar-spacer" />

        <div className="sidebar-system">
          <div className="system-indicator">
            <span /> System operational
          </div>
          <p>AI ENGINE</p>
          <strong>
            <span className="online-dot" /> Sarvam + LangGraph
          </strong>
        </div>

        <div className="profile">
          <div className="profile-avatar">QA</div>
          <div className="profile-info">
            <strong>Quality Admin</strong>
            <small>Quality Manager</small>
          </div>
          <ChevronDown size={15} />
        </div>
      </aside>
<main className="main-content">
<header className="topbar">
  <div className="breadcrumb">
    Quality Management <span>/</span> {activePage}
  </div>

  <div className="topbar-actions">
    <button className="logout-button" onClick={handleLogout}>
      Logout
    </button>
  </div>
</header>

        {apiError && (
          <div className="module-placeholder">
            <p>{apiError}. Please check that the backend server is running.</p>
          </div>
        )}

        {activePage === 'Overview' ? (
  		<Overview onNavigate={setActivePage} stats={stats} />
	) : activePage === 'AI Investigation' ? (
    		<AIInvestigation />
	) : activePage === 'Incidents' ? (
  		<Incidents />
	) : activePage === 'Batch Impact' ? (
    		<BatchImpact />
	) : activePage === 'Reports' ? (
    		<Reports />
	) : activePage === 'Activity Logs' ? (
  		<ActivityLogs />
	) : (
          <div className="module-placeholder">
            <div className="module-placeholder-icon">
              <Sparkles size={25} />
            </div>
            <h2>{activePage}</h2>
            <p>
              This module will be connected to live backend data
              in the next implementation step.
            </p>
            <button onClick={() => setActivePage('Overview')}>
              Back to overview <ArrowRight size={15} />
            </button>
          </div>
        )}
      </main>
    </div>
  )
}

function AIInvestigation() {
  const [message, setMessage] = useState('')
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)
  const [latestReport, setLatestReport] = useState('')
  const [latestGaugeId, setLatestGaugeId] = useState('G001')
  const [showResults, setShowResults] = useState(false)

  const cleanReport = (latestReport || '').replace(/[*_`\\]/g, '')

  const summary = {
    total: Number(cleanReport.match(/Total Inspections:\s*(\d+)/i)?.[1] || 0),
    failed: Number(cleanReport.match(/Failed Inspections:\s*(\d+)/i)?.[1] || 0),
    passed: Number(cleanReport.match(/Passed Inspections:\s*(\d+)/i)?.[1] || 0),
    batches: Number(cleanReport.match(/Potentially Affected Batches:\s*(\d+)/i)?.[1] || 0),
    risk: cleanReport.match(/Risk Level:\s*([A-Z]+)/i)?.[1] || 'UNKNOWN',
  }


  const sendMessage = async (text = message) => {
    if (!text.trim() || loading) return

    const userMessage = text.trim()
    const gaugeMatch = userMessage.match(/\bG\d{3,}\b/i)

    if (gaugeMatch) {
      setLatestGaugeId(gaugeMatch[0].toUpperCase())
    }

    setMessages((previous) => [
      ...previous,
      { role: 'user', content: userMessage },
    ])

    setMessage('')
    setLoading(true)

    try {
      const response = await fetch(
        'http://127.0.0.1:8000/api/agent/chat',
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({ message: userMessage }),
        }
      )

      const result = await response.json()

      if (!response.ok || result.status !== 'success') {
        throw new Error(result.message || 'Agent request failed')
      }

      const report = result.agent_response

      setLatestReport(report)
      setMessages((previous) => [
        ...previous,
        { role: 'assistant', content: report },
      ])
      setShowResults(true)

    } catch (error) {
      setMessages((previous) => [
        ...previous,
        {
          role: 'assistant',
          content: `Error: ${error.message}`,
        },
      ])
    } finally {
      setLoading(false)
    }
  }

  // Professional Investigation Results View
  if (showResults && latestReport) {
    return (
      <div className="dashboard">
        <section className="page-heading">
          <div>
            <div className="eyebrow">QUALITY INTELLIGENCE</div>
            <h1>Investigation Results</h1>
            <p>
              AI-generated quality investigation and findings.
            </p>
          </div>

          <button
            className="text-action"
            onClick={() => setShowResults(false)}
          >
            Back to AI Chat
          </button>
        </section>

        <div className="surface" style={{ padding: '28px' }}>
          <div className="eyebrow">
            INVESTIGATION REPORT · {latestGaugeId}
          </div>
	<div className="investigation-summary-grid">
  <div className="summary-card">
    <span>Total Inspections</span>
    <strong>{summary.total}</strong>
  </div>

  <div className="summary-card">
    <span>Failed</span>
    <strong className="failed-value">{summary.failed}</strong>
  </div>

  <div className="summary-card">
    <span>Passed</span>
    <strong className="passed-value">{summary.passed}</strong>
  </div>

  <div className="summary-card">
    <span>Potentially Affected Batches</span>
    <strong>{summary.batches}</strong>
  </div>

  <div className="summary-card risk-summary">
    <span>Risk Level</span>
    <strong className="risk-value">{summary.risk}</strong>
  </div>
</div>
          <div className="investigation-result">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>
  		{latestReport.replace(/\\\|/g, '|')}
	    </ReactMarkdown>
          </div>

          <div
            style={{
              display: 'flex',
              gap: '12px',
              flexWrap: 'wrap',
              marginTop: '28px',
              paddingTop: '20px',
              borderTop: '1px solid #e5e9f0',
            }}
          >
            <button
              className="primary-button"
              onClick={() =>
                window.open(
                  `http://127.0.0.1:8000/api/reports/${latestGaugeId}/pdf`,
                  '_blank'
                )
              }
            >
              Download PDF Report
            </button>

            <button
              className="text-action"
              onClick={() => setShowResults(false)}
            >
              Continue Investigation
            </button>
          </div>

          <p style={{
            marginTop: '20px',
            color: '#778397',
            fontSize: '12px'
          }}>
            Demo data · Findings require human quality manager verification.
          </p>
        </div>
      </div>
    )
  }

  // AI Investigation Chat View
  return (
    <div className="dashboard">
      <section className="page-heading">
        <div>
          <div className="eyebrow">AI QUALITY INVESTIGATION</div>
          <h1>Investigation Workspace</h1>
          <p>
            Investigate manufacturing quality incidents using AI.
          </p>
        </div>
      </section>

      <div className="surface" style={{ padding: '24px', minHeight: '500px' }}>
        <h3>Quality Investigation Agent</h3>
        <p>Powered by Sarvam LLM + LangGraph + Python tools</p>

        <div style={{
          margin: '24px 0',
          display: 'flex',
          flexWrap: 'wrap',
          gap: '10px'
        }}>
          {[
            'Show gauge G001 history',
            'Assess risk of gauge G001',
            'Which batches are potentially affected by G001?',
            'Generate complete investigation report for gauge G001',
          ].map((prompt) => (
            <button
              key={prompt}
              className="text-action"
              disabled={loading}
              onClick={() => sendMessage(prompt)}
            >
              {prompt}
            </button>
          ))}
        </div>

        <div style={{
          minHeight: '250px',
          maxHeight: '420px',
          overflowY: 'auto',
          padding: '16px',
          background: '#f5f7fb',
          borderRadius: '10px',
        }}>
          {messages.length === 0 && (
            <p>
              Start by asking a question about a gauge or quality incident.
            </p>
          )}

          {messages.map((item, index) => (
            <div
              key={index}
              style={{
                marginBottom: '16px',
                padding: '12px',
                borderRadius: '8px',
                background: item.role === 'user' ? '#e5efff' : '#ffffff',
              }}
            >
              <strong>
                {item.role === 'user' ? 'You' : 'AI Agent'}
              </strong>

              <p style={{
                whiteSpace: 'pre-wrap',
                marginBottom: 0
              }}>
                {item.content}
              </p>
            </div>
          ))}

          {loading && <p>AI Agent is investigating...</p>}
        </div>

        <form
          onSubmit={(event) => {
            event.preventDefault()
            sendMessage()
          }}
          style={{
            display: 'flex',
            gap: '10px',
            marginTop: '18px'
          }}
        >
          <input
            value={message}
            onChange={(event) => setMessage(event.target.value)}
            placeholder="Ask about gauge G001..."
            disabled={loading}
            style={{
              flex: 1,
              minWidth: 0,
              padding: '13px',
              border: '1px solid #dce2eb',
              borderRadius: '8px',
            }}
          />

          <button
            type="submit"
            className="primary-button"
            disabled={loading || !message.trim()}
          >
            {loading ? 'Thinking...' : 'Send'}
          </button>
        </form>
      </div>
    </div>
  )
}

function Overview({ onNavigate, stats }) {
// Illustrative trend data only — not actual historical database records
const [trendData, setTrendData] = useState([])
const [gauges, setGauges] = useState([])
const [gaugeSearch, setGaugeSearch] = useState('')
const [statusFilter, setStatusFilter] = useState('ALL')
const [currentPage, setCurrentPage] = useState(1)
const pageSize = 5
const [selectedGaugeId, setSelectedGaugeId] = useState('G001')
const [gaugeSummary, setGaugeSummary] = useState(null)

useEffect(() => {
  authenticatedFetch(`http://127.0.0.1:8000/api/gauges/${selectedGaugeId}/summary`)
    .then((res) => {
      if (!res.ok) throw new Error('Gauge summary not found')
      return res.json()
    })
    .then((data) => setGaugeSummary(data))
    .catch((err) => {
      console.error('Gauge summary error:', err)
      setGaugeSummary(null)
    })
}, [selectedGaugeId])

useEffect(() => {
  authenticatedFetch('http://127.0.0.1:8000/api/gauges')
    .then((res) => res.json())
    .then((data) => setGauges(data))
    .catch((err) => console.error('Gauge API error:', err))
}, [])

const filteredGauges = gauges.filter((gauge) => {
  const matchesSearch =
    gauge.gauge_id.toLowerCase().includes(gaugeSearch.toLowerCase()) ||
    gauge.gauge_name.toLowerCase().includes(gaugeSearch.toLowerCase())

  const matchesStatus =
    statusFilter === 'ALL' || gauge.status === statusFilter

  return matchesSearch && matchesStatus
})
const totalPages = Math.ceil(filteredGauges.length / pageSize)

const paginatedGauges = filteredGauges.slice(
  (currentPage - 1) * pageSize,
  currentPage * pageSize
)

useEffect(() => {
  authenticatedFetch('http://127.0.0.1:8000/api/dashboard/inspection-trends')
    .then((res) => res.json())
    .then((data) => {
      const formattedData = data.trends.map((item) => ({
        day: item.inspection_date.slice(5),
        pass: item.passed,
        fail: item.failed,
      }))
      setTrendData(formattedData)
      console.log('API TREND DATA:', formattedData)
    })
    .catch((err) => console.error('Trend API error:', err))
}, [])
  const inspectionData = [
    {
      name: 'Passed',
      value: stats?.inspections.passed ?? 0,
      color: '#16a37a',
    },
    {
      name: 'Failed',
      value: stats?.inspections.failed ?? 0,
      color: '#e16b58',
    },
  ]

  return (
    <div className="dashboard">
      <section className="page-heading">
        <div>
          <div className="eyebrow">
            MANUFACTURING QUALITY / CONTROL CENTER
          </div>
          <h1>Quality Overview</h1>
          <p>
            Monitor inspection performance, gauge health and quality incidents.
          </p>
        </div>

        <button
          className="primary-button"
          onClick={() => onNavigate('AI Investigation')}
        >
          <Sparkles size={16} /> New investigation
        </button>
      </section>

      <section className="stats-grid">
        <StatCard
          icon={Gauge}
          label="Total gauges"
          value={stats?.gauges.total ?? '—'}
          detail="Registered instruments"
          tone="blue"
        />

        <StatCard
          icon={AlertTriangle}
          label="Out of tolerance"
          value={stats?.gauges.out_of_tolerance ?? '—'}
          detail="Requires attention"
          tone="red"
        />

        <StatCard
          icon={Clock3}
          label="Calibration due"
          value={stats?.gauges.calibration_due ?? '—'}
          detail="Upcoming calibration"
          tone="amber"
        />

        <StatCard
          icon={ClipboardList}
          label="Total inspections"
          value={stats?.inspections.total?.toLocaleString() ?? '—'}
          detail="Recorded inspection data"
          tone="green"
        />
      </section>

      <section className="analytics-grid">
        <div className="surface trend-panel">
          <div className="surface-heading">
            <div>
              <h3>Inspection performance</h3>
              <p>Daily pass and fail inspection records</p>
            </div>
            <span className="period-tag">LAST 7 DAYS</span>
          </div>

          <div className="chart-legend">
            <span><i className="legend-pass" /> Passed</span>
            <span><i className="legend-fail" /> Failed</span>
          </div>

          <div className="trend-chart">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart
                data={trendData}
                margin={{ top: 12, right: 8, left: -20, bottom: 0 }}
              >
                <defs>
                  <linearGradient
                    id="passGradient"
                    x1="0"
                    y1="0"
                    x2="0"
                    y2="1"
                  >
                    <stop offset="0%" stopColor="#16a37a" stopOpacity={0.18} />
                    <stop offset="95%" stopColor="#16a37a" stopOpacity={0} />
                  </linearGradient>

                  <linearGradient
                    id="failGradient"
                    x1="0"
                    y1="0"
                    x2="0"
                    y2="1"
                  >
                    <stop offset="0%" stopColor="#e16b58" stopOpacity={0.15} />
                    <stop offset="95%" stopColor="#e16b58" stopOpacity={0} />
                  </linearGradient>
                </defs>

                <CartesianGrid stroke="#edf1f5" vertical={false} />

                <XAxis
                  dataKey="day"
                  tick={{ fontSize: 10, fill: '#8994a5' }}
                  axisLine={false}
                  tickLine={false}
                />

                <YAxis
                  tick={{ fontSize: 10, fill: '#8994a5' }}
                  axisLine={false}
                  tickLine={false}
                />

                <Tooltip />

                <Area
                  type="monotone"
                  dataKey="pass"
                  name="Passed"
                  stroke="#16a37a"
                  strokeWidth={2.5}
                  fill="url(#passGradient)"
                />

                <Area
                  type="monotone"
                  dataKey="fail"
                  name="Failed"
                  stroke="#e16b58"
                  strokeWidth={2.5}
                  fill="url(#failGradient)"
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>

          <div className="chart-footnote">
            <span className="trend-up">
              <TrendingUp size={14} /> Inspection analytics
            </span>
            <span>Live inspection records from SQLite database</span>
          </div>
        </div>

        <div className="surface distribution-panel">
          <div className="surface-heading">
            <div>
              <h3>Inspection distribution</h3>
              <p>Overall recorded results</p>
            </div>
          </div>

          <div className="distribution-chart">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={inspectionData}
                  dataKey="value"
                  innerRadius={65}
                  outerRadius={88}
                  paddingAngle={3}
                  stroke="none"
                >
                  {inspectionData.map((entry) => (
                    <Cell key={entry.name} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>

            <div className="donut-center">
              <strong>
                {stats?.inspections.total?.toLocaleString() ?? '—'}
              </strong>
              <span>Inspections</span>
            </div>
          </div>

          <div className="distribution-legend">
            <div>
              <span><i className="legend-pass" /> Passed</span>
              <strong>
                {stats?.inspections.passed ?? '—'}
                <small>
                  {stats?.inspections.total
                    ? `${Math.round(
                        (stats.inspections.passed /
                          stats.inspections.total) * 100
                      )}%`
                    : '—'}
                </small>
              </strong>
            </div>

            <div>
              <span><i className="legend-fail" /> Failed</span>
              <strong>
                {stats?.inspections.failed ?? '—'}
                <small>
                  {stats?.inspections.total
                    ? `${Math.round(
                        (stats.inspections.failed /
                          stats.inspections.total) * 100
                      )}%`
                    : '—'}
                </small>
              </strong>
            </div>
          </div>

          <p className="chart-disclaimer">
            Distribution from the demo database.
          </p>
        </div>
      </section>

      <section className="lower-grid">
        
<div className="surface incident-panel">
  <div className="surface-heading">
    <div>
      <h3>Selected Gauge</h3>
      <p>Live inspection summary from database</p>
    </div>
    <span className="severity-badge">
      {gaugeSummary?.gauge.status === 'OUT_OF_TOLERANCE'
        ? 'HIGH RISK'
        : gaugeSummary?.gauge.status === 'CALIBRATION_DUE'
        ? 'CALIBRATION DUE'
        : 'ACTIVE'}
    </span>
  </div>

  <div className="incident-identity">
    <div className="gauge-symbol">
      <Gauge size={22} />
    </div>
    <div>
      <strong>
        {gaugeSummary
          ? `${gaugeSummary.gauge.gauge_id} · ${gaugeSummary.gauge.gauge_name}`
          : 'Loading gauge...'}
      </strong>
      <small>
        {gaugeSummary?.gauge.status?.replaceAll('_', ' ') || 'LOADING'}
      </small>
    </div>
    <ArrowUpRight size={17} className="incident-arrow" />
  </div>

  <div className="incident-stats">
    <div>
      <strong>{gaugeSummary?.inspections.total ?? '—'}</strong>
      <span>Inspections</span>
    </div>
    <div>
      <strong className="text-red">
        {gaugeSummary?.inspections.failed ?? '—'}
      </strong>
      <span>Failed</span>
    </div>
    <div>
      <strong>{gaugeSummary?.inspections.batches ?? '—'}</strong>
      <span>Potential batches</span>
    </div>
  </div>

  <div className="incident-note">
    <CircleAlert size={15} />
    Investigation required · Human review pending
  </div>

  

<button
  className="text-action"
  onClick={() => onNavigate('AI Investigation')}
>
  Investigate incident <ArrowRight size={15} />
</button>


</div>


        <div className="surface agent-panel">
          <div className="agent-topline">
            <div className="agent-symbol">
              <Sparkles size={19} />
            </div>
            <span className="agent-live">
              <i /> ENGINE CONNECTED
            </span>
          </div>

          <div className="eyebrow">INTELLIGENT INVESTIGATION</div>
          <h3>Quality Investigation Agent</h3>
          <p>
            LLM-powered orchestration with real Python tools for gauge history,
            batch traceability, risk analysis and report generation.
          </p>

          <div className="agent-stack">
            <span><Bot size={13} /> Sarvam LLM</span>
            <span><Wrench size={13} /> 5 Python tools</span>
            <span><Database size={13} /> SQLite evidence</span>
          </div>

          <button
            className="agent-button"
            onClick={() => onNavigate('AI Investigation')}
          >
            Open AI workspace <ArrowRight size={15} />
          </button>
        </div>
      </section>

	<section className="surface gauges-panel">
  <div className="surface-heading">
    <div>
      <h3>All Registered Gauges</h3>
      <p>Monitor gauge status and calibration records</p>
    </div>
    <span className="period-tag">{gauges.length} GAUGES</span>
  </div>


  <div className="gauge-controls">
    <input
      type="text"
      placeholder="Search gauge ID or name..."
      value={gaugeSearch}
      onChange={(e) => {
        setGaugeSearch(e.target.value)
        setCurrentPage(1)
      }}
    />

    <select
      value={statusFilter}
      onChange={(e) => {
        setStatusFilter(e.target.value)
        setCurrentPage(1)
      }}
    >
      <option value="ALL">All Status</option>
      <option value="OUT_OF_TOLERANCE">Out of Tolerance</option>
      <option value="CALIBRATION_DUE">Calibration Due</option>
      <option value="ACTIVE">Active</option>
    </select>
  </div>


  <div className="gauge-table-wrapper">
    <table className="gauge-table">
      <thead>
        <tr>
          <th>Gauge ID</th>
          <th>Gauge Name</th>
          <th>Last Calibration</th>
          <th>Next Due</th>
          <th>Status</th>
          <th>Action</th>
        </tr>
      </thead>

      <tbody>
        {paginatedGauges.map((gauge) => (
          <tr key={gauge.gauge_id}>
            <td><strong>{gauge.gauge_id}</strong></td>
            <td>{gauge.gauge_name}</td>
            <td>{gauge.calibration_date}</td>
            <td>{gauge.next_calibration_due}</td>
            <td>
              <span className={`gauge-status ${gauge.status.toLowerCase()}`}>
                {gauge.status.replaceAll('_', ' ')}
              </span>
            </td>
            <td>
              <button
  className="text-action"
  onClick={() => setSelectedGaugeId(gauge.gauge_id)}
>
  View Details →
</button>
            </td>
          </tr>
        ))}

        {filteredGauges.length === 0 && (
          <tr>
            <td colSpan="6">No gauges found.</td>
          </tr>
        )}
      </tbody>
    </table>
  </div>

<div className="gauge-pagination">
  <button
    disabled={currentPage === 1}
    onClick={() => setCurrentPage((page) => page - 1)}
  >
    Previous
  </button>

  {Array.from({ length: totalPages }, (_, index) => index + 1).map((page) => (
    <button
      key={page}
      className={currentPage === page ? 'active' : ''}
      onClick={() => setCurrentPage(page)}
    >
      {page}
    </button>
  ))}

  <button
    disabled={currentPage === totalPages || totalPages === 0}
    onClick={() => setCurrentPage((page) => page + 1)}
  >
    Next
  </button>
</div>
</section>

      <footer className="dashboard-footer">
        <span>QUALISENSE QUALITY INTELLIGENCE</span>
        <span>
          Demo environment · Sample gauge and batch records require human verification
        </span>
      </footer>
    </div>
  )
}

function StatCard({ icon: Icon, label, value, detail, tone }) {
  return (
    <div className="stat-card">
      <div className={`stat-icon ${tone}`}>
        <Icon size={20} />
      </div>

      <div className="stat-content">
        <span className="stat-label">{label}</span>
        <strong className="stat-value">{value}</strong>
        <small className="stat-detail">{detail}</small>
      </div>
    </div>
  )
}




function Reports() {
  const downloadReport = () => {
    window.open(
      'http://127.0.0.1:8000/api/reports/G001/pdf',
      '_blank'
    )
  }

  return (
    <div className="dashboard">
      <section className="page-heading">
        <div>
          <div className="eyebrow">QUALITY DOCUMENTATION</div>
          <h1>Investigation Reports</h1>
          <p>View and download generated quality investigation reports.</p>
        </div>
      </section>

      <div className="surface" style={{ padding: '24px' }}>
        <h3>Generated Reports</h3>

        <div style={{ padding: '20px 0' }}>
          <strong>G001 – Digital Micrometer</strong>
          <p>Investigation Report · PDF</p>
          <small>Risk Level: HIGH</small>

          <div style={{ marginTop: '20px' }}>
            <button className="primary-button" onClick={downloadReport}>
              Download PDF
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}
function BatchImpact() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    authenticatedFetch('http://127.0.0.1:8000/api/batch-impact/G001')
      .then((response) => {
        if (!response.ok) throw new Error('Unable to load batch data')
        return response.json()
      })
      .then((result) => setData(result))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <div className="dashboard">Loading batch data...</div>
  if (error) return <div className="dashboard">Error: {error}</div>

  return (
    <div className="dashboard">
      <section className="page-heading">
        <div>
          <div className="eyebrow">MANUFACTURING QUALITY</div>
          <h1>Batch Impact Analysis</h1>
          <p>Potentially affected production batches linked to gauge G001.</p>
        </div>
      </section>

      <div className="stats-grid">
        <div className="surface stat-card">
          <div className="stat-content">
            <span className="stat-label">Total Inspections</span>
            <strong className="stat-value">{data.total_inspections}</strong>
          </div>
        </div>

        <div className="surface stat-card">
          <div className="stat-content">
            <span className="stat-label">Potentially Affected Batches</span>
            <strong className="stat-value">{data.potentially_affected_batches}</strong>
          </div>
        </div>
      </div>

      <div className="surface" style={{ padding: '24px', marginTop: '20px' }}>
        <h3>Inspection Records – G001</h3>

        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', marginTop: '18px' }}>
            <thead>
              <tr>
                {['Batch', 'Product', 'Measured', 'Reference', 'Result', 'Production Status'].map((heading) => (
                  <th key={heading} style={{ textAlign: 'left', padding: '12px', borderBottom: '1px solid #e5e7eb' }}>
                    {heading}
                  </th>
                ))}
              </tr>
            </thead>

            <tbody>
              {data.inspection_records.map((record) => (
                <tr key={record.inspection_id}>
                  <td style={{ padding: '12px', borderBottom: '1px solid #eee' }}>{record.batch_id}</td>
                  <td style={{ padding: '12px', borderBottom: '1px solid #eee' }}>{record.product_name}</td>
                  <td style={{ padding: '12px', borderBottom: '1px solid #eee' }}>{record.measured_value}</td>
                  <td style={{ padding: '12px', borderBottom: '1px solid #eee' }}>{record.reference_value}</td>
                  <td style={{ padding: '12px', borderBottom: '1px solid #eee' }}>{record.result}</td>
                  <td style={{ padding: '12px', borderBottom: '1px solid #eee' }}>{record.production_status}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <p style={{ marginTop: '18px', color: '#8a6b35' }}>
          Demo data: All listed batches require quality-team review. They are not confirmed defective.
        </p>
      </div>
    </div>
  )
}
function Incidents() {
  const [incidents, setIncidents] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    authenticatedFetch('http://127.0.0.1:8000/api/incidents')
      .then((res) => {
        if (!res.ok) throw new Error('Unable to load incidents')
        return res.json()
      })
      .then((data) => setIncidents(data.incidents))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <div className="dashboard">Loading incidents...</div>
  if (error) return <div className="dashboard">{error}</div>

  return (
    <div className="dashboard">
      <section className="page-heading">
        <div>
          <div className="eyebrow">QUALITY MANAGEMENT</div>
          <h1>Incident Management</h1>
          <p>Gauges requiring quality-team investigation.</p>
        </div>
      </section>

      <div className="surface" style={{ padding: '24px' }}>
        <h3>Out-of-tolerance gauges ({incidents.length})</h3>
        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse' }}>
            <thead>
              <tr>
                {['Gauge ID', 'Gauge Name', 'Last Calibration', 'Next Due', 'Status'].map((label) => (
                  <th key={label} style={{ textAlign: 'left', padding: '12px', borderBottom: '1px solid #ddd' }}>
                    {label}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {incidents.map((item) => (
                <tr key={item.gauge_id}>
                  <td style={{ padding: '12px' }}>{item.gauge_id}</td>
                  <td style={{ padding: '12px' }}>{item.gauge_name}</td>
                  <td style={{ padding: '12px' }}>{item.calibration_date}</td>
                  <td style={{ padding: '12px' }}>{item.next_calibration_due}</td>
                  <td style={{ padding: '12px', color: '#b45309', fontWeight: 600 }}>
                    Out of tolerance
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p>Demo data · Simulated gauge incidents.</p>
      </div>
    </div>
  )
}
function ActivityLogs() {
  const [logs, setLogs] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    authenticatedFetch('http://127.0.0.1:8000/api/agent/logs')
      .then((res) => {
        if (!res.ok) throw new Error('Unable to load activity logs')
        return res.json()
      })
      .then((data) => setLogs(data.logs))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <div className="dashboard">Loading activity logs...</div>
  if (error) return <div className="dashboard">{error}</div>

  return (
    <div className="dashboard">
      <section className="page-heading">
        <div>
          <div className="eyebrow">AI SYSTEM MONITORING</div>
          <h1>Agent Activity Logs</h1>
          <p>Monitor AI agent queries and tool execution history.</p>
        </div>
      </section>

      <div className="surface" style={{ padding: '24px' }}>
        <h3>Recent Executions ({logs.length})</h3>
        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', marginTop: '18px' }}>
            <thead>
              <tr>
                {['Query', 'Tool', 'Status', 'Execution Time'].map((heading) => (
                  <th key={heading} style={{ textAlign: 'left', padding: '12px', borderBottom: '1px solid #ddd' }}>
                    {heading}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {logs.map((log) => (
                <tr key={log.log_id}>
                  <td style={{ padding: '12px', borderBottom: '1px solid #eee' }}>{log.user_query}</td>
                  <td style={{ padding: '12px', borderBottom: '1px solid #eee' }}>{log.tool_name}</td>
                  <td style={{ padding: '12px', borderBottom: '1px solid #eee' }}>{log.execution_status}</td>
                  <td style={{ padding: '12px', borderBottom: '1px solid #eee' }}>{log.execution_time}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
export default App
