import React from 'react';
import { FileText, Download, CheckCircle2, X } from 'lucide-react';

export function ExportModal({ isOpen, onClose, document }) {
  if (!isOpen || !document) return null;

  const handleDownload = (format) => {
    const url = `/api/documents/${document.id}/export?format=${format}`;
    const a = window.document.createElement('a');
    a.href = url;
    a.target = '_blank';
    window.document.body.appendChild(a);
    a.click();
    window.document.body.removeChild(a);
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()} style={{ maxWidth: 520 }}>
        <div className="modal-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <Download size={20} color="#818cf8" />
            <div>
              <h3 style={{ fontSize: '1.2rem', fontWeight: 700 }}>Export Legal Document</h3>
              <p style={{ fontSize: '0.78rem', color: '#94a3b8' }}>
                Generate legally structured, formatted files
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

        <div className="modal-body">
          <div style={{ padding: 16, borderRadius: 8, background: '#090d16', border: '1px solid var(--border)', marginBottom: 20 }}>
            <div style={{ fontWeight: 700, fontSize: '0.95rem', color: '#f8fafc', marginBottom: 4 }}>
              {document.title}
            </div>
            <div style={{ fontSize: '0.8rem', color: '#818cf8', marginBottom: 8 }}>
              Type: {document.document_type}
            </div>
            <div style={{ fontSize: '0.78rem', color: '#94a3b8' }}>
              Includes standard legal execution blocks, statutory citations, and formal recitals.
            </div>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
            <button
              className="btn btn-primary"
              onClick={() => handleDownload('pdf')}
              style={{ padding: 14, justifyContent: 'flex-start' }}
            >
              <FileText size={18} />
              <div style={{ textAlign: 'left', marginLeft: 6 }}>
                <div style={{ fontWeight: 700, fontSize: '0.9rem' }}>Download as PDF (.pdf)</div>
                <div style={{ fontSize: '0.75rem', opacity: 0.85 }}>Generated using ReportLab engine with formal margins</div>
              </div>
            </button>

            <button
              className="btn btn-secondary"
              onClick={() => handleDownload('docx')}
              style={{ padding: 14, justifyContent: 'flex-start', border: '1px solid var(--border)' }}
            >
              <FileText size={18} color="#0ea5e9" />
              <div style={{ textAlign: 'left', marginLeft: 6 }}>
                <div style={{ fontWeight: 700, fontSize: '0.9rem' }}>Download as Word (.docx)</div>
                <div style={{ fontSize: '0.75rem', color: '#94a3b8' }}>Editable Microsoft Word format using python-docx</div>
              </div>
            </button>
          </div>

          <div style={{ marginTop: 20, padding: 12, borderRadius: 6, background: 'rgba(255,255,255,0.02)', fontSize: '0.75rem', color: '#64748b' }}>
            <span style={{ fontWeight: 600, color: '#94a3b8' }}>Statutory Disclaimer: </span>
            This AI-assisted document provides general legal drafting grounded in public statutes and does not substitute for tailored legal advice by an enrolled advocate.
          </div>
        </div>
      </div>
    </div>
  );
}
