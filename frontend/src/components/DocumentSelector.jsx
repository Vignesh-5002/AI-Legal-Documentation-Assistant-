import React from 'react';
import { Home, ShieldCheck, Briefcase, Handshake, Users, ChevronRight, FileCheck } from 'lucide-react';

const ICON_MAP = {
  Home: Home,
  ShieldCheck: ShieldCheck,
  Briefcase: Briefcase,
  Handshake: Handshake,
  Users: Users
};

export function DocumentSelector({ documentTypes, selectedType, onSelect }) {
  return (
    <div style={{ margin: '16px 0 32px 0' }}>
      <div style={{ marginBottom: 20 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 6 }}>
          <span className="pattern-badge">Factory Pattern (Creational)</span>
          <span style={{ fontSize: '0.8rem', color: '#94a3b8' }}>DocumentFactory.create(type)</span>
        </div>
        <h2 style={{ fontSize: '1.75rem', fontWeight: 800 }}>Select Legal Document Type</h2>
        <p style={{ color: '#94a3b8', fontSize: '0.95rem' }}>
          Choose from 5 specialized legal agreements grounded in Indian statutory legislation.
        </p>
      </div>

      <div className="doc-grid">
        {documentTypes.map((doc) => {
          const IconComponent = ICON_MAP[doc.icon] || FileCheck;
          const isSelected = selectedType === doc.type;

          return (
            <div
              key={doc.type}
              className={`doc-card ${isSelected ? 'selected' : ''}`}
              onClick={() => onSelect(doc)}
            >
              <div className="doc-card-icon">
                <IconComponent size={24} />
              </div>
              <h3 className="doc-card-title">{doc.type}</h3>
              <p className="doc-card-desc">{doc.description}</p>

              <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6, marginBottom: 16 }}>
                <span style={{
                  fontSize: '0.72rem',
                  padding: '2px 8px',
                  borderRadius: 4,
                  background: 'rgba(255,255,255,0.05)',
                  color: '#cbd5e1'
                }}>
                  {doc.mandatory_clauses_count} Statutory Clauses
                </span>
                <span style={{
                  fontSize: '0.72rem',
                  padding: '2px 8px',
                  borderRadius: 4,
                  background: 'rgba(255,255,255,0.05)',
                  color: '#cbd5e1'
                }}>
                  {doc.required_fields_count} Parameters
                </span>
              </div>

              <div style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                color: isSelected ? '#818cf8' : '#64748b',
                fontSize: '0.86rem',
                fontWeight: 600
              }}>
                <span>{isSelected ? 'Active Selection' : 'Configure Draft'}</span>
                <ChevronRight size={16} />
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
