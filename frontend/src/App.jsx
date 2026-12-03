import { useEffect, useState } from 'react'
import './App.css'

const API = 'http://127.0.0.1:8001/api/v1'

async function request(path, token, options = {}) {
  const response = await fetch(`${API}${path}`, {
    ...options,
    headers: {
      ...(options.body ? { 'Content-Type': 'application/json' } : {}),
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...options.headers,
    },
  })

  const data = response.status === 204 ? null : await response.json().catch(() => null)

  if (!response.ok) {
    throw new Error(data?.detail || `Request failed: HTTP ${response.status}`)
  }

  return data
}

function App() {
  const [token, setToken] = useState(localStorage.getItem('marsai_token') || '')
  const [email, setEmail] = useState('doctor@marsai.example.com')
  const [password, setPassword] = useState('')
  const [page, setPage] = useState('Dashboard')
  const [patients, setPatients] = useState([])
  const [selected, setSelected] = useState(null)
  const [records, setRecords] = useState([])
  const [health, setHealth] = useState('Checking')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [question, setQuestion] = useState('')
  const [answer, setAnswer] = useState(null)
  const [summary, setSummary] = useState(null)
  const [workflow, setWorkflow] = useState(null)
  const [taskType, setTaskType] = useState('full_workflow')
  const [knowledgeQuestion, setKnowledgeQuestion] = useState('Explain hypertension and its general management.')
  const [knowledgeAnswer, setKnowledgeAnswer] = useState(null)

  useEffect(() => {
    fetch('http://127.0.0.1:8001/health')
      .then(r => r.ok ? r.json() : Promise.reject())
      .then(() => setHealth('Online'))
      .catch(() => setHealth('Offline'))
  }, [])

  async function loadPatients(auth = token) {
    const data = await request('/patients/', auth)
    setPatients(Array.isArray(data) ? data : [])
    if (selected) {
      const refreshed = data.find(p => p.id === selected.id)
      if (refreshed) setSelected(refreshed)
    }
  }

  useEffect(() => {
    if (!token) return

    let active = true

    request('/patients/', token)
      .then(data => {
        if (active) setPatients(Array.isArray(data) ? data : [])
      })
      .catch(err => {
        if (active) {
          setError(err.message)
          if (err.message.includes('401')) {
            localStorage.removeItem('marsai_token')
            setToken('')
          }
        }
      })

    return () => {
      active = false
    }
  }, [token])

  async function login(e) {
    e.preventDefault()
    setLoading(true)
    setError('')
    try {
      const data = await request('/auth/login', '', {
        method: 'POST',
        body: JSON.stringify({ email, password }),
      })
      const jwt = data.access_token
      if (!jwt) throw new Error('Login response did not contain an access token.')
      localStorage.setItem('marsai_token', jwt)
      setToken(jwt)
      setPassword('')
      setNotice('Successfully authenticated.')
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  function logout() {
    localStorage.removeItem('marsai_token')
    setToken('')
    setPatients([])
    setSelected(null)
    setRecords([])
    setAnswer(null)
    setSummary(null)
    setWorkflow(null)
    setError('')
    setNotice('')
  }

  async function runAction(action) {
    setLoading(true)
    setError('')
    setNotice('')
    try {
      await action()
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  async function choosePatient(patient) {
    setSelected(patient)
    setRecords([])
    setAnswer(null)
    setSummary(null)
    setPage('Patient Overview')
    await runAction(async () => {
      const data = await request(`/clinical-records/patient/${patient.id}`, token)
      setRecords(Array.isArray(data) ? data : [])
    })
  }

  async function askPatient(e) {
    e.preventDefault()
    if (!selected || question.trim().length < 3) return
    await runAction(async () => {
      const data = await request(`/patient-chat/${selected.id}/ask`, token, {
        method: 'POST',
        body: JSON.stringify({ question }),
      })
      setAnswer(data)
    })
  }

  async function generateSummary() {
    if (!selected) return
    await runAction(async () => {
      const data = await request(`/clinical-intelligence/patient/${selected.id}/summary`, token, {
        method: 'POST',
      })
      setSummary(data)
    })
  }

  async function askKnowledge(e) {
    e.preventDefault()
    await runAction(async () => {
      const data = await request('/medical-knowledge/ask', token, {
        method: 'POST',
        body: JSON.stringify({ question: knowledgeQuestion, top_k: 3 }),
      })
      setKnowledgeAnswer(data)
    })
  }

  async function runWorkflow(e) {
    e.preventDefault()
    await runAction(async () => {
      const body = { task_type: taskType }
      if (selected) body.patient_id = selected.id
      if (question.trim().length >= 5) body.question = question
      const data = await request('/agentic/workflow', token, {
        method: 'POST',
        body: JSON.stringify(body),
      })
      setWorkflow(data)
    })
  }

  if (!token) {
    return (
      <main className="login-shell">
        <section className="login-card">
          <div className="brand-mark">M</div>
          <p className="eyebrow">AI-POWERED HEALTHCARE INTELLIGENCE</p>
          <h1>MarsAI <span>HealthOS</span></h1>
          <p className="muted">Clinical intelligence. Connected care.</p>
          {error && <div className="alert error">{error}</div>}
          <form onSubmit={login} className="login-form">
            <label>Doctor email</label>
            <input type="email" value={email} onChange={e => setEmail(e.target.value)} required />
            <label>Password</label>
            <input type="password" value={password} onChange={e => setPassword(e.target.value)} required />
            <button className="primary full" disabled={loading}>
              {loading ? 'Authenticating...' : 'Sign in securely'}
            </button>
          </form>
          <div className="login-foot">Authorized clinical personnel only</div>
        </section>
      </main>
    )
  }

  const nav = [
    ['Dashboard', ''],
    ['Patients', ''],
    ['Patient Overview', ''],
    ['AI Patient Chat', ''],
    ['Clinical Summary', ''],
    ['Medical Knowledge', ''],
    ['Agentic Workflows', ''],
  ]

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="side-brand">
          <div className="brand-small">M</div>
          <div><strong>MarsAI</strong><small>HEALTHOS</small></div>
        </div>
        <div className="nav-label">WORKSPACE</div>
        <nav>
          {nav.map(([name, icon]) => (
            <button key={name} className={`nav-item ${page === name ? 'active' : ''}`}
              onClick={() => setPage(name)}>
              <span>{icon}</span>{name}
            </button>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <div className="connection"><i className={health === 'Online' ? 'dot' : 'dot offline'} /> API {health}</div>
          <button className="logout" onClick={logout}> Sign out</button>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div><span className="muted">MarsAI HealthOS / </span><strong>{page}</strong></div>
          <div className="top-user"><span className="avatar">D</span><span>Doctor workspace</span></div>
        </header>

        <section className="content">
          <div className="welcome-row">
            <div>
              <p className="eyebrow">CLINICAL WORKSPACE</p>
              <h1>{page}</h1>
              <p className="muted">AI-powered tools for connected clinical workflows.</p>
            </div>
            {selected && <div className="selected-chip">Patient: {selected.patient_code}</div>}
          </div>

          {error && <div className="alert error">{error}</div>}
          {notice && <div className="alert success">{notice}</div>}
          {loading && <div className="loading-bar">Processing request...</div>}

          {page === 'Dashboard' && (
            <>
              <div className="hero-panel">
                <div><p className="eyebrow">MARS AI CLINICAL INTELLIGENCE</p>
                  <h2>Better context.<br /><span>Smarter clinical workflows.</span></h2>
                  <p>Access patient records, AI-assisted summaries, medical knowledge and multi-agent workflows.</p>
                  <button className="primary" onClick={() => setPage('Patients')}>Open patient directory </button>
                </div>
                <div className="orb"></div>
              </div>
              <div className="stat-grid">
                <Stat label="Accessible patients" value={patients.length} icon="" />
                <Stat label="Selected patient" value={selected ? selected.patient_code : 'None'} icon="" />
                <Stat label="Backend API" value={health} icon="" />
                <Stat label="AI engine" value="Local Ollama" icon="" />
              </div>
              <div className="panel">
                <div className="panel-head"><h3>Recent accessible patients</h3><button className="text-button" onClick={() => setPage('Patients')}>View all </button></div>
                <PatientTable patients={patients.slice(0, 5)} onSelect={choosePatient} />
              </div>
            </>
          )}

          {page === 'Patients' && (
            <div className="panel">
              <div className="panel-head"><div><h3>Patient directory</h3><p className="muted">Patients accessible to your authenticated account.</p></div>
                <button className="secondary" onClick={() => runAction(() => loadPatients())}> Refresh</button></div>
              <PatientTable patients={patients} onSelect={choosePatient} />
            </div>
          )}

          {page === 'Patient Overview' && (
            selected ? <>
              <div className="patient-banner">
                <div className="patient-avatar">{selected.full_name?.charAt(0) || 'P'}</div>
                <div><h2>{selected.full_name}</h2><p>{selected.patient_code}  Patient ID {selected.id}</p></div>
                <div className="patient-meta"><span>Blood group</span><strong>{selected.blood_group || 'Not recorded'}</strong></div>
                <div className="patient-meta"><span>Date of birth</span><strong>{selected.date_of_birth || 'Not recorded'}</strong></div>
              </div>
              <div className="panel">
                <div className="panel-head"><h3>Clinical records</h3><button className="secondary" onClick={() => runAction(async () => setRecords(await request(`/clinical-records/patient/${selected.id}`, token)))}> Refresh</button></div>
                {records.length ? records.map(r => <div className="record" key={r.id}>
                  <div><strong>{r.record_code}</strong><span>{r.record_type}</span></div>
                  <p>{r.chief_complaint || 'No chief complaint documented'}</p>
                  <small>{r.created_at ? new Date(r.created_at).toLocaleString() : ''}</small>
                  <p>{r.clinical_notes || 'No clinical notes documented'}</p>
                  <p><b>Diagnosis:</b> {r.diagnosis || 'Not documented'}</p>
                  <p><b>Plan:</b> {r.treatment_plan || 'Not documented'}</p>
                </div>) : <Empty text="No clinical records returned for this patient." />}
              </div>
            </> : <Empty text="Select a patient from the patient directory." /> 
          )}

          {page === 'AI Patient Chat' && (
            <div className="panel assistant-panel">
              <h3>Patient-specific AI assistant</h3>
              <p className="muted">Ask questions grounded in the selected patient's accessible clinical records.</p>
              <PatientPicker patients={patients} selected={selected} onChange={choosePatient} />
              <form onSubmit={askPatient}>
                <textarea value={question} onChange={e => setQuestion(e.target.value)} placeholder="Ask about documented history, clinical notes or missing information..." />
                <button className="primary" disabled={!selected || loading}>Ask MarsAI </button>
              </form>
              {answer && <Result title="AI response">
                <p>{answer.answer}</p>
                <p><b>Source records:</b> {answer.source_records?.join(', ') || 'No source records returned'}</p>
                <small>Model: {answer.model}</small><p className="disclaimer">{answer.disclaimer}</p>
              </Result>}
            </div>
          )}

          {page === 'Clinical Summary' && (
            <div className="panel assistant-panel">
              <h3>AI clinical summary</h3>
              <p className="muted">Generate an AI-assisted summary from the selected patient's records.</p>
              <PatientPicker patients={patients} selected={selected} onChange={choosePatient} />
              <button className="primary" disabled={!selected || loading} onClick={generateSummary}>Generate clinical summary </button>
              {summary && <Result title={`${summary.patient_name}  ${summary.patient_code}`}>
                <p>{summary.summary}</p><p><b>Records analyzed:</b> {summary.records_analyzed}</p>
                <small>Model: {summary.model}  {summary.generated_at}</small>
                <p className="disclaimer">{summary.disclaimer}</p>
              </Result>}
            </div>
          )}

          {page === 'Medical Knowledge' && (
            <div className="panel assistant-panel">
              <h3>Medical knowledge assistant</h3>
              <p className="muted">Ask questions against the configured medical knowledge base.</p>
              <form onSubmit={askKnowledge}>
                <textarea value={knowledgeQuestion} onChange={e => setKnowledgeQuestion(e.target.value)} />
                <button className="primary" disabled={loading}>Search knowledge base </button>
              </form>
              {knowledgeAnswer && <Result title="Knowledge response"><pre>{JSON.stringify(knowledgeAnswer, null, 2)}</pre></Result>}
              <p className="disclaimer">General knowledge output is not a patient-specific clinical record or a substitute for clinician judgment.</p>
            </div>
          )}

          {page === 'Agentic Workflows' && (
            <div className="panel assistant-panel">
              <h3>LangGraph multi-agent orchestration</h3>
              <p className="muted">Execute an authenticated workflow using the configured supervisor and specialist agents.</p>
              <label>Workflow type</label>
              <select value={taskType} onChange={e => setTaskType(e.target.value)}>
                <option value="patient_lookup">Patient lookup</option>
                <option value="clinical_summary">Clinical summary</option>
                <option value="knowledge_qa">Knowledge Q&amp;A</option>
                <option value="care_coordination">Care coordination</option>
                <option value="full_workflow">Full workflow</option>
              </select>
              <PatientPicker patients={patients} selected={selected} onChange={choosePatient} />
              <form onSubmit={runWorkflow}>
                <textarea value={question} onChange={e => setQuestion(e.target.value)} placeholder="Optional workflow question (minimum 5 characters)" />
                <button className="primary" disabled={loading}>Run agentic workflow </button>
              </form>
              {workflow && <Result title="Workflow output"><pre>{JSON.stringify(workflow, null, 2)}</pre></Result>}
              <p className="disclaimer">AI-generated workflow output requires clinician review. No autonomous diagnosis, prescription or clinical order is authorized.</p>
            </div>
          )}
        </section>
      </main>
    </div>
  )
}

function Stat({ label, value, icon }) {
  return <div className="stat-card"><span>{icon}</span><p>{label}</p><strong>{value}</strong></div>
}

function PatientTable({ patients, onSelect }) {
  if (!patients.length) return <Empty text="No accessible patients returned. Check doctor-to-patient access permissions." />
  return <div className="table-wrap"><table><thead><tr><th>Patient</th><th>Patient code</th><th>DOB</th><th>Blood group</th><th>Action</th></tr></thead>
    <tbody>{patients.map(p => <tr key={p.id}><td><strong>{p.full_name}</strong></td><td>{p.patient_code}</td><td>{p.date_of_birth}</td><td>{p.blood_group || '—'}</td><td><button className="text-button" onClick={() => onSelect(p)}>Open </button></td></tr>)}</tbody>
  </table></div>
}

function PatientPicker({ patients, selected, onChange }) {
  return <div className="picker"><label>Selected patient</label><select value={selected?.id || ''} onChange={e => {
    const patient = patients.find(p => p.id === Number(e.target.value))
    if (patient) onChange(patient)
  }}><option value="">Choose an accessible patient</option>{patients.map(p => <option key={p.id} value={p.id}>{p.full_name}  {p.patient_code}</option>)}</select></div>
}

function Result({ title, children }) {
  return <div className="result-box"><h4>{title}</h4>{children}</div>
}

function Empty({ text }) {
  return <div className="empty-state">{text}</div>
}

export default App
