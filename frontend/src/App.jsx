import React, { useState, useEffect } from 'react'
import axios from 'axios'
import './App.css'

function App() {
  const [symptoms, setSymptoms] = useState([])
  const [selectedSymptom, setSelectedSymptom] = useState('')
  const [severity, setSeverity] = useState('moderate')
  const [duration, setDuration] = useState('acute')
  const [riskFactors, setRiskFactors] = useState([])
  const [ageGroup, setAgeGroup] = useState('young_adult')
  const [diagnosisState, setDiagnosisState] = useState(null)
  const [agentResponse, setAgentResponse] = useState('')
  const [confidence, setConfidence] = useState(0.7)
  const [availableOptions, setAvailableOptions] = useState(null)
  const [backendHealthy, setBackendHealthy] = useState(false)
  const [errorMessage, setErrorMessage] = useState('')
  const [showStateRaw, setShowStateRaw] = useState(false)
  const [showHelp, setShowHelp] = useState(false)
  const [showPlanModal, setShowPlanModal] = useState(false)
  const [resetting, setResetting] = useState(false)
  const [toast, setToast] = useState(null)

  const API_URL = 'http://localhost:8000'

  // Fetch available options and check backend health on load
  useEffect(() => {
    const init = async () => {
      await checkBackend()
      await fetchOptions()
      await fetchState()
    }
    init()

    // Periodically check backend health
    const timer = setInterval(() => {
      checkBackend()
    }, 5000)

    return () => clearInterval(timer)
  }, [])

  const fetchOptions = async () => {
    try {
      const response = await axios.get(`${API_URL}/available-symptoms`, { timeout: 4000 })
      setAvailableOptions(response.data)
      setSelectedSymptom(response.data.categories[0])
      setErrorMessage('')
    } catch (error) {
      console.error('Error fetching options:', error)
      setErrorMessage('Unable to load options from backend. Check server or network.')
    }
  }

  // Show modal explaining constraints (once)
  const [showModal, setShowModal] = useState(false)
  useEffect(() => {
    // show once on first load
    const shown = sessionStorage.getItem('constraints_modal_shown')
    if (!shown) {
      setShowModal(true)
      sessionStorage.setItem('constraints_modal_shown', '1')
    }
  }, [])

  const fetchState = async () => {
    try {
      const response = await axios.get(`${API_URL}/state`, { timeout: 3000 })
      setDiagnosisState(response.data)
      setConfidence(response.data.confidence)
    } catch (error) {
      console.error('Error fetching state:', error)
      // don't override options error message; show generic health false
      setBackendHealthy(false)
    }
  }

  const checkBackend = async () => {
    try {
      const resp = await axios.get(`${API_URL}/health`, { timeout: 2500 })
      if (resp?.data?.status === 'ok') {
        setBackendHealthy(true)
        setErrorMessage('')
        return true
      }
    } catch (err) {
      console.warn('Backend health check failed', err)
    }
    setBackendHealthy(false)
    return false
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    
    if (!selectedSymptom) {
      alert('Please select a symptom')
      return
    }

    try {
      const payload = {
        symptom: selectedSymptom,
        severity: severity,
        duration: duration,
        risk_factors: riskFactors,
        age_group: ageGroup
      }

      const response = await axios.post(`${API_URL}/submit-symptom`, payload)
      
      // Display constrained response (max 120 chars)
      setAgentResponse(response.data.response)
      
      // Update confidence meter
      setConfidence(response.data.confidence)
      
      // Update diagnosis state
      fetchState()  // Refresh state

      // Clear form for next symptom
      setRiskFactors([])
      setSeverity('moderate')

    } catch (error) {
      console.error('Error submitting symptom:', error)
      setAgentResponse('Error: Check console for details')
    }
  }

  const handleCorrection = async () => {
    try {
      const response = await axios.post(`${API_URL}/correct`)
      setAgentResponse(response.data.response)
      setConfidence(response.data.confidence)
      fetchState()  // Refresh state
    } catch (error) {
      console.error('Error correcting:', error)
    }
  }

  // Reset implementation that doesn't rely on a /reset route.
  // It repeatedly calls POST /correct (undo last) until there are no symptoms left.
  const handleReset = async () => {
    const ok = window.confirm('Reset all saved state? This will repeatedly undo the last symptom until cleared. This cannot be undone.')
    if (!ok) return
    setResetting(true)
    setToast(null)
    try {
      // Poll state and call /correct until symptoms array is empty or a safety limit reached
      let attempts = 0
      const maxAttempts = 200
      while (attempts < maxAttempts) {
        const st = await axios.get(`${API_URL}/state`)
        const count = (st?.data?.symptoms || []).length
        if (count === 0) break
        // call correct to remove last symptom
        await axios.post(`${API_URL}/correct`)
        attempts += 1
        // small pause to allow persistence
        await new Promise(r => setTimeout(r, 120))
      }
      // Refresh state and UI
      await fetchState()
  // Ensure UI confidence baseline (frontend side); persisted baseline will be fixed by backend script if needed
  setConfidence(0.7)
  // keep agentResponse empty so the character counter starts at 0 after reset
  setAgentResponse('')
      setShowStateRaw(false)
      setToast({ type: 'success', text: 'All state cleared.' })
      setTimeout(() => setToast(null), 3500)
    } catch (err) {
  console.error('Reset (via correct loop) failed', err)
  // surface error via toast only
      setToast({ type: 'error', text: 'Reset failed — check console.' })
      setTimeout(() => setToast(null), 5000)
    } finally {
      setResetting(false)
    }
  }

  const generatePlanText = () => {
    const symptomsSummary = (diagnosisState?.symptoms?.map(s => `${s.symptom} (${s.severity}, ${s.duration})`).join('; ')) || 'None'
    const differential = (diagnosisState?.symptoms && diagnosisState.symptoms.length > 0 && diagnosisState?.differential && diagnosisState.differential.length > 0) ? diagnosisState.differential.join(', ') : 'None'
    const conf = Math.round((diagnosisState?.confidence ?? confidence) * 100)
    return `Symptom(s): ${symptomsSummary}\nStarted: ${new Date().toLocaleString()}\nSeverity/Duration: see above\nRisk factors: ${(diagnosisState?.symptoms?.flatMap(s=>s.risk_factors).filter(Boolean).join(', ') || 'None')}\n\nAssistant suggestions: ${differential} (confidence: ${conf}%)\n\nImmediate actions taken: ${agentResponse || 'None'}\n\nRed flags to watch for: severe chest pain, sudden severe shortness of breath, fainting, sudden weakness or speech trouble, severe allergic reaction, uncontrolled bleeding. If present, seek emergency care immediately.\n\nNext step: ${conf >= 75 ? 'Consider urgent clinical assessment' : conf >= 40 ? 'Schedule primary care evaluation' : 'Monitor and seek care if symptoms persist or worsen'}`
  }

  const copyPlanToClipboard = async () => {
    const text = generatePlanText()
    try {
      await navigator.clipboard.writeText(text)
      alert('Plan copied to clipboard')
    } catch (err) {
      console.warn('Clipboard failed', err)
      // fallback: open modal where user can copy manually
      setShowPlanModal(true)
    }
  }

  const printPlan = () => {
    const text = generatePlanText()
    const html = `<!doctype html><html><head><meta charset="utf-8"><title>Care Plan</title><style>body{font-family:Inter,Arial,sans-serif;padding:24px;color:#071730}h1{font-size:20px}pre{white-space:pre-wrap;font-size:14px}</style></head><body><h1>MediAssist — Care Plan</h1><pre>${text.replace(/\n/g,'<br/>')}</pre></body></html>`
    const w = window.open('', '_blank')
    if (!w) { alert('Unable to open print window (blocked). Please allow popups or copy the plan.') ; return }
    w.document.open()
    w.document.write(html)
    w.document.close()
    w.focus()
    setTimeout(() => { w.print(); /* w.close(); */ }, 300)
  }

  const toggleRiskFactor = (factor) => {
    setRiskFactors(prev => {
      if (prev.includes(factor)) {
        return prev.filter(f => f !== factor)
      } else if (prev.length < 3) { // Constraint: max 3
        return [...prev, factor]
      } else {
        alert('Maximum 3 risk factors allowed')
        return prev
      }
    })
  }

  const getConfidenceColor = (conf) => {
    if (conf > 0.7) return '#10b981' // green
    if (conf > 0.4) return '#f59e0b' // yellow
    return '#ef4444' // red
  }

  if (!availableOptions) {
    return (
      <div>
        {errorMessage ? (
          <div className="error-banner">
            <div>{errorMessage}</div>
            <div style={{ marginTop: 10 }}>
              <button onClick={() => { setErrorMessage(''); fetchOptions(); checkBackend(); }} className="submit-btn">Retry</button>
            </div>
          </div>
        ) : (
          <div style={{ padding: 40, textAlign: 'center' }}>Loading...</div>
        )}
      </div>
    )
  }

  // Modal component
  const ConstraintsModal = ({ onClose }) => (
    <div style={{ position: 'fixed', inset: 0, background: 'rgba(7,23,48,0.6)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 1200 }}>
      <div style={{ background: 'white', padding: 24, borderRadius: 12, maxWidth: 680, width: '92%' }}>
        <h3 style={{ marginTop: 0 }}>How this assistant helps you</h3>
        <p style={{ color: 'var(--muted)' }}>MediAssist guides you through a short, structured triage flow. Select symptoms and options — the assistant will suggest likely conditions and a confidence score. Use the "Correct Last" button to undo the previous entry.</p>
        <ul style={{ color: 'var(--muted)' }}>
          <li>Fast, focused suggestions — responses are concise and actionable.</li>
          <li>Confidence meter shows how strongly the assistant favors its suggestions.</li>
          <li>Undo the last input anytime with a single click.</li>
        </ul>
        <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 8 }}>
          <button className="correction-btn" onClick={onClose}>Close</button>
        </div>
      </div>
    </div>
  )

  // Care plan modal (printable / copyable)
  const PlanModal = ({ onClose }) => (
    <div style={{ position: 'fixed', inset: 0, background: 'rgba(7,23,48,0.6)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 1250 }}>
      <div style={{ background: 'white', padding: 20, borderRadius: 12, maxWidth: 760, width: '94%' }}>
        <h2 style={{ marginTop: 0 }}>Care Plan — Share or Print</h2>
        <div style={{ marginTop: 8, marginBottom: 12 }}>
          <pre style={{ whiteSpace: 'pre-wrap', fontSize: 14, color: 'var(--navy-700)' }}>{generatePlanText()}</pre>
        </div>
        <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 8 }}>
          <button className="correction-btn" onClick={() => { copyPlanToClipboard(); }}>Copy</button>
          <button className="submit-btn" onClick={() => { printPlan(); }}>Print</button>
          <button className="correction-btn" onClick={onClose}>Close</button>
        </div>
      </div>
    </div>
  )

  return (
    <div className="app-container">
      <header className="app-header">
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', position: 'relative' }}>
          <div style={{ textAlign: 'center' }}>
              <h1 className="brand">MediAssist</h1>
              <p className="subtitle sub">Clinical Triage Companion</p>
            </div>
        </div>
        <p className="lead-description">Add symptoms using the controls on the left. The assistant gives short, prioritized suggestions and a confidence score. Use "Correct Last" to undo your previous input.</p>
        <div style={{ display: 'flex', justifyContent: 'flex-end', padding: '8px 28px 18px 0' }}>
          <div className="health-indicator-small" title={backendHealthy ? 'Backend healthy' : 'Backend unreachable'}>
            <span style={{
              display: 'inline-block',
              width: 8,
              height: 8,
              borderRadius: 6,
              background: backendHealthy ? 'var(--pink-600)' : '#ef4444',
              marginRight: 6
            }}></span>
            <span style={{ color: 'white', fontSize: 12 }}>{backendHealthy ? 'Backend OK' : 'Backend down'}</span>
          </div>
        </div>
      </header>

      <div className="main-content">
        {/* Left Panel: Constrained Inputs */}
        <div className="input-panel">
          <div style={{ display: 'flex', alignItems: 'baseline', justifyContent: 'space-between' }}>
            <h2 style={{ margin: 0 }}>Constrained Symptom Input</h2>
            <div style={{ color: 'var(--muted)', fontSize: 12 }}>Max 3 risk factors • max 120 char responses</div>
          </div>
          <p style={{ color: 'var(--muted)', marginTop: 8, marginBottom: 18 }}>Pick structured options; this reduces ambiguity and keeps the assistant focused on task-relevant outputs.</p>
          
          {/* Symptom Selector (Buttons grid) */}
          <div className="constraint-section">
            <label>Symptom Category (Select one):</label>
            <div className="button-grid">
              {availableOptions.categories.map(cat => (
                <button
                  key={cat}
                  className={`symptom-btn ${selectedSymptom === cat ? 'selected' : ''}`}
                  onClick={() => setSelectedSymptom(cat)}
                  type="button"
                >
                  {cat}
                </button>
              ))}
            </div>
          </div>

          {/* Severity Slider with labels */}
          <div className="constraint-section">
            <label>Severity: {severity}</label>
            <div className="slider-container">
              <input
                type="range"
                min="0"
                max="2"
                value={['mild', 'moderate', 'severe'].indexOf(severity)}
                onChange={(e) => setSeverity(['mild', 'moderate', 'severe'][e.target.value])}
                className="slider"
              />
              <div className="slider-labels">
                <span>Mild</span>
                <span>Moderate</span>
                <span>Severe</span>
              </div>
            </div>
          </div>

          {/* Duration Picker (Radio buttons) */}
          <div className="constraint-section">
            <label>Duration:</label>
            <div className="radio-group">
              {availableOptions.temporal_patterns.map(pattern => (
                <label key={pattern} className="radio-label">
                  <input
                    type="radio"
                    name="duration"
                    value={pattern}
                    checked={duration === pattern}
                    onChange={(e) => setDuration(e.target.value)}
                  />
                  {pattern}
                </label>
              ))}
            </div>
            <div style={{ marginTop: 10, color: 'var(--muted)', fontSize: 13 }}>
              <strong>What these mean:</strong>
              <div style={{ marginTop: 6 }}>
                <strong>Acute</strong>: started recently (hours to days).
              </div>
              <div>
                <strong>Subacute</strong>: days to a few weeks.
              </div>
              <div>
                <strong>Chronic</strong>: symptoms persisting for weeks to months.
              </div>
            </div>
          </div>

          {/* Risk Factors Checklist (Max 3) */}
          <div className="constraint-section">
            <label>Risk Factors (Max 3):</label>
            <div className="checkbox-group">
                  {
                    // Merge backend risk factors with a small curated set for users
                    (() => {
                      const extra = ['immunosuppression','pregnancy','recent_travel','chronic_lung_disease','cancer','asthma','smoker','high_cholesterol']
                      const merged = Array.from(new Set([...(availableOptions.risk_factors || []), ...extra]))
                      const pretty = {
                        smoking: 'Smoking',
                        smoker: 'Current smoker',
                        diabetes: 'Diabetes',
                        hypertension: 'Hypertension',
                        obesity: 'Obesity',
                        family_history: 'Family history of disease',
                        immunosuppression: 'Immunosuppressed',
                        pregnancy: 'Pregnant',
                        recent_travel: 'Recent travel',
                        chronic_lung_disease: 'Chronic lung disease (e.g., COPD/asthma)',
                        cancer: 'Active cancer',
                        asthma: 'Asthma',
                        high_cholesterol: 'High cholesterol'
                      }
                      return merged.map(factor => (
                        <label key={factor} className="checkbox-label">
                          <input
                            type="checkbox"
                            checked={riskFactors.includes(factor)}
                            onChange={() => toggleRiskFactor(factor)}
                            disabled={riskFactors.length >= 3 && !riskFactors.includes(factor)}
                          />
                          {pretty[factor] || factor}
                        </label>
                      ))
                    })()
                  }
            </div>
            <div className="counter">
              Selected: {riskFactors.length}/3
            </div>
          </div>

          {/* Age Group Selector */}
          <div className="constraint-section">
            <label>Age Group:</label>
            <select 
              value={ageGroup} 
              onChange={(e) => setAgeGroup(e.target.value)}
              className="select-input"
            >
              <option value="infant">Infant (0-2)</option>
              <option value="child">Child (3-12)</option>
              <option value="adolescent">Adolescent (13-17)</option>
              <option value="young_adult">Young adult (18-35)</option>
              <option value="mid_adult">Mid adult (36-50)</option>
              <option value="mature_adult">Mature adult (51-64)</option>
              <option value="senior">Senior (65+)</option>
            </select>
            <div style={{ color: 'var(--muted)', fontSize: 12, marginTop: 8 }}>Age groups are split to reflect differences in risk and typical presentations.</div>
          </div>

          {/* Submit + Correction Buttons */}
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
            <button onClick={handleSubmit} className="submit-btn">Add Symptom</button>
            <button onClick={handleCorrection} className="correction-btn">↶ Correct Last</button>
          </div>
        </div>

        {/* Right Panel: Agent Responses and State */}
        <div className="output-panel">
          {/* Confidence Meter */}
          <div className="confidence-section">
            <label>Agent Confidence:</label>
            <div className="confidence-meter">
              <div 
                className="confidence-fill"
                style={{
                  width: `${confidence * 100}%`,
                  backgroundColor: getConfidenceColor(confidence)
                }}
              ></div>
            </div>
            <div className="confidence-value">
              {Math.round(confidence * 100)}%
            </div>
          </div>

          {/* Agent Response (Constrained to 120 chars) */}
          <div className="response-section">
            <label>Agent Response</label>
            <div className="response-box" aria-live="polite">
              <div className="response-text">{agentResponse || <span style={{ color: 'var(--muted)' }}>No response yet — add a symptom to get suggestions.</span>}</div>
              <div className="char-counter">Characters: {agentResponse.length}/120</div>
            </div>
          </div>

          {/* Differential Diagnosis Display */}
          <div className="diagnosis-section">
            <h3 style={{ marginBottom: 8 }}>Differential Diagnosis</h3>
            <p style={{ color: 'var(--muted)', marginTop: 0, marginBottom: 10 }}>Top suggested conditions based on current inputs.</p>
            {(diagnosisState?.symptoms && diagnosisState.symptoms.length > 0 && diagnosisState?.differential?.length > 0) ? (
              <ul className="diagnosis-list">
                {diagnosisState.differential.map((dx, index) => (
                  <li key={index} className="diagnosis-item">{dx}</li>
                ))}
              </ul>
            ) : (
              <p style={{ color: 'var(--muted)' }}>No diagnosis yet. Add symptoms to begin.</p>
            )}
          </div>
          {/* After-diagnosis: Action plan and System State (hidden by default) */}
          <div className="action-plan">
            <h3 style={{ marginTop: 0 }}>After diagnosis — What to do</h3>
            <p style={{ color: 'var(--muted)' }}>Below is a short, clear plan you can share with a clinician or print for your records. It summarizes the assistant's suggestions and next steps.</p>
            <div style={{ display: 'flex', gap: 8, marginTop: 12, marginBottom: 12 }}>
              <button className="submit-btn" onClick={() => setShowPlanModal(true)}>Open Care Plan</button>
              <button className="submit-btn" onClick={printPlan} style={{ background: 'linear-gradient(90deg, #7dd3fc, #60a5fa)', color: '#071730' }}>Print Plan</button>
              <button className="correction-btn" onClick={copyPlanToClipboard}>Copy Plan</button>
            </div>
            <div style={{ borderLeft: '4px solid rgba(11,37,69,0.06)', background: '#fff', padding: 12, borderRadius: 8 }}>
              <strong>Summary:</strong>
              <div style={{ marginTop: 8, color: 'var(--muted)' }}>
                Assistant suggestions: {(diagnosisState?.differential?.length > 0) ? diagnosisState.differential.join(', ') : 'No suggestions yet.'}
              </div>
              <div style={{ marginTop: 8, color: 'var(--muted)' }}>
                Confidence: {Math.round((diagnosisState?.confidence ?? confidence) * 100)}%
              </div>
            </div>
          </div>

          <div className="state-section">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <h3 style={{ margin: 0 }}>System State</h3>
              <div>
                <button className="correction-btn" onClick={() => setShowStateRaw(s => !s)}>{showStateRaw ? 'Hide' : 'Show'} state</button>
              </div>
            </div>
            <p style={{ color: 'var(--muted)', marginTop: 8 }}>Hidden by default to keep the UI clean — enable if you need to review the raw task state.</p>
            {showStateRaw && <pre className="state-display">{JSON.stringify(diagnosisState, null, 2)}</pre>}
          </div>
        </div>
      </div>

      {/* Constraint Info Footer */}
      <footer className="constraint-info">
        <div style={{ maxWidth: 980, margin: '0 auto', display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 12 }}>
          <div style={{ display: 'flex', gap: 12, alignItems: 'center' }}>
            <div style={{ fontWeight: 700, fontSize: 14, color: 'var(--navy-700)' }}>Quick Tips</div>
            <div style={{ color: 'var(--muted)' }}>Select a symptom, choose severity and duration, then tap <strong>Add Symptom</strong>. Use <strong>Correct Last</strong> to undo.</div>
          </div>
          <div style={{ display: 'flex', gap: 10, alignItems: 'center' }}>
            <button className="submit-btn" onClick={() => setShowHelp(true)} style={{ padding: '10px 14px', fontSize: '0.95rem' }}>Open Guided Help</button>
            <button className="correction-btn" onClick={() => setShowStateRaw(s => !s)} style={{ padding: '10px 14px' }}>{showStateRaw ? 'Hide state' : 'Show state'}</button>
            <button onClick={handleReset} disabled={resetting} style={{ padding: '10px 14px', background: resetting ? '#ef9a9a' : '#ef4444', color: 'white', borderRadius: 8, border: 'none' }}>{resetting ? 'Resetting…' : 'Reset All'}</button>
            {toast && (
              <div style={{ marginLeft: 8, padding: '8px 12px', borderRadius: 8, background: toast.type === 'success' ? '#10b981' : '#ef4444', color: 'white', fontWeight: 600 }}>
                {toast.text}
              </div>
            )}
          </div>
        </div>
      </footer>
      {showModal && <ConstraintsModal onClose={() => setShowModal(false)} />}
      {showHelp && (
        <div style={{ position: 'fixed', inset: 0, background: 'rgba(7,23,48,0.6)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 1300 }}>
          <div style={{ background: 'white', padding: 28, borderRadius: 12, maxWidth: 860, width: '94%' }}>
            <h2 style={{ marginTop: 0 }}>Guided help — getting meaningful suggestions</h2>
            <ol style={{ color: 'var(--muted)', lineHeight: 1.6 }}>
              <li>Pick the most relevant symptom category (e.g., respiratory, cardiovascular).</li>
              <li>Set severity and duration to give the assistant context.</li>
              <li>Choose up to three risk factors that apply (smoking, diabetes, etc.).</li>
              <li>Tap <strong>Add Symptom</strong> — the assistant will return a short suggestion and update the confidence meter.</li>
              <li>If the suggestion is off, tap <strong>Correct Last</strong> to remove the last entry and try a different option.</li>
            </ol>
            <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 8, marginTop: 18 }}>
              <button className="correction-btn" onClick={() => setShowHelp(false)}>Close</button>
            </div>
          </div>
        </div>
      )}
      {showPlanModal && <PlanModal onClose={() => setShowPlanModal(false)} />}
      
    </div>
  )
}

export default App