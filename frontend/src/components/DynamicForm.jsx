import React, { useState, useEffect } from 'react';
import { Play, Sparkles, CheckCircle2, AlertTriangle, Calculator, FileText } from 'lucide-react';

const SAMPLE_DATA_PRESETS = {
  "Rental Agreement": {
    landlord_name: "Ramesh Chandra Sharma",
    landlord_address: "Flat 402, Green Valley Apartments, Koramangala, Bengaluru, Karnataka",
    tenant_name: "Vignesh Sundaram",
    tenant_address: "Plot 12, Gandhi Nagar, Adyar, Chennai, Tamil Nadu",
    property_address: "Apt 104, Tower B, Prestige Palms, Whitefield Main Road, Bengaluru - 560066",
    monthly_rent: 38000,
    security_deposit: 150000,
    lease_duration_months: 11,
    commencement_date: new Date().toISOString().split('T')[0],
    notice_period_days: 30,
    jurisdiction_city: "Bengaluru, Karnataka"
  },
  "Non-Disclosure Agreement (NDA)": {
    disclosing_party: "Nexus Innovations Technologies Pvt. Ltd.",
    disclosing_address: "101 Cyber Hub, Outer Ring Road, Bellandur, Bengaluru",
    receiving_party: "Alpha Solutions LLP",
    receiving_address: "45 Business Bay, Bandra Kurla Complex, Mumbai, Maharashtra",
    purpose: "Evaluating strategic technical collaboration, custom microservices API integration, and enterprise software partnership",
    confidential_scope: "Source code, proprietary AI system prompt architectures, client databases, financial records, and confidential technical roadmaps",
    confidentiality_period_years: 3,
    effective_date: new Date().toISOString().split('T')[0],
    jurisdiction_city: "Bengaluru, Karnataka"
  },
  "Employment Contract": {
    company_name: "Apex Software Technologies Pvt. Ltd.",
    company_address: "7th Floor, Cyber Towers, Hitec City, Madhapur, Hyderabad, Telangana",
    employee_name: "Ananya Sen",
    employee_address: "Flat 301, Lakeview Residency, Gachibowli, Hyderabad",
    designation: "Lead AI Systems Engineer",
    annual_ctc: 2400000,
    joining_date: new Date().toISOString().split('T')[0],
    probation_months: 6,
    notice_period_days: 60,
    jurisdiction_city: "Hyderabad, Telangana"
  },
  "Service Agreement": {
    client_name: "Horizon Retail Enterprise Ltd.",
    client_address: "Level 4, Express Towers, Nariman Point, Mumbai, Maharashtra",
    provider_name: "CloudMatrix Digital Agency LLP",
    provider_address: "Indiranagar 100ft Road, HAL 2nd Stage, Bengaluru, Karnataka",
    scope_of_work: "Full-stack enterprise ERP modernization, automated legal compliance workflows, cloud infrastructure optimization, and 24/7 SLA maintenance",
    total_fee: 1450000,
    payment_terms: "30% mobilization advance, 40% upon staging milestone acceptance, 30% upon final production sign-off",
    commencement_date: new Date().toISOString().split('T')[0],
    jurisdiction_city: "Mumbai, Maharashtra"
  },
  "Partnership Agreement": {
    firm_name: "Apex Legal Tech Partners",
    principal_office: "501 Commerce Centre, MG Road, Shivaji Nagar, Pune, Maharashtra",
    partner1_name: "Rohan Verma",
    partner1_capital: 750000,
    partner2_name: "Priya Kulkarni",
    partner2_capital: 750000,
    business_nature: "Automated legal technology advisory, software compliance auditing, and contract lifecycle management services",
    profit_sharing_ratio: "50:50 (Equal sharing of profits and losses)",
    commencement_date: new Date().toISOString().split('T')[0],
    jurisdiction_city: "Pune, Maharashtra"
  }
};

export function DynamicForm({ selectedDoc, onSubmit, isGenerating }) {
  const [formData, setFormData] = useState({});
  const [validationErrors, setValidationErrors] = useState([]);

  useEffect(() => {
    if (selectedDoc) {
      // Initialize with empty or default values
      const initial = {};
      selectedDoc.fields.forEach(f => {
        initial[f.name] = '';
      });
      setFormData(initial);
      setValidationErrors([]);
    }
  }, [selectedDoc]);

  const handleChange = (name, value) => {
    setFormData(prev => ({ ...prev, [name]: value }));
  };

  const handleApplyPreset = () => {
    if (selectedDoc && SAMPLE_DATA_PRESETS[selectedDoc.type]) {
      setFormData(SAMPLE_DATA_PRESETS[selectedDoc.type]);
      setValidationErrors([]);
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    const missing = [];
    selectedDoc.fields.forEach(f => {
      if (f.required && (!formData[f.name] || String(formData[f.name]).trim() === '')) {
        missing.push(f.label);
      }
    });

    if (missing.length > 0) {
      setValidationErrors(missing);
      return;
    }

    setValidationErrors([]);
    onSubmit(selectedDoc.type, formData);
  };

  if (!selectedDoc) return null;

  return (
    <div className="glass-panel" style={{ padding: 28, margin: '20px 0' }}>
      <div style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        flexWrap: 'wrap',
        gap: 16,
        paddingBottom: 20,
        borderBottom: '1px solid var(--border)'
      }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 4 }}>
            <span className="pattern-badge">Tool Use & Dynamic Schema</span>
            <span style={{ fontSize: '0.8rem', color: '#94a3b8' }}>Document: {selectedDoc.type}</span>
          </div>
          <h3 style={{ fontSize: '1.4rem', fontWeight: 700 }}>Structured Parameter Input</h3>
        </div>

        {/* Quick Fill Button for Viva Demonstrations */}
        <button
          type="button"
          className="btn btn-secondary btn-sm"
          onClick={handleApplyPreset}
          style={{ background: 'rgba(99, 102, 241, 0.15)', borderColor: 'rgba(99, 102, 241, 0.4)' }}
        >
          <Sparkles size={15} color="#818cf8" />
          <span>Auto-Fill Real Scenario</span>
        </button>
      </div>

      {validationErrors.length > 0 && (
        <div style={{
          marginTop: 16,
          padding: 14,
          borderRadius: 8,
          background: 'rgba(239, 68, 68, 0.12)',
          border: '1px solid rgba(239, 68, 68, 0.3)',
          display: 'flex',
          alignItems: 'flex-start',
          gap: 10
        }}>
          <AlertTriangle size={18} color="#ef4444" style={{ flexShrink: 0, marginTop: 2 }} />
          <div>
            <div style={{ fontWeight: 600, color: '#fca5a5', fontSize: '0.88rem' }}>Required Parameters Missing:</div>
            <ul style={{ margin: '6px 0 0 16px', fontSize: '0.82rem', color: '#fecaca' }}>
              {validationErrors.map((err, i) => (
                <li key={i}>{err}</li>
              ))}
            </ul>
          </div>
        </div>
      )}

      <form onSubmit={handleSubmit}>
        <div className="form-grid">
          {selectedDoc.fields.map((field) => {
            const isTextarea = field.type === 'textarea';
            return (
              <div
                key={field.name}
                className={`form-group ${isTextarea ? 'full-width' : ''}`}
              >
                <label className="form-label">
                  {field.label} {field.required && <span style={{ color: '#f43f5e' }}>*</span>}
                </label>
                {isTextarea ? (
                  <textarea
                    className="form-textarea"
                    rows={3}
                    placeholder={field.placeholder}
                    value={formData[field.name] || ''}
                    onChange={(e) => handleChange(field.name, e.target.value)}
                  />
                ) : (
                  <input
                    className="form-input"
                    type={field.type}
                    placeholder={field.placeholder}
                    value={formData[field.name] || ''}
                    onChange={(e) => handleChange(field.name, e.target.value)}
                  />
                )}
              </div>
            );
          })}
        </div>

        <div style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          marginTop: 24,
          paddingTop: 20,
          borderTop: '1px solid var(--border)',
          flexWrap: 'wrap',
          gap: 16
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 12, color: '#94a3b8', fontSize: '0.85rem' }}>
            <Calculator size={16} color="#0ea5e9" />
            <span>Stamp Duty & Jurisdiction Verification will run automatically in Prompt Chain</span>
          </div>

          <button
            type="submit"
            className="btn btn-primary"
            disabled={isGenerating}
            style={{ minWidth: 200 }}
          >
            {isGenerating ? (
              <>
                <div className="status-indicator" style={{ animation: 'pulse 1s infinite' }}></div>
                <span>Executing AI Chain...</span>
              </>
            ) : (
              <>
                <Play size={16} />
                <span>Generate Legal Draft</span>
              </>
            )}
          </button>
        </div>
      </form>
    </div>
  );
}
