import React from 'react';
import { Shield, Sparkles, Database, Settings as SettingsIcon, BookOpen, UserCheck, Layers, Scale } from 'lucide-react';

export function Navbar({ systemStatus, onOpenSettings, onOpenPatterns, onOpenBenchmarks, user, onQuickLogin }) {
  const isPostgres = systemStatus?.database?.is_postgres;
  const activeStrategy = systemStatus?.ai?.active_strategy || 'deterministic';

  return (
    <header className="navbar">
      <div className="nav-brand">
        <div style={{
          width: 38,
          height: 38,
          borderRadius: 10,
          background: 'linear-gradient(135deg, #4f46e5 0%, #0ea5e9 100%)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          boxShadow: '0 0 15px rgba(79, 70, 229, 0.4)'
        }}>
          <Shield size={22} color="#ffffff" />
        </div>
        <div style={{ display: 'flex', flexDirection: 'column' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <span style={{ fontWeight: 800, letterSpacing: '-0.03em' }}>LexiCraft</span>
            <span style={{ color: '#818cf8', fontWeight: 600 }}>AI</span>
            <span className="brand-badge">RAG & Design Patterns</span>
          </div>
          <span style={{ fontSize: '0.72rem', color: '#64748b', fontWeight: 500 }}>
            Automated Indian Legal Documentation Assistant
          </span>
        </div>
      </div>

      <div className="nav-actions">
        {/* PostgreSQL status indicator */}
        <div className="status-pill" title={systemStatus?.database?.status}>
          <Database size={14} color={isPostgres ? '#10b981' : '#f59e0b'} />
          <span>{isPostgres ? 'PostgreSQL 18' : 'SQLite (Active)'}</span>
          <div className={`status-indicator ${isPostgres ? '' : 'warning'}`}></div>
        </div>

        {/* AI Strategy indicator */}
        <div className="status-pill">
          <Sparkles size={14} color="#818cf8" />
          <span style={{ textTransform: 'capitalize' }}>Strategy: {activeStrategy}</span>
        </div>

        {/* Ground-Truth Legal Benchmarks Button */}
        <button className="btn btn-secondary btn-sm" onClick={onOpenBenchmarks} style={{ borderColor: 'rgba(16, 185, 129, 0.4)' }} title="Ground-Truth Real Document Benchmarks">
          <Scale size={15} color="#10b981" />
          <span>Real Benchmarks</span>
        </button>

        {/* Viva / Design Pattern Inspector Toggle */}
        <button className="btn btn-secondary btn-sm" onClick={onOpenPatterns} style={{ borderColor: 'rgba(99, 102, 241, 0.4)' }}>
          <Layers size={15} color="#818cf8" />
          <span>Patterns Showcase</span>
        </button>

        {/* Settings button */}
        <button className="btn btn-secondary btn-sm" onClick={onOpenSettings} title="Configure PostgreSQL & LLM API Keys">
          <SettingsIcon size={15} />
          <span>Settings</span>
        </button>

        {/* User state / Quick login */}
        {user?.authenticated ? (
          <div className="status-pill" style={{ borderColor: 'rgba(16, 185, 129, 0.3)' }}>
            <UserCheck size={14} color="#10b981" />
            <span style={{ fontWeight: 600, color: '#f8fafc' }}>{user.user?.full_name?.split(' ')[0]}</span>
          </div>
        ) : (
          <button className="btn btn-primary btn-sm" onClick={onQuickLogin} title="Instant demo login for project viva">
            Demo Login
          </button>
        )}
      </div>
    </header>
  );
}
