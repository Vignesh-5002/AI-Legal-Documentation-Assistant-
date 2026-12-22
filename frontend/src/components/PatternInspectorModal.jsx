import React, { useState, useEffect } from 'react';
import { 
  Layers, Cpu, Radio, GitFork, ShieldCheck, Database, 
  Sparkles, CheckCircle2, ArrowRight, Activity, X
} from 'lucide-react';
import { fetchDesignPatternsOverview, updateSettings } from '../api';

export function PatternInspectorModal({ isOpen, onClose, onStrategyChanged }) {
  const [activeTab, setActiveTab] = useState('factory');
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [switchingStrategy, setSwitchingStrategy] = useState(false);

  useEffect(() => {
    if (isOpen) {
      loadPatterns();
    }
  }, [isOpen]);

  const loadPatterns = async () => {
    setLoading(true);
    try {
      const res = await fetchDesignPatternsOverview();
      setData(res);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleSwitchStrategy = async (stratKey) => {
    setSwitchingStrategy(true);
    try {
      await updateSettings({ active_strategy: stratKey });
      await loadPatterns();
      if (onStrategyChanged) onStrategyChanged(stratKey);
    } catch (err) {
      alert(`Could not switch strategy: ${err.message}`);
    } finally {
      setSwitchingStrategy(false);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <Layers size={22} color="#818cf8" />
            <div>
              <h3 style={{ fontSize: '1.25rem', fontWeight: 700 }}>Software & AI Design Patterns Inspector</h3>
              <p style={{ fontSize: '0.78rem', color: '#94a3b8' }}>
                Live architectural demonstration for academic reviews and viva defense
              </p>
            </div>
          </div>
          <button 
            onClick={onClose}
            style={{ background: 'none', border: 'none', color: '#94a3b8', cursor: 'pointer', fontSize: '1.2rem' }}
          >
            <X size={20} />
          </button>
        </div>

        <div className="modal-body">
          {/* Tabs */}
          <div className="tabs-container">
            <button 
              className={`tab-btn ${activeTab === 'factory' ? 'active' : ''}`}
              onClick={() => setActiveTab('factory')}
            >
              1. Factory Pattern
            </button>
            <button 
              className={`tab-btn ${activeTab === 'strategy' ? 'active' : ''}`}
              onClick={() => setActiveTab('strategy')}
            >
              2. Strategy Pattern
            </button>
            <button 
              className={`tab-btn ${activeTab === 'singleton' ? 'active' : ''}`}
              onClick={() => setActiveTab('singleton')}
            >
              3. Singleton Pattern
            </button>
            <button 
              className={`tab-btn ${activeTab === 'observer' ? 'active' : ''}`}
              onClick={() => setActiveTab('observer')}
            >
              4. Observer Pattern
            </button>
            <button 
              className={`tab-btn ${activeTab === 'ai' ? 'active' : ''}`}
              onClick={() => setActiveTab('ai')}
            >
              5. AI Patterns (RAG, Chaining, Reflection)
            </button>
          </div>

          {loading ? (
            <div style={{ padding: 40, textAlign: 'center', color: '#94a3b8' }}>
              Loading architectural introspection telemetry...
            </div>
          ) : (
            <div>
              {/* TAB 1: FACTORY PATTERN */}
              {activeTab === 'factory' && data?.gof_patterns?.factory && (
                <div>
                  <div style={{ padding: 16, borderRadius: 8, background: 'rgba(79, 70, 229, 0.1)', border: '1px solid rgba(79, 70, 229, 0.25)', marginBottom: 20 }}>
                    <div style={{ fontWeight: 700, color: '#a5b4fc', fontSize: '0.9rem', marginBottom: 4 }}>
                      Why Factory Pattern is used here:
                    </div>
                    <p style={{ fontSize: '0.84rem', color: '#e2e8f0', lineHeight: 1.5 }}>
                      {data.gof_patterns.factory.viva_explanation}
                    </p>
                  </div>

                  {/* Visual Diagram */}
                  <div style={{ padding: 20, borderRadius: 8, background: '#090d16', border: '1px solid var(--border)', marginBottom: 20 }}>
                    <div style={{ textAlign: 'center', fontWeight: 700, color: '#818cf8', fontSize: '0.9rem', marginBottom: 16 }}>
                      DocumentFactory Architecture & Concrete Products
                    </div>

                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 12, marginBottom: 20 }}>
                      <div style={{ padding: '8px 16px', borderRadius: 6, background: '#1e293b', border: '1px solid #475569', fontWeight: 600, fontSize: '0.85rem' }}>
                        Client UI / Request
                      </div>
                      <ArrowRight size={18} color="#94a3b8" />
                      <div style={{ padding: '10px 20px', borderRadius: 8, background: 'linear-gradient(135deg, #4f46e5 0%, #6366f1 100%)', color: '#fff', fontWeight: 700, fontSize: '0.9rem' }}>
                        DocumentFactory.create(type)
                      </div>
                      <ArrowRight size={18} color="#94a3b8" />
                      <div style={{ padding: '8px 16px', borderRadius: 6, background: '#1e293b', border: '1px solid #475569', fontWeight: 600, fontSize: '0.85rem' }}>
                        BaseDocumentGenerator (Product)
                      </div>
                    </div>

                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: 10 }}>
                      {data.gof_patterns.factory.concrete_products.map((p, idx) => (
                        <div key={idx} style={{ padding: 12, borderRadius: 6, background: 'rgba(255,255,255,0.03)', border: '1px solid var(--border)' }}>
                          <div style={{ fontWeight: 700, fontSize: '0.85rem', color: '#f8fafc' }}>{p.generator}</div>
                          <div style={{ fontSize: '0.75rem', color: '#818cf8', marginTop: 2 }}>{p.type}</div>
                          <div style={{ fontSize: '0.72rem', color: '#94a3b8', marginTop: 4 }}>Statute: {p.statutes}</div>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              )}

              {/* TAB 2: STRATEGY PATTERN */}
              {activeTab === 'strategy' && data?.gof_patterns?.strategy && (
                <div>
                  <div style={{ padding: 16, borderRadius: 8, background: 'rgba(14, 165, 233, 0.1)', border: '1px solid rgba(14, 165, 233, 0.25)', marginBottom: 20 }}>
                    <div style={{ fontWeight: 700, color: '#38bdf8', fontSize: '0.9rem', marginBottom: 4 }}>
                      Why Strategy Pattern is used here:
                    </div>
                    <p style={{ fontSize: '0.84rem', color: '#e2e8f0', lineHeight: 1.5 }}>
                      {data.gof_patterns.strategy.viva_explanation}
                    </p>
                  </div>

                  <div style={{ fontWeight: 700, fontSize: '0.92rem', marginBottom: 12 }}>
                    Runtime Model Strategies (Click to Switch Strategy Live):
                  </div>

                  <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
                    {data.gof_patterns.strategy.available_strategies.map((strat) => {
                      const isActive = strat.is_active;
                      return (
                        <div
                          key={strat.key}
                          style={{
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'space-between',
                            padding: 16,
                            borderRadius: 8,
                            background: isActive ? 'rgba(79, 70, 229, 0.15)' : 'rgba(255, 255, 255, 0.02)',
                            border: isActive ? '1px solid #6366f1' : '1px solid var(--border)'
                          }}
                        >
                          <div>
                            <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                              <span style={{ fontWeight: 700, fontSize: '0.95rem', color: '#f8fafc' }}>
                                {strat.provider}
                              </span>
                              {isActive && <span className="brand-badge" style={{ background: '#10b981', color: '#fff', borderColor: '#10b981' }}>Active Strategy</span>}
                            </div>
                            <span style={{ fontSize: '0.78rem', color: '#94a3b8' }}>
                              Strategy Key: <code>{strat.key}</code> • {strat.has_api_key ? 'Credentials Available' : 'No API Key Configured (Set in Settings)'}
                            </span>
                          </div>

                          {!isActive && (
                            <button
                              className="btn btn-secondary btn-sm"
                              onClick={() => handleSwitchStrategy(strat.key)}
                              disabled={switchingStrategy}
                            >
                              Switch to this Strategy
                            </button>
                          )}
                        </div>
                      );
                    })}
                  </div>
                </div>
              )}

              {/* TAB 3: SINGLETON PATTERN */}
              {activeTab === 'singleton' && data?.gof_patterns?.singleton && (
                <div>
                  <div style={{ padding: 16, borderRadius: 8, background: 'rgba(245, 158, 11, 0.1)', border: '1px solid rgba(245, 158, 11, 0.25)', marginBottom: 20 }}>
                    <div style={{ fontWeight: 700, color: '#fbbf24', fontSize: '0.9rem', marginBottom: 4 }}>
                      Why Singleton Pattern is used here:
                    </div>
                    <p style={{ fontSize: '0.84rem', color: '#e2e8f0', lineHeight: 1.5 }}>
                      {data.gof_patterns.singleton.viva_explanation}
                    </p>
                  </div>

                  <div style={{ fontWeight: 700, fontSize: '0.92rem', marginBottom: 12 }}>
                    Active Singleton Instances in Process Memory:
                  </div>

                  <div style={{ display: 'flex', flexDirection: 'column', gap: 12, marginBottom: 20 }}>
                    {data.gof_patterns.singleton.instances.map((inst, i) => (
                      <div key={i} style={{ padding: 16, borderRadius: 8, background: '#090d16', border: '1px solid var(--border)' }}>
                        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                          <span style={{ fontWeight: 700, color: '#f8fafc', fontSize: '0.92rem' }}>{inst.class}</span>
                          <span style={{ fontSize: '0.75rem', fontFamily: 'var(--font-mono)', color: '#818cf8', background: 'rgba(99, 102, 241, 0.15)', padding: '2px 8px', borderRadius: 4 }}>
                            Pointer: {inst.instance_id}
                          </span>
                        </div>
                        <p style={{ fontSize: '0.8rem', color: '#94a3b8', marginTop: 4 }}>{inst.purpose}</p>
                      </div>
                    ))}
                  </div>

                  {data.telemetry && (
                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 12 }}>
                      <div style={{ padding: 14, borderRadius: 8, background: 'rgba(255,255,255,0.03)', textAlign: 'center' }}>
                        <div style={{ fontSize: '1.5rem', fontWeight: 800, color: '#818cf8' }}>{data.telemetry.total_generations}</div>
                        <div style={{ fontSize: '0.75rem', color: '#94a3b8' }}>Total AI Generations</div>
                      </div>
                      <div style={{ padding: 14, borderRadius: 8, background: 'rgba(255,255,255,0.03)', textAlign: 'center' }}>
                        <div style={{ fontSize: '1.5rem', fontWeight: 800, color: '#10b981' }}>{data.telemetry.total_reflections}</div>
                        <div style={{ fontSize: '0.75rem', color: '#94a3b8' }}>Reflection Reviews</div>
                      </div>
                      <div style={{ padding: 14, borderRadius: 8, background: 'rgba(255,255,255,0.03)', textAlign: 'center' }}>
                        <div style={{ fontSize: '1.5rem', fontWeight: 800, color: '#38bdf8' }}>{data.telemetry.total_explanations}</div>
                        <div style={{ fontSize: '0.75rem', color: '#94a3b8' }}>Clause Explanations</div>
                      </div>
                    </div>
                  )}
                </div>
              )}

              {/* TAB 4: OBSERVER PATTERN */}
              {activeTab === 'observer' && data?.gof_patterns?.observer && (
                <div>
                  <div style={{ padding: 16, borderRadius: 8, background: 'rgba(16, 185, 129, 0.1)', border: '1px solid rgba(16, 185, 129, 0.25)', marginBottom: 20 }}>
                    <div style={{ fontWeight: 700, color: '#34d399', fontSize: '0.9rem', marginBottom: 4 }}>
                      Why Observer Pattern is used here:
                    </div>
                    <p style={{ fontSize: '0.84rem', color: '#e2e8f0', lineHeight: 1.5 }}>
                      {data.gof_patterns.observer.viva_explanation}
                    </p>
                  </div>

                  <div style={{ fontWeight: 700, fontSize: '0.92rem', marginBottom: 10 }}>
                    Registered Observers subscribed to DocumentSubject:
                  </div>

                  <div style={{ display: 'flex', flexDirection: 'column', gap: 10, marginBottom: 20 }}>
                    {data.gof_patterns.observer.attached_observers.map((obs, i) => (
                      <div key={i} style={{ padding: 14, borderRadius: 8, background: 'rgba(255, 255, 255, 0.03)', border: '1px solid var(--border)' }}>
                        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                          <span style={{ fontWeight: 700, color: '#f8fafc', fontSize: '0.9rem' }}>{obs.name}</span>
                          <span style={{ fontSize: '0.75rem', color: '#818cf8' }}>Events: {obs.event_types.join(', ')}</span>
                        </div>
                        <p style={{ fontSize: '0.8rem', color: '#94a3b8', marginTop: 4 }}>Action: {obs.action}</p>
                      </div>
                    ))}
                  </div>

                  <div style={{ fontWeight: 700, fontSize: '0.92rem', marginBottom: 10 }}>
                    Recent Event Stream Dispatches:
                  </div>
                  <div style={{ maxHeight: 160, overflowY: 'auto' }}>
                    {data.gof_patterns.observer.recent_dispatched_events.map((ev, i) => (
                      <div key={i} className="event-feed-item">
                        <span style={{ color: '#818cf8' }}>[{ev.observer}]</span>
                        <span style={{ color: '#e2e8f0' }}>{ev.event_type} - Doc #{ev.document_id}</span>
                        <span style={{ color: '#64748b' }}>{ev.timestamp?.split('T')[1]?.slice(0, 8)}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* TAB 5: AI PATTERNS */}
              {activeTab === 'ai' && data?.ai_patterns && (
                <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
                  {/* RAG */}
                  <div style={{ padding: 16, borderRadius: 8, background: '#090d16', border: '1px solid var(--border)' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 6 }}>
                      <Database size={18} color="#0ea5e9" />
                      <span style={{ fontWeight: 700, fontSize: '0.95rem' }}>Retrieval-Augmented Generation (RAG)</span>
                    </div>
                    <p style={{ fontSize: '0.82rem', color: '#94a3b8', lineHeight: 1.5 }}>
                      Grounds every document draft in authoritative Indian Acts ({data.ai_patterns.rag.knowledge_base_size} legal chunks loaded). Uses cosine similarity retrieval so the LLM never generates speculative, non-compliant clauses.
                    </p>
                  </div>

                  {/* Prompt Chaining */}
                  <div style={{ padding: 16, borderRadius: 8, background: '#090d16', border: '1px solid var(--border)' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 6 }}>
                      <GitFork size={18} color="#818cf8" />
                      <span style={{ fontWeight: 700, fontSize: '0.95rem' }}>Prompt Chaining</span>
                    </div>
                    <p style={{ fontSize: '0.82rem', color: '#94a3b8', lineHeight: 1.5 }}>
                      Decomposes single monolithic generation into 5 discrete observable stages: Input Analysis → Clause Identification → RAG Retrieval → Document Synthesis → Reflection.
                    </p>
                  </div>

                  {/* Reflection */}
                  <div style={{ padding: 16, borderRadius: 8, background: '#090d16', border: '1px solid var(--border)' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 6 }}>
                      <CheckCircle2 size={18} color="#10b981" />
                      <span style={{ fontWeight: 700, fontSize: '0.95rem' }}>Reflection Pattern</span>
                    </div>
                    <p style={{ fontSize: '0.82rem', color: '#94a3b8', lineHeight: 1.5 }}>
                      Evaluates the generated draft against statutory benchmarks, detects omitted clauses, generates an objective compliance score, and produces targeted clause repairs.
                    </p>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
