const API_BASE = '/api';

function getAuthHeader() {
  const token = localStorage.getItem('legal_assistant_token');
  return token ? { 'Authorization': `Bearer ${token}` } : {};
}

export async function fetchDocumentTypes() {
  const res = await fetch(`${API_BASE}/documents/types`);
  if (!res.ok) throw new Error('Failed to fetch document types');
  return res.json();
}

export async function validateDocumentInput(documentType, inputData) {
  const res = await fetch(`${API_BASE}/documents/validate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ document_type: documentType, input_data: inputData })
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || 'Validation failed');
  }
  return res.json();
}

export async function generateDocument(documentType, inputData, title) {
  const res = await fetch(`${API_BASE}/documents/generate`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      ...getAuthHeader()
    },
    body: JSON.stringify({
      document_type: documentType,
      input_data: inputData,
      title: title || undefined
    })
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || 'Generation failed');
  }
  return res.json();
}

export async function fetchDocumentList() {
  const res = await fetch(`${API_BASE}/documents/list`, {
    headers: { ...getAuthHeader() }
  });
  if (!res.ok) throw new Error('Failed to list documents');
  return res.json();
}

export async function fetchDocumentDetails(documentId) {
  const res = await fetch(`${API_BASE}/documents/${documentId}`, {
    headers: { ...getAuthHeader() }
  });
  if (!res.ok) throw new Error('Failed to fetch document details');
  return res.json();
}

export async function updateDocumentContent(documentId, content, changeSummary) {
  const res = await fetch(`${API_BASE}/documents/${documentId}`, {
    method: 'PUT',
    headers: {
      'Content-Type': 'application/json',
      ...getAuthHeader()
    },
    body: JSON.stringify({
      content,
      change_summary: changeSummary || 'Manual revision'
    })
  });
  if (!res.ok) throw new Error('Failed to update document');
  return res.json();
}

export async function explainClause(documentType, clauseTitle, clauseText) {
  const res = await fetch(`${API_BASE}/documents/explain-clause`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      document_type: documentType,
      clause_title: clauseTitle,
      clause_text: clauseText
    })
  });
  if (!res.ok) throw new Error('Failed to explain clause');
  return res.json();
}

export async function suggestClause(documentType, clauseName) {
  const res = await fetch(`${API_BASE}/documents/suggest-clause`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      document_type: documentType,
      clause_name: clauseName
    })
  });
  if (!res.ok) throw new Error('Failed to suggest clause');
  return res.json();
}

export async function fetchDesignPatternsOverview() {
  const res = await fetch(`${API_BASE}/patterns/overview`);
  if (!res.ok) throw new Error('Failed to fetch patterns overview');
  return res.json();
}

export async function fetchSystemStatus() {
  const res = await fetch(`${API_BASE}/settings/status`);
  if (!res.ok) throw new Error('Failed to fetch system status');
  return res.json();
}

export async function updateSettings(settingsPayload) {
  const res = await fetch(`${API_BASE}/settings/update`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(settingsPayload)
  });
  if (!res.ok) throw new Error('Failed to update settings');
  return res.json();
}

export async function quickDemoLogin() {
  const res = await fetch(`${API_BASE}/auth/quick-demo-login`, {
    method: 'POST'
  });
  if (!res.ok) throw new Error('Demo login failed');
  const data = await res.json();
  if (data.access_token) {
    localStorage.setItem('legal_assistant_token', data.access_token);
  }
  return data;
}

export async function loginUser(email, password) {
  const res = await fetch(`${API_BASE}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password })
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || 'Login failed');
  }
  const data = await res.json();
  if (data.access_token) {
    localStorage.setItem('legal_assistant_token', data.access_token);
  }
  return data;
}

export async function registerUser(email, password, fullName) {
  const res = await fetch(`${API_BASE}/auth/register`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password, full_name: fullName })
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || 'Registration failed');
  }
  const data = await res.json();
  if (data.access_token) {
    localStorage.setItem('legal_assistant_token', data.access_token);
  }
  return data;
}

export async function fetchBenchmarksList() {
  const res = await fetch(`${API_BASE}/documents/benchmarks/list`);
  if (!res.ok) throw new Error('Failed to fetch benchmark standards');
  return res.json();
}

export async function validateDocumentBenchmark(documentId) {
  const res = await fetch(`${API_BASE}/documents/${documentId}/benchmark-validate`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      ...getAuthHeader()
    }
  });
  if (!res.ok) throw new Error('Benchmark validation failed');
  return res.json();
}

export async function getCurrentUser() {
  const token = localStorage.getItem('legal_assistant_token');
  if (!token) return { authenticated: false };
  try {
    const res = await fetch(`${API_BASE}/auth/me`, {
      headers: { ...getAuthHeader() }
    });
    if (!res.ok) return { authenticated: false };
    return res.json();
  } catch {
    return { authenticated: false };
  }
}
