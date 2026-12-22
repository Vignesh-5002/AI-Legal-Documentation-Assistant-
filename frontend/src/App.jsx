import React, { useState, useEffect } from 'react';
import { 
  fetchDocumentTypes, generateDocument, fetchDocumentList, 
  fetchDocumentDetails, fetchSystemStatus, getCurrentUser, quickDemoLogin 
} from './api';
import { Navbar } from './components/Navbar';
import { DocumentSelector } from './components/DocumentSelector';
import { DynamicForm } from './components/DynamicForm';
import { GenerationPipeline } from './components/GenerationPipeline';
import { DocumentEditor } from './components/DocumentEditor';
import { PatternInspectorModal } from './components/PatternInspectorModal';
import { SettingsModal } from './components/SettingsModal';
import { ExportModal } from './components/ExportModal';
import { BenchmarkModal } from './components/BenchmarkModal';
import { FileText, Plus, Clock, ShieldCheck, Sparkles, AlertCircle } from 'lucide-react';

export default function App() {
  const [documentTypes, setDocumentTypes] = useState([]);
  const [selectedDoc, setSelectedDoc] = useState(null);
  const [isGenerating, setIsGenerating] = useState(false);
  const [pipelineTrace, setPipelineTrace] = useState([]);
  const [retrievedStatutes, setRetrievedStatutes] = useState([]);
  const [activeStep, setActiveStep] = useState(1);

  // Active view: 'hub' or 'editor'
  const [view, setView] = useState('hub');
  const [currentDocument, setCurrentDocument] = useState(null);
  const [recentDocs, setRecentDocs] = useState([]);

  // Modals
  const [isPatternModalOpen, setIsPatternModalOpen] = useState(false);
  const [isSettingsModalOpen, setIsSettingsModalOpen] = useState(false);
  const [isExportModalOpen, setIsExportModalOpen] = useState(false);
  const [isBenchmarkModalOpen, setIsBenchmarkModalOpen] = useState(false);

  // User & System Status
  const [user, setUser] = useState({ authenticated: false });
  const [systemStatus, setSystemStatus] = useState(null);
  const [generationError, setGenerationError] = useState(null);

  useEffect(() => {
    initApp();
  }, []);

  const initApp = async () => {
    try {
      const [typesRes, statusRes, userRes, docsRes] = await Promise.allSettled([
        fetchDocumentTypes(),
        fetchSystemStatus(),
        getCurrentUser(),
        fetchDocumentList()
      ]);

      if (typesRes.status === 'fulfilled') {
        const types = typesRes.value.supported_documents || [];
        setDocumentTypes(types);
        if (types.length > 0) setSelectedDoc(types[0]);
      }
      if (statusRes.status === 'fulfilled') setSystemStatus(statusRes.value);
      if (userRes.status === 'fulfilled') setUser(userRes.value);
      if (docsRes.status === 'fulfilled') setRecentDocs(docsRes.value || []);
    } catch (err) {
      console.error('App init error:', err);
    }
  };

  const handleQuickLogin = async () => {
    try {
      const res = await quickDemoLogin();
      setUser({ authenticated: true, user: res.user });
      const docs = await fetchDocumentList();
      setRecentDocs(docs);
    } catch (err) {
      alert(`Login failed: ${err.message}`);
    }
  };

  const handleGenerate = async (docType, formData) => {
    setIsGenerating(true);
    setGenerationError(null);
    setPipelineTrace([]);
    setActiveStep(1);

    // Visual step progression simulator for Prompt Chaining UI
    const stepTimer = setInterval(() => {
      setActiveStep((prev) => (prev < 4 ? prev + 1 : prev));
    }, 600);

    try {
      const res = await generateDocument(docType, formData);
      clearInterval(stepTimer);
      setActiveStep(5);
      setPipelineTrace(res.chain_trace || []);
      setRetrievedStatutes(res.retrieved_statutes || []);

      // Fetch full document with observer logs and critique
      const fullDoc = await fetchDocumentDetails(res.document_id);
      setCurrentDocument(fullDoc);

      // Refresh recent list
      const docs = await fetchDocumentList();
      setRecentDocs(docs);

      // Transition to Editor after brief pipeline review
      setTimeout(() => {
        setView('editor');
        setIsGenerating(false);
      }, 1000);

    } catch (err) {
      clearInterval(stepTimer);
      setIsGenerating(false);
      setGenerationError(err.message || 'Generation failed');
    }
  };

  const handleOpenExistingDoc = async (docId) => {
    try {
      const doc = await fetchDocumentDetails(docId);
      setCurrentDocument(doc);
      setView('editor');
    } catch (err) {
      alert(`Failed to load document: ${err.message}`);
    }
  };

  const handleRefreshDoc = async (docId) => {
    try {
      const doc = await fetchDocumentDetails(docId);
      setCurrentDocument(doc);
      const docs = await fetchDocumentList();
      setRecentDocs(docs);
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="app-container">
      {/* Top Navigation Bar */}
      <Navbar
        systemStatus={systemStatus}
        user={user}
        onOpenSettings={() => setIsSettingsModalOpen(true)}
        onOpenPatterns={() => setIsPatternModalOpen(true)}
        onOpenBenchmarks={() => setIsBenchmarkModalOpen(true)}
        onQuickLogin={handleQuickLogin}
      />

      {/* Main Content Area */}
      {view === 'hub' ? (
        <div>
          {/* Welcome Hero Banner */}
          <div className="glass-panel" style={{ padding: '32px 36px', marginBottom: 28, position: 'relative', overflow: 'hidden' }}>
            <div style={{ maxWidth: 800 }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 12 }}>
                <span className="pattern-badge">RAG + 4 GoF Patterns + 4 AI Patterns</span>
                <span style={{ fontSize: '0.8rem', color: '#818cf8', fontWeight: 600 }}>Grounding in India Code & Official Acts</span>
              </div>
              <h1 style={{ fontSize: '2.4rem', fontWeight: 800, lineHeight: 1.15, letterSpacing: '-0.02em', marginBottom: 14 }}>
                Precision Legal Drafting Powered by RAG & Design Patterns
              </h1>
              <p style={{ fontSize: '1.02rem', color: '#94a3b8', lineHeight: 1.6 }}>
                Synthesize enforceable Indian agreements grounded in the Indian Contract Act, Transfer of Property Act, IT Act, and Partnership Act. Demonstrates <strong>Factory</strong>, <strong>Strategy</strong>, <strong>Singleton</strong>, and <strong>Observer</strong> patterns with <strong>Prompt Chaining</strong> and <strong>Reflection</strong>.
              </p>
            </div>
          </div>

          {/* Document Type Selector (Factory Pattern) */}
          <DocumentSelector
            documentTypes={documentTypes}
            selectedType={selectedDoc?.type}
            onSelect={(doc) => setSelectedDoc(doc)}
          />

          {/* Generation Error Alert if any */}
          {generationError && (
            <div style={{
              padding: 16,
              borderRadius: 8,
              background: 'rgba(239, 68, 68, 0.15)',
              border: '1px solid rgba(239, 68, 68, 0.4)',
              display: 'flex',
              alignItems: 'center',
              gap: 12,
              marginBottom: 20
            }}>
              <AlertCircle size={20} color="#ef4444" />
              <div>
                <div style={{ fontWeight: 700, color: '#fca5a5' }}>Execution Error:</div>
                <div style={{ fontSize: '0.86rem', color: '#fecaca' }}>{generationError}</div>
              </div>
            </div>
          )}

          {/* Prompt Chaining Visualizer (Active during generation or right after) */}
          {(isGenerating || pipelineTrace.length > 0) && (
            <GenerationPipeline
              traceSteps={pipelineTrace}
              currentStep={activeStep}
              isGenerating={isGenerating}
              retrievedStatutes={retrievedStatutes}
            />
          )}

          {/* Dynamic Information Form (Input Collection) */}
          <DynamicForm
            selectedDoc={selectedDoc}
            onSubmit={handleGenerate}
            isGenerating={isGenerating}
          />

          {/* Saved Documents Section */}
          {recentDocs.length > 0 && (
            <div style={{ marginTop: 40 }}>
              <h3 style={{ fontSize: '1.3rem', fontWeight: 700, marginBottom: 16 }}>
                Saved Legal Documents & Audit Records
              </h3>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))', gap: 16 }}>
                {recentDocs.map((d) => (
                  <div
                    key={d.id}
                    className="glass-panel"
                    style={{ padding: 18, cursor: 'pointer', transition: 'all 0.2s' }}
                    onClick={() => handleOpenExistingDoc(d.id)}
                  >
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 8 }}>
                      <span className="brand-badge">{d.document_type}</span>
                      <span style={{ fontSize: '0.75rem', color: '#64748b' }}>
                        {d.updated_at ? new Date(d.updated_at).toLocaleDateString() : ''}
                      </span>
                    </div>
                    <h4 style={{ fontSize: '1rem', fontWeight: 700, marginBottom: 6 }}>{d.title}</h4>
                    <span style={{ fontSize: '0.8rem', color: '#818cf8', fontWeight: 600 }}>
                      Open in Split-Screen Reviewer →
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      ) : (
        /* Split-Screen Reviewer & Document Editor */
        <DocumentEditor
          key={currentDocument?.id}
          document={currentDocument}
          onBack={() => setView('hub')}
          onOpenExport={() => setIsExportModalOpen(true)}
          onRefreshDocument={handleRefreshDoc}
        />
      )}

      {/* Interactive Viva / Design Patterns Inspector Modal */}
      <PatternInspectorModal
        isOpen={isPatternModalOpen}
        onClose={() => setIsPatternModalOpen(false)}
        onStrategyChanged={async () => {
          const s = await fetchSystemStatus();
          setSystemStatus(s);
        }}
      />

      {/* Settings Modal (PostgreSQL & Gemini Config) */}
      <SettingsModal
        isOpen={isSettingsModalOpen}
        onClose={() => setIsSettingsModalOpen(false)}
        onSettingsUpdated={async () => {
          const s = await fetchSystemStatus();
          setSystemStatus(s);
        }}
      />

      {/* Export Modal (PDF / DOCX download) */}
      <ExportModal
        isOpen={isExportModalOpen}
        onClose={() => setIsExportModalOpen(false)}
        document={currentDocument}
      />

      {/* Ground-Truth Legal Benchmarks & Validation Modal */}
      <BenchmarkModal
        isOpen={isBenchmarkModalOpen}
        onClose={() => setIsBenchmarkModalOpen(false)}
        documentId={currentDocument?.id || null}
        initialTab={currentDocument ? 'validation' : 'library'}
      />
    </div>
  );
}
