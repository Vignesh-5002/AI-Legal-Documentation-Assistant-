import React, { useState, useEffect } from 'react';
import { Database, Key, Sparkles, CheckCircle2, AlertTriangle, RefreshCw, X } from 'lucide-react';
import { fetchSystemStatus, updateSettings } from '../api';

export function SettingsModal({ isOpen, onClose, onSettingsUpdated }) {
  const [status, setStatus] = useState(null);
  const [pgPassword, setPgPassword] = useState('');
  const [geminiKey, setGeminiKey] = useState('');
  const [openaiKey, setOpenaiKey] = useState('');
  const [strategy, setStrategy] = useState('deterministic');
  const [saving, setSaving] = useState(false);
  const [feedback, setFeedback] = useState(null);

  useEffect(() => {
    if (isOpen) {
      loadStatus();
    }
  }, [isOpen]);

  const loadStatus = async () => {
    try {
      const res = await fetchSystemStatus();
      setStatus(res);
      setStrategy(res?.ai?.active_strategy || 'deterministic');
    } catch (err) {
      console.error(err);
    }
  };

  const handleSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    setFeedback(null);
    try {
      const payload = {
        active_strategy: strategy
      };
      if (pgPassword.trim()) payload.postgres_password = pgPassword.trim();
      if (geminiKey.trim()) payload.gemini_api_key = geminiKey.trim();
      if (openaiKey.trim()) payload.openai_api_key = openaiKey.trim();

      const res = await updateSettings(payload);
      setFeedback({ type: 'success', message: res.message });
      await loadStatus();
      if (onSettingsUpdated) onSettingsUpdated();
    } catch (err) {
      setFeedback({ type: 'error', message: err.message });
    } finally {
      setSaving(false);
    }
  };

  if (!isOpen) return null;

  const isPgConnected = status?.database?.is_postgres;

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()} style={{ maxWidth: 620 }}>
        <div className="modal-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <Database size={20} color="#818cf8" />
            <div>
              <h3 style={{ fontSize: '1.2rem', fontWeight: 700 }}>System Settings & Credentials</h3>
              <p style={{ fontSize: '0.78rem', color: '#94a3b8' }}>
                Configure PostgreSQL 18 and Google Gemini API keys
              </p>
            </div>
          </div>
          <button 
            onClick={onClose}
            style={{ background: 'none', border: 'none', color: '#94a3b8', cursor: 'pointer' }}
          >
            <X size={20} />
          </button>
        </div>

        <form onSubmit={handleSave} className="modal-body">
          {feedback && (
            <div style={{
              padding: 12,
              borderRadius: 8,
              marginBottom: 16,
              background: feedback.type === 'success' ? 'rgba(16, 185, 129, 0.12)' : 'rgba(239, 68, 68, 0.12)',
              border: `1px solid ${feedback.type === 'success' ? 'rgba(16, 185, 129, 0.3)' : 'rgba(239, 68, 68, 0.3)'}`,
              display: 'flex',
              alignItems: 'center',
              gap: 8,
              fontSize: '0.85rem',
              color: feedback.type === 'success' ? '#34d399' : '#f87171'
            }}>
              {feedback.type === 'success' ? <CheckCircle2 size={16} /> : <AlertTriangle size={16} />}
              <span>{feedback.message}</span>
            </div>
          )}

          {/* Database Section */}
          <div style={{ padding: 16, borderRadius: 8, background: '#090d16', border: '1px solid var(--border)', marginBottom: 20 }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 10 }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                <Database size={16} color={isPgConnected ? '#10b981' : '#f59e0b'} />
                <span style={{ fontWeight: 700, fontSize: '0.9rem' }}>PostgreSQL 18 Database</span>
              </div>
              <span style={{
                fontSize: '0.72rem',
                padding: '2px 8px',
                borderRadius: 4,
                background: isPgConnected ? 'rgba(16, 185, 129, 0.2)' : 'rgba(245, 158, 11, 0.2)',
                color: isPgConnected ? '#34d399' : '#fbbf24'
              }}>
                {status?.database?.status || 'Detecting...'}
              </span>
            </div>

            <p style={{ fontSize: '0.78rem', color: '#94a3b8', marginBottom: 12 }}>
              Local service: <code>localhost:5432</code>, User: <code>postgres</code>. Enter your password below to connect and initialize <code>ai_legal_db</code>. (If empty, fallback SQLite storage is active).
            </p>

            <div className="form-group">
              <label className="form-label">PostgreSQL Password (for 'postgres'):</label>
              <input
                type="password"
                className="form-input"
                placeholder="Enter your local PostgreSQL password"
                value={pgPassword}
                onChange={(e) => setPgPassword(e.target.value)}
              />
            </div>
          </div>

          {/* AI Strategy & Gemini API Key */}
          <div style={{ padding: 16, borderRadius: 8, background: '#090d16', border: '1px solid var(--border)', marginBottom: 20 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 10 }}>
              <Sparkles size={16} color="#818cf8" />
              <span style={{ fontWeight: 700, fontSize: '0.9rem' }}>LLM Provider & Strategy Selection</span>
            </div>

            <div className="form-group" style={{ marginBottom: 14 }}>
              <label className="form-label">Active AI Model Strategy:</label>
              <select
                className="form-select"
                value={strategy}
                onChange={(e) => setStrategy(e.target.value)}
              >
                <option value="deterministic">Deterministic Statutory Rule Engine (Offline & Instant - Viva Ready)</option>
                <option value="gemini">Google Gemini (gemini-flash-latest via API)</option>
                <option value="openai">OpenAI (gpt-4o-mini via API)</option>
              </select>
            </div>

            <div className="form-group" style={{ marginBottom: 12 }}>
              <label className="form-label">Google Gemini API Key:</label>
              <input
                type="password"
                className="form-input"
                placeholder={status?.ai?.has_gemini_key ? "Key is already configured (leave blank to keep)" : "AIzaSy..."}
                value={geminiKey}
                onChange={(e) => setGeminiKey(e.target.value)}
              />
              <span style={{ fontSize: '0.75rem', color: '#64748b' }}>
                Required only when using Google Gemini strategy.
              </span>
            </div>

            <div className="form-group">
              <label className="form-label">OpenAI API Key (Optional):</label>
              <input
                type="password"
                className="form-input"
                placeholder={status?.ai?.has_openai_key ? "Key is already configured" : "sk-..."}
                value={openaiKey}
                onChange={(e) => setOpenaiKey(e.target.value)}
              />
            </div>
          </div>

          <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 10 }}>
            <button type="button" className="btn btn-secondary" onClick={onClose}>
              Cancel
            </button>
            <button type="submit" className="btn btn-primary" disabled={saving}>
              {saving ? 'Applying...' : 'Save & Reconnect'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
