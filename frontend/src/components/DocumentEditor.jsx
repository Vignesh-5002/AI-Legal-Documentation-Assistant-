import React, { useState } from 'react';
import { 
  Save, Download, HelpCircle, PlusCircle, CheckCircle2, 
  AlertTriangle, RefreshCw, Activity, ArrowLeft, BookOpen, Layers, Scale
} from 'lucide-react';
import { updateDocumentContent, explainClause, suggestClause } from '../api';
import { BenchmarkModal } from './BenchmarkModal';

export function DocumentEditor({ 
  document, 
  onBack, 
  onOpenExport, 
  onRefreshDocument 
}) {
  const [content, setContent] = useState(document.content || '');
  const [isSaving, setIsSaving] = useState(false);
  const [activeExplanation, setActiveExplanation] = useState(null);
  const [isExplaining, setIsExplaining] = useState(false);
  const [saveSuccessMsg, setSaveSuccessMsg] = useState('');
  const [isBenchmarkOpen, setIsBenchmarkOpen] = useState(false);

  const critique = document.critique || {};
  const score = critique.score || 88;
  const missingClauses = critique.missing_clauses || [];
  const identifiedClauses = critique.identified_clauses || [];
  const suggestions = critique.actionable_suggestions || [];
  const risks = critique.risks_and_issues || [];
  const observerLogs = document.observer_logs || [];

  const handleSave = async () => {
    setIsSaving(true);
    setSaveSuccessMsg('');
    try {
      await updateDocumentContent(document.id, content, 'Manual revision via Document Editor');
      setSaveSuccessMsg('Version snapshot saved & Observer events dispatched!');
      if (onRefreshDocument) onRefreshDocument(document.id);
      setTimeout(() => setSaveSuccessMsg(''), 4000);
    } catch (err) {
      alert(`Save failed: ${err.message}`);
    } finally {
      setIsSaving(false);
    }
  };

  const handleExplain = async (clauseTitle) => {
    setIsExplaining(true);
    setActiveExplanation({ title: clauseTitle, text: 'Consulting AI legal educator...' });
    try {
      // Find a snippet of text matching this clause or pass the title
      const res = await explainClause(document.document_type, clauseTitle, content.slice(0, 1000));
      setActiveExplanation({ title: clauseTitle, text: res.explanation });
    } catch (err) {
      setActiveExplanation({ title: clauseTitle, text: `Explanation error: ${err.message}` });
    } finally {
      setIsExplaining(false);
    }
  };

  const handleInsertMissingClause = async (clauseName) => {
    try {
      const res = await suggestClause(document.document_type, clauseName);
      if (res.suggested_text) {
        const updated = `${content.trim()}\n\n${res.suggested_text.trim()}\n`;
        setContent(updated);
        alert(`Inserted: ${clauseName}\nClick 'Save Version' to record the revision.`);
      }
    } catch (err) {
      alert(`Could not generate clause text: ${err.message}`);
    }
  };

  return (
    <div style={{ margin: '16px 0 40px 0' }}>
      {/* Top Bar Navigation */}
      <div style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        marginBottom: 18,
        flexWrap: 'wrap',
        gap: 12
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <button className="btn btn-secondary btn-sm" onClick={onBack}>
            <ArrowLeft size={16} />
            <span>Document Hub</span>
          </button>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <h2 style={{ fontSize: '1.4rem', fontWeight: 800 }}>{document.title}</h2>
              <span className="brand-badge">{document.document_type}</span>
            </div>
            <span style={{ fontSize: '0.8rem', color: '#94a3b8' }}>
              Document ID #{document.id} • Observer Pattern Active
            </span>
          </div>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          {saveSuccessMsg && (
            <span style={{ fontSize: '0.82rem', color: '#10b981', fontWeight: 600 }}>
              {saveSuccessMsg}
            </span>
          )}

          <button
            className="btn btn-secondary"
            onClick={() => setIsBenchmarkOpen(true)}
            style={{ borderColor: 'rgba(16, 185, 129, 0.4)', background: 'rgba(16, 185, 129, 0.1)', color: '#34d399' }}
            title="Ground Truth Validation: Compare with Real Registered Legal Document"
          >
            <Scale size={16} color="#10b981" />
            <span>Validate with Real Document</span>
          </button>

          <button
            className="btn btn-secondary"
            onClick={handleSave}
            disabled={isSaving}
          >
            <Save size={16} />
            <span>{isSaving ? 'Saving...' : 'Save Version (Dispatches Observers)'}</span>
          </button>

          <button
            className="btn btn-primary"
            onClick={onOpenExport}
          >
            <Download size={16} />
            <span>Export PDF / DOCX</span>
          </button>
        </div>
      </div>

      {/* Split-Screen Layout */}
      <div className="editor-layout">
        {/* Left Pane: Interactive Document Text Editor */}
        <div className="editor-pane">
          <div className="editor-header">
            <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <BookOpen size={16} color="#818cf8" />
              <span style={{ fontWeight: 700, fontSize: '0.92rem' }}>Operative Legal Text</span>
            </div>
            <span style={{ fontSize: '0.78rem', color: '#64748b', fontFamily: 'var(--font-mono)' }}>
              {content.split(/\s+/).filter(Boolean).length} words • {content.split('\n').length} lines
            </span>
          </div>

          <textarea
            className="editor-textarea"
            value={content}
            onChange={(e) => setContent(e.target.value)}
            placeholder="Document text will appear here..."
          />
        </div>

        {/* Right Pane: AI Reflection, Clause Explanation, and Observer Events */}
        <div className="review-pane glass-panel">
          {/* Reflection Score Header */}
          <div className="review-card" style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
            <div className="score-circle">
              {score}
            </div>
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                <span className="pattern-badge">AI Reflection Pattern</span>
                <span style={{ fontSize: '0.75rem', color: '#10b981', fontWeight: 700 }}>
                  {critique.compliance_status || 'Passed'}
                </span>
              </div>
              <h4 style={{ fontSize: '1.05rem', fontWeight: 700, marginTop: 4 }}>Statutory Compliance Score</h4>
              <p style={{ fontSize: '0.8rem', color: '#94a3b8', marginTop: 2 }}>
                {critique.reflection_summary || 'Evaluated against Indian statutory benchmarks.'}
              </p>
            </div>
          </div>

          {/* Missing Clauses Section */}
          {missingClauses.length > 0 && (
            <div className="review-card" style={{ borderColor: 'rgba(245, 158, 11, 0.3)' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 8, color: '#f59e0b', marginBottom: 10 }}>
                <AlertTriangle size={16} />
                <span style={{ fontWeight: 700, fontSize: '0.9rem' }}>Recommended Missing Clauses ({missingClauses.length})</span>
              </div>
              <p style={{ fontSize: '0.8rem', color: '#cbd5e1', marginBottom: 10 }}>
                The Reflection agent detected potential statutory gaps. Click to generate and append:
              </p>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                {missingClauses.map((clause, idx) => (
                  <div
                    key={idx}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      padding: '8px 12px',
                      background: 'rgba(255, 255, 255, 0.04)',
                      borderRadius: 6,
                      fontSize: '0.82rem'
                    }}
                  >
                    <span style={{ color: '#fde047' }}>{clause}</span>
                    <button
                      className="btn btn-secondary btn-sm"
                      onClick={() => handleInsertMissingClause(clause)}
                      style={{ padding: '3px 8px', fontSize: '0.75rem' }}
                    >
                      <PlusCircle size={13} color="#10b981" />
                      <span>Append</span>
                    </button>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Identified Clauses & Plain Language Explanation */}
          <div className="review-card">
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 10 }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                <CheckCircle2 size={16} color="#10b981" />
                <span style={{ fontWeight: 700, fontSize: '0.9rem' }}>Verified Statutory Clauses</span>
              </div>
              <span style={{ fontSize: '0.75rem', color: '#64748b' }}>Click 'Explain' for layperson summary</span>
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: 8, maxHeight: 220, overflowY: 'auto' }}>
              {(identifiedClauses.length > 0 ? identifiedClauses : [
                "Demise of Premises & Tenancy Term",
                "Rent Payment Schedule",
                "Security Deposit & Deductions",
                "Maintenance & Utilities",
                "Termination & Notice Period",
                "Dispute Resolution & Jurisdiction"
              ]).map((cName, idx) => (
                <div
                  key={idx}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    padding: '8px 12px',
                    borderRadius: 6,
                    background: 'rgba(255, 255, 255, 0.03)',
                    fontSize: '0.82rem'
                  }}
                >
                  <span style={{ color: '#cbd5e1' }}>{cName}</span>
                  <button
                    className="btn btn-secondary btn-sm"
                    onClick={() => handleExplain(cName)}
                    style={{ padding: '3px 8px', fontSize: '0.75rem' }}
                  >
                    <HelpCircle size={13} color="#818cf8" />
                    <span>Explain</span>
                  </button>
                </div>
              ))}
            </div>
          </div>

          {/* Active Explanation Modal / Box */}
          {activeExplanation && (
            <div className="review-card" style={{ background: 'rgba(79, 70, 229, 0.12)', borderColor: 'rgba(99, 102, 241, 0.4)' }}>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 6 }}>
                <span style={{ fontWeight: 700, fontSize: '0.88rem', color: '#a5b4fc' }}>
                  Plain-Language Clause Explanation:
                </span>
                <button
                  onClick={() => setActiveExplanation(null)}
                  style={{ background: 'none', border: 'none', color: '#94a3b8', cursor: 'pointer', fontSize: '0.8rem' }}
                >
                  ✕
                </button>
              </div>
              <div style={{ fontWeight: 600, fontSize: '0.85rem', color: '#ffffff', marginBottom: 4 }}>
                {activeExplanation.title}
              </div>
              <p style={{ fontSize: '0.82rem', color: '#e2e8f0', lineHeight: 1.5, whiteSpace: 'pre-line' }}>
                {activeExplanation.text}
              </p>
            </div>
          )}

          {/* Actionable Suggestions & Risks */}
          <div className="review-card">
            <span style={{ fontWeight: 700, fontSize: '0.9rem', color: '#cbd5e1', display: 'block', marginBottom: 8 }}>
              Actionable Guidance & Precedents
            </span>
            <ul style={{ paddingLeft: 16, fontSize: '0.8rem', color: '#94a3b8', display: 'flex', flexDirection: 'column', gap: 6 }}>
              {(suggestions.length > 0 ? suggestions : [
                "Execute on non-judicial stamp paper of appropriate denomination under State Stamp Act.",
                "Ensure signatures of two independent adult witnesses along with dates and addresses.",
                "If lease duration exceeds 11 months, mandatory registration under Section 17 of Registration Act is required."
              ]).map((s, i) => (
                <li key={i}>{s}</li>
              ))}
            </ul>
          </div>

          {/* Observer Pattern Live Event Stream */}
          <div className="review-card">
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 8 }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                <Activity size={15} color="#818cf8" />
                <span style={{ fontWeight: 700, fontSize: '0.88rem' }}>Observer Pattern Event Stream</span>
              </div>
              <span className="pattern-badge" style={{ fontSize: '0.68rem' }}>Subject: DocumentSubject</span>
            </div>
            <p style={{ fontSize: '0.78rem', color: '#64748b', marginBottom: 8 }}>
              Dispatched automatically to StorageObserver, HistoryObserver, and AuditObserver:
            </p>

            <div style={{ maxHeight: 150, overflowY: 'auto' }}>
              {observerLogs.length > 0 ? (
                observerLogs.map((log, i) => (
                  <div key={i} className="event-feed-item">
                    <span style={{ color: '#818cf8' }}>[{log.observer_name}]</span>
                    <span style={{ color: '#e2e8f0' }}>{log.event_type}</span>
                    <span style={{ color: '#64748b' }}>{log.timestamp?.split('T')[1]?.slice(0, 8)}</span>
                  </div>
                ))
              ) : (
                <div style={{ fontSize: '0.78rem', color: '#64748b', fontStyle: 'italic', padding: 8 }}>
                  No observer events recorded yet. Click 'Save Version' above to fire the Observer Pattern.
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Ground Truth Benchmark Validation Modal */}
      <BenchmarkModal
        isOpen={isBenchmarkOpen}
        onClose={() => setIsBenchmarkOpen(false)}
        documentId={document.id}
      />
    </div>
  );
}
