import React from 'react';
import { CheckCircle2, Clock, Sparkles, Database, FileSearch, ShieldCheck } from 'lucide-react';

const STEP_ICONS = [
  FileSearch,
  ShieldCheck,
  Database,
  Sparkles,
  CheckCircle2
];

export function GenerationPipeline({ traceSteps, currentStep, isGenerating, retrievedStatutes }) {
  const steps = [
    { number: 1, name: "Analyze & Validate User Input", desc: "Checks required parameters and formats consideration" },
    { number: 2, name: "Identify Required Statutory Clauses", desc: "Maps statutory provisions required under Indian law" },
    { number: 3, name: "RAG Knowledge Retrieval", desc: "Performs semantic vector search over Indian Acts" },
    { number: 4, name: "Contextual Document Synthesis", desc: "Invokes active AI Strategy (Gemini/OpenAI/Rule Engine)" },
    { number: 5, name: "Reflection & Compliance Audit", desc: "Autonomous self-review, scoring and gap detection" }
  ];

  return (
    <div className="glass-panel" style={{ padding: 24, margin: '20px 0' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 16 }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 4 }}>
            <span className="pattern-badge">AI Pattern: Prompt Chaining</span>
            <span style={{ fontSize: '0.8rem', color: '#94a3b8' }}>5 Sequential Observable Stages</span>
          </div>
          <h3 style={{ fontSize: '1.25rem', fontWeight: 700 }}>AI Processing Pipeline Trace</h3>
        </div>

        {isGenerating && (
          <div className="status-pill" style={{ borderColor: 'rgba(99, 102, 241, 0.4)' }}>
            <div className="status-indicator" style={{ animation: 'pulse 1s infinite' }}></div>
            <span style={{ color: '#818cf8', fontWeight: 600 }}>Processing Stage {currentStep || 3} of 5</span>
          </div>
        )}
      </div>

      <div className="pipeline-stepper">
        {steps.map((s, idx) => {
          const traceMatch = traceSteps?.find(t => t.step_number === s.number);
          const isCompleted = Boolean(traceMatch);
          const isActive = isGenerating && currentStep === s.number;
          const StepIcon = STEP_ICONS[idx];

          let stateClass = '';
          if (isCompleted) stateClass = 'completed';
          else if (isActive) stateClass = 'active';

          return (
            <div key={s.number} className={`pipeline-step ${stateClass}`}>
              <div className="step-icon-circle">
                {isCompleted ? <CheckCircle2 size={16} /> : <StepIcon size={16} />}
              </div>

              <div style={{ flex: 1 }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <span style={{ fontWeight: 700, fontSize: '0.92rem', color: isCompleted || isActive ? '#f8fafc' : '#94a3b8' }}>
                    Step {s.number}: {s.name}
                  </span>
                  {traceMatch && (
                    <span style={{ fontSize: '0.75rem', color: '#10b981', display: 'flex', alignItems: 'center', gap: 4, fontFamily: 'var(--font-mono)' }}>
                      <Clock size={12} /> {traceMatch.duration_ms}ms
                    </span>
                  )}
                </div>

                <p style={{ fontSize: '0.82rem', color: '#64748b', marginTop: 2 }}>
                  {traceMatch?.details || s.desc}
                </p>

                {/* Show RAG statutes badge preview under Step 3 */}
                {s.number === 3 && retrievedStatutes && retrievedStatutes.length > 0 && (
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6, marginTop: 8 }}>
                    {retrievedStatutes.map((item, i) => (
                      <span
                        key={i}
                        style={{
                          fontSize: '0.72rem',
                          padding: '2px 8px',
                          borderRadius: 4,
                          background: 'rgba(14, 165, 233, 0.15)',
                          color: '#38bdf8',
                          border: '1px solid rgba(14, 165, 233, 0.3)'
                        }}
                      >
                        {item.act} ({item.section})
                      </span>
                    ))}
                  </div>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
