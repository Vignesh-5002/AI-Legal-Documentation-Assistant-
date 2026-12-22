import React, { useState, useEffect } from 'react';
import { 
  ShieldCheck, CheckCircle2, AlertTriangle, FileText, ArrowRight, 
  X, Scale, BookOpen, Layers, Copy, Check 
} from 'lucide-react';
import { validateDocumentBenchmark, fetchBenchmarksList } from '../api';

export function BenchmarkModal({ isOpen, onClose, documentId, initialTab = 'validation' }) {
  const [activeTab, setActiveTab] = useState(initialTab);
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [benchmarksList, setBenchmarksList] = useState([]);
  const [selectedBenchmarkIdx, setSelectedBenchmarkIdx] = useState(0);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    if (isOpen) {
      if (documentId) {
        setActiveTab('validation');
        loadValidation();
      } else {
        setActiveTab('library');
      }
      loadBenchmarksList();
    }
  }, [isOpen, documentId]);

  const loadValidation = async () => {
    if (!documentId) return;
    setLoading(true);
    setError(null);
    try {
      const res = await validateDocumentBenchmark(documentId);
      setReport(res.validation_report);
    } catch (err) {
      setError(err.message || 'Validation failed');
    } finally {
      setLoading(false);
    }
  };

  const loadBenchmarksList = async () => {
    try {
      const res = await fetchBenchmarksList();
      if (res.benchmarks) {
        setBenchmarksList(res.benchmarks);
      }
    } catch (err) {
      console.error('Failed to load benchmark list', err);
    }
  };

  const handleCopyText = (text) => {
    navigator.clipboard.writeText(text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  if (!isOpen) return null;

  const currentBenchmark = benchmarksList[selectedBenchmarkIdx] || benchmarksList[0];

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()} style={{ maxWidth: 940, maxHeight: '90vh', display: 'flex', flexDirection: 'column' }}>
        
        {/* Modal Header */}
        <div className="modal-header" style={{ paddingBottom: 12 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <div style={{
              width: 38, height: 38, borderRadius: 10,
              background: 'linear-gradient(135deg, #10b981 0%, #0ea5e9 100%)',
              display: 'flex', alignItems: 'center', justifyContent: 'center',
              boxShadow: '0 0 12px rgba(16, 185, 129, 0.35)'
            }}>
              <Scale size={22} color="#ffffff" />
            </div>
            <div>
              <h3 style={{ fontSize: '1.25rem', fontWeight: 700, margin: 0 }}>Ground Truth Legal Benchmark Engine</h3>
              <p style={{ fontSize: '0.78rem', color: '#94a3b8', margin: 0 }}>
                Verification & validation against authentic registered Indian legal standards (India Code)
              </p>
            </div>
          </div>
          <button onClick={onClose} style={{ background: 'none', border: 'none', color: '#94a3b8', cursor: 'pointer' }}>
            <X size={20} />
          </button>
        </div>

        {/* Navigation Tabs */}
        <div style={{ display: 'flex', gap: 8, padding: '0 24px 12px', borderBottom: '1px solid var(--border)' }}>
          {documentId && (
            <button
              className={`btn btn-sm ${activeTab === 'validation' ? 'btn-primary' : 'btn-secondary'}`}
              onClick={() => setActiveTab('validation')}
              style={{ display: 'flex', alignItems: 'center', gap: 6 }}
            >
              <ShieldCheck size={14} />
              <span>Current Draft Validation</span>
            </button>
          )}
          <button
            className={`btn btn-sm ${activeTab === 'library' ? 'btn-primary' : 'btn-secondary'}`}
            onClick={() => setActiveTab('library')}
            style={{ display: 'flex', alignItems: 'center', gap: 6 }}
          >
            <BookOpen size={14} />
            <span>Benchmark Document Library ({benchmarksList.length})</span>
          </button>
        </div>

        {/* Modal Body */}
        <div className="modal-body" style={{ overflowY: 'auto', flex: 1, padding: 24 }}>
          
          {/* TAB 1: VALIDATION REPORT */}
          {activeTab === 'validation' && (
            <div>
              {loading && (
                <div style={{ padding: 40, textAlign: 'center', color: '#94a3b8' }}>
                  Executing statutory vector audit and clause comparison...
                </div>
              )}

              {error && (
                <div style={{ padding: 16, borderRadius: 8, background: 'rgba(239,68,68,0.15)', color: '#fca5a5' }}>
                  {error}
                </div>
              )}

              {!loading && report && (
                <div>
                  {/* Benchmark Header Info */}
                  <div style={{ padding: 18, borderRadius: 10, background: '#090d16', border: '1px solid var(--border)', marginBottom: 20 }}>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 6 }}>
                      <span style={{ fontWeight: 700, fontSize: '1rem', color: '#f8fafc' }}>
                        {report.benchmark_title}
                      </span>
                      <span className="brand-badge" style={{ background: 'rgba(16, 185, 129, 0.2)', color: '#34d399', borderColor: '#10b981' }}>
                        {report.validity_status}
                      </span>
                    </div>
                    <div style={{ fontSize: '0.8rem', color: '#818cf8', marginBottom: 4 }}>
                      <strong>Statutory Basis:</strong> {report.statutory_basis}
                    </div>
                    <div style={{ fontSize: '0.78rem', color: '#94a3b8' }}>
                      Audits whether mandatory provisions from Indian legislation are accurately represented in your AI draft.
                    </div>
                  </div>

                  {/* Quick Metrics */}
                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 14, marginBottom: 20 }}>
                    <div style={{ padding: 16, borderRadius: 8, background: 'rgba(255,255,255,0.03)', border: '1px solid var(--border)', textAlign: 'center' }}>
                      <div style={{ fontSize: '1.5rem', fontWeight: 800, color: '#10b981' }}>
                        {report.statutory_clause_coverage}
                      </div>
                      <div style={{ fontSize: '0.76rem', color: '#94a3b8', marginTop: 2 }}>Mandatory Clauses Grounded</div>
                    </div>

                    <div style={{ padding: 16, borderRadius: 8, background: 'rgba(255,255,255,0.03)', border: '1px solid var(--border)', textAlign: 'center' }}>
                      <div style={{ fontSize: '1.5rem', fontWeight: 800, color: '#38bdf8' }}>
                        {report.statutory_acts_grounded?.length || 0} Acts
                      </div>
                      <div style={{ fontSize: '0.76rem', color: '#94a3b8', marginTop: 2 }}>Indian Statutes Cited</div>
                    </div>

                    <div style={{ padding: 16, borderRadius: 8, background: 'rgba(255,255,255,0.03)', border: '1px solid var(--border)', textAlign: 'center' }}>
                      <div style={{ fontSize: '1.5rem', fontWeight: 800, color: '#a855f7' }}>
                        {report.composite_validity_score} / 100
                      </div>
                      <div style={{ fontSize: '0.76rem', color: '#94a3b8', marginTop: 2 }}>Composite Validity Index</div>
                    </div>
                  </div>

                  {/* Clause-by-Clause Audit Table */}
                  <div style={{ marginBottom: 20 }}>
                    <h4 style={{ fontSize: '0.92rem', fontWeight: 700, marginBottom: 10 }}>
                      Statutory Clause Verification Checklist:
                    </h4>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: 8, maxHeight: 220, overflowY: 'auto' }}>
                      {report.clause_audit_breakdown?.map((c, i) => (
                        <div
                          key={i}
                          style={{
                            display: 'flex', alignItems: 'center', justifyContent: 'space-between',
                            padding: '10px 14px', borderRadius: 6,
                            background: c.present_in_generated ? 'rgba(16, 185, 129, 0.08)' : 'rgba(239, 68, 68, 0.08)',
                            border: `1px solid ${c.present_in_generated ? 'rgba(16, 185, 129, 0.25)' : 'rgba(239, 68, 68, 0.25)'}`,
                            fontSize: '0.84rem'
                          }}
                        >
                          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                            {c.present_in_generated ? (
                              <CheckCircle2 size={16} color="#10b981" />
                            ) : (
                              <AlertTriangle size={16} color="#ef4444" />
                            )}
                            <span style={{ fontWeight: 600, color: '#f1f5f9' }}>{c.clause_name}</span>
                          </div>
                          <span style={{ fontSize: '0.75rem', color: c.present_in_generated ? '#34d399' : '#fca5a5' }}>
                            {c.status}
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Benchmark Reference Text Preview */}
                  <div style={{ padding: 14, borderRadius: 8, background: '#090d16', border: '1px solid var(--border)' }}>
                    <div style={{ fontWeight: 700, fontSize: '0.82rem', color: '#818cf8', marginBottom: 4 }}>
                      Registered Standard Reference Excerpt (Sub-Registrar Model):
                    </div>
                    <p style={{ fontSize: '0.78rem', color: '#94a3b8', fontStyle: 'italic', lineHeight: 1.5 }}>
                      "{report.benchmark_reference_preview}"
                    </p>
                  </div>
                </div>
              )}
            </div>
          )}

          {/* TAB 2: BENCHMARK DOCUMENT LIBRARY */}
          {activeTab === 'library' && (
            <div>
              {/* Selector Pills for 5 Document Types */}
              <div style={{ display: 'flex', gap: 8, overflowX: 'auto', paddingBottom: 12, marginBottom: 16 }}>
                {benchmarksList.map((bm, idx) => (
                  <button
                    key={idx}
                    onClick={() => setSelectedBenchmarkIdx(idx)}
                    style={{
                      padding: '8px 14px',
                      borderRadius: 20,
                      border: idx === selectedBenchmarkIdx ? '1px solid #6366f1' : '1px solid rgba(255,255,255,0.1)',
                      background: idx === selectedBenchmarkIdx ? 'rgba(99, 102, 241, 0.2)' : 'rgba(255,255,255,0.02)',
                      color: idx === selectedBenchmarkIdx ? '#f8fafc' : '#94a3b8',
                      fontSize: '0.82rem',
                      fontWeight: 600,
                      cursor: 'pointer',
                      whiteSpace: 'nowrap',
                      transition: 'all 0.2s'
                    }}
                  >
                    {bm.document_type}
                  </button>
                ))}
              </div>

              {currentBenchmark ? (
                <div>
                  {/* Title & Statutory Basis Banner */}
                  <div style={{ padding: 18, borderRadius: 10, background: '#090d16', border: '1px solid var(--border)', marginBottom: 20 }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: 8 }}>
                      <div>
                        <div style={{ fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.05em', color: '#10b981', fontWeight: 700 }}>
                          Official Registered Benchmark Standard
                        </div>
                        <h4 style={{ fontSize: '1.15rem', fontWeight: 700, color: '#f8fafc', margin: '4px 0 0' }}>
                          {currentBenchmark.title}
                        </h4>
                      </div>
                      <span className="brand-badge" style={{ background: 'rgba(99, 102, 241, 0.2)', color: '#818cf8', borderColor: '#6366f1' }}>
                        {currentBenchmark.standard_clauses?.length || 0} Standard Clauses
                      </span>
                    </div>

                    <div style={{ fontSize: '0.82rem', color: '#93c5fd', marginTop: 8 }}>
                      <strong>Statutory Framework:</strong> {currentBenchmark.statutory_basis}
                    </div>
                  </div>

                  {/* Standard Clauses List */}
                  <div style={{ marginBottom: 20 }}>
                    <h5 style={{ fontSize: '0.88rem', fontWeight: 700, color: '#e2e8f0', marginBottom: 10 }}>
                      Mandatory Enforceability Clauses Grounded in Statute:
                    </h5>
                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))', gap: 8 }}>
                      {currentBenchmark.standard_clauses?.map((clause, i) => (
                        <div
                          key={i}
                          style={{
                            padding: '8px 12px',
                            borderRadius: 6,
                            background: 'rgba(255,255,255,0.03)',
                            border: '1px solid rgba(255,255,255,0.08)',
                            fontSize: '0.8rem',
                            color: '#cbd5e1',
                            display: 'flex',
                            alignItems: 'center',
                            gap: 8
                          }}
                        >
                          <span style={{ color: '#10b981', fontWeight: 700 }}>{i + 1}.</span>
                          <span>{clause}</span>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Authentic Registered Model Agreement Text */}
                  <div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
                      <h5 style={{ fontSize: '0.88rem', fontWeight: 700, color: '#e2e8f0', margin: 0 }}>
                        Ground-Truth Model Agreement Text:
                      </h5>
                      <button
                        className="btn btn-secondary btn-sm"
                        onClick={() => handleCopyText(currentBenchmark.benchmark_text)}
                        style={{ padding: '4px 10px', fontSize: '0.75rem', display: 'flex', alignItems: 'center', gap: 4 }}
                      >
                        {copied ? <Check size={13} color="#10b981" /> : <Copy size={13} />}
                        <span>{copied ? 'Copied' : 'Copy Benchmark'}</span>
                      </button>
                    </div>

                    <div style={{
                      padding: 16,
                      borderRadius: 8,
                      background: '#040711',
                      border: '1px solid var(--border)',
                      fontSize: '0.82rem',
                      lineHeight: 1.65,
                      color: '#cbd5e1',
                      whiteSpace: 'pre-wrap',
                      fontFamily: 'var(--font-mono, monospace)',
                      maxHeight: 250,
                      overflowY: 'auto'
                    }}>
                      {currentBenchmark.benchmark_text}
                    </div>
                  </div>
                </div>
              ) : (
                <div style={{ padding: 30, textAlign: 'center', color: '#94a3b8' }}>
                  Loading registered Indian benchmark standards...
                </div>
              )}
            </div>
          )}

        </div>

        {/* Modal Footer */}
        <div style={{ padding: '12px 24px', borderTop: '1px solid var(--border)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div style={{ fontSize: '0.75rem', color: '#64748b' }}>
            Reference Standard: India Code Acts & State Sub-Registrar Model Deeds
          </div>
          <button className="btn btn-secondary btn-sm" onClick={onClose}>
            Close
          </button>
        </div>

      </div>
    </div>
  );
}
