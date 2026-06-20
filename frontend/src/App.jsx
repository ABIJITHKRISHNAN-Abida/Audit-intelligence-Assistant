import React, { useState } from 'react'
import axios from 'axios'

export default function App() {
  const [files, setFiles] = useState([])
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)

  const upload = async () => {
    if (!files.length) {
      alert('Select one or more PDF files')
      return
    }

    setLoading(true)
    setResult(null)

    const form = new FormData()
    files.forEach((file) => {
      form.append('files', file)
    })

    try {
      const resp = await axios.post(
        'http://localhost:8000/analyze',
        form
      )
      setResult(resp.data)
    } catch (err) {
      alert(err?.response?.data?.detail || err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="container">
      <h1>Audit Intelligence Assistant</h1>
      <p>
        Upload <strong>multiple audit PDFs</strong> and get a
        <strong> separate AI analysis for each document</strong>.
      </p>

      <input
        type="file"
        accept="application/pdf"
        multiple
        onChange={(e) => setFiles(Array.from(e.target.files))}
      />

      <p style={{ fontSize: 12, color: '#666', marginTop: 4 }}>
        Hold <strong>Cmd</strong> (Mac) or <strong>Ctrl</strong> (Windows) to select multiple PDFs
      </p>

      {files.length > 0 && (
        <p>
          Selected files: <strong>{files.length}</strong>
        </p>
      )}

      <button onClick={upload} disabled={loading}>
        {loading ? 'Analyzing...' : 'Analyze'}
      </button>

      {/* PER-DOCUMENT RESULTS */}
      {result && result.mode === 'per_document' && (
        <div style={{ marginTop: 30 }}>
          {result.documents.map((doc, idx) => (
            <div
              key={idx}
              style={{
                marginBottom: 40,
                padding: 20,
                border: '1px solid #e6e6e6',
                borderRadius: 10
              }}
            >
              <h2>{doc.filename}</h2>

              <h3>Executive Summary</h3>
              <pre>{doc.analysis.summary}</pre>

              <h3>Risk Flags</h3>
              <ul>
                {doc.analysis.risk_flags.map((r, i) => (
                  <li key={i}>{r}</li>
                ))}
              </ul>

              <h3>Evidence</h3>
              {doc.analysis.evidences.map((e, i) => (
                <div
                  key={i}
                  style={{
                    marginTop: 8,
                    padding: 10,
                    border: '1px solid #ddd',
                    borderRadius: 6
                  }}
                >
                  <strong>
                    {e.source} (score: {Number(e.score).toFixed(2)})
                  </strong>
                  <pre>{e.chunk}</pre>
                </div>
              ))}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
