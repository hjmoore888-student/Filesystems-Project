const USE_MOCK = false;
const BASE_URL = "";

const clone = x => JSON.parse(JSON.stringify(x));

// ---------- mock data (persisted in sessionStorage while building) ----------
const defaultPatients = {
  '622-34-3333': { ssn: '622-34-3333', name: 'Lucas Scott', dob: '1980-06-18',
    street: '654 Maple St', city: 'Rolla', state: 'MO', zip: '65401',
    phones: ['573-555-1005'], notes: 'Patient reported chest discomfort.' },
  '222-33-8962': { ssn: '222-33-8962', name: 'Rory Gilmore', dob: '1994-12-12',
    street: '246 Birch St', city: 'Rolla', state: 'MO', zip: '65401',
    phones: ['573-555-1007'], notes: 'Patient reported frequent headaches.' }
};
const defaultVisits = {
  1: { visitId: 1, ssn: '622-34-3333', name: 'Lucas Scott', visitDate: '2026-01-10',
       departmentId: 1, department: 'Cardiology', reasons: ['Chest discomfort'],
       diagnoses: [{ id: 1, name: 'Hypertension' }], recommendations: ['Cardiology follow-up'] },
  2: { visitId: 2, ssn: '222-33-8962', name: 'Rory Gilmore', visitDate: '2026-02-15',
       departmentId: 3, department: 'Neurology', reasons: ['Frequent headaches'],
       diagnoses: [{ id: 2, name: 'Migraine' }], recommendations: ['Neurology consultation'] }
};

function loadMock(key, fallback) {
  try { return JSON.parse(sessionStorage.getItem(key)) || clone(fallback); }
  catch { return clone(fallback); }
}
const mockPatients = loadMock('mockPatients', defaultPatients);
const mockVisits = loadMock('mockVisits', defaultVisits);

function saveMock() {
  sessionStorage.setItem('mockPatients', JSON.stringify(mockPatients));
  sessionStorage.setItem('mockVisits', JSON.stringify(mockVisits));
}

// ---------- helpers ----------
async function request(path, options = {}) {
  const res = await fetch(BASE_URL + path, {
    headers: { 'Content-Type': 'application/json' },
    ...options
  });
  if (!res.ok) {
    let msg = res.status === 404 ? 'Not found' : 'Request failed';
    try { const body = await res.json(); if (body.error) msg = body.error; } catch {}
    throw new Error(msg);
  }
  return res.json();
}

function goTo(page, data = {}) {
  Object.entries(data).forEach(([k, v]) => sessionStorage.setItem(k, v));
  window.location.href = page;
}

// ---------- login ----------
async function login(username, password) {
  if (USE_MOCK) return { ok: true, role: 'Nurse', name: username };
  return request('/api/login', { method: 'POST', body: JSON.stringify({ username, password }) });
}

// ---------- patients ----------
async function searchPatients(q) {
  if (USE_MOCK) {
    q = q.toLowerCase();
    return Object.values(mockPatients)
      .filter(p => p.ssn.includes(q) || p.name.toLowerCase().includes(q))
      .map(clone);
  }
  return request('/api/patients/search?q=' + encodeURIComponent(q));
}

async function getPatient(ssn) {
  if (USE_MOCK) {
    if (!mockPatients[ssn]) throw new Error('Not found');
    return clone(mockPatients[ssn]);
  }
  return request('/api/patients/' + encodeURIComponent(ssn));
}

async function createPatient(p) {
  if (USE_MOCK) { mockPatients[p.ssn] = clone(p); saveMock(); return clone(p); }
  return request('/api/patients', { method: 'POST', body: JSON.stringify(p) });
}

async function updatePatient(p) {
  if (USE_MOCK) { mockPatients[p.ssn] = clone(p); saveMock(); return clone(p); }
  return request('/api/patients/' + encodeURIComponent(p.ssn),
                 { method: 'PUT', body: JSON.stringify(p) });
}

// ---------- lookups ----------
async function getDiagnoses() {
  if (USE_MOCK) return [
    { id: 1, name: 'Hypertension', description: 'High blood pressure.' },
    { id: 2, name: 'Migraine', description: 'Recurring severe headaches.' },
    { id: 3, name: 'Common Cold', description: 'Viral upper respiratory infection.' }
  ];
  return request('/api/diagnoses');
}

async function getDepartments() {
  if (USE_MOCK) return [
    { id: 1, name: 'Cardiology' }, { id: 2, name: 'Family Medicine' },
    { id: 3, name: 'Neurology' }, { id: 4, name: 'Emergency Medicine' }
  ];
  return request('/api/departments');
}

// ---------- visits ----------
async function getVisit(id) {
  if (USE_MOCK) {
    if (!mockVisits[id]) throw new Error('Not found');
    return clone(mockVisits[id]);
  }
  return request('/api/visits/' + encodeURIComponent(id));
}

async function updateVisit(v) {
  if (USE_MOCK) {
    const depts = await getDepartments();
    const d = depts.find(x => x.id === v.departmentId);
    if (d) v.department = d.name;
    mockVisits[v.visitId] = clone(v);
    saveMock();
    return clone(v);
  }
  return request('/api/visits/' + encodeURIComponent(v.visitId),
                 { method: 'PUT', body: JSON.stringify(v) });
}

async function getVisitsForPatient(ssn) {
  if (USE_MOCK) {
    return Object.values(mockVisits).filter(v => v.ssn === ssn).map(clone);
  }
  return request('/api/patients/' + encodeURIComponent(ssn) + '/visits');
}

async function createVisit(v) {
  if (USE_MOCK) {
    const id = Math.max(0, ...Object.keys(mockVisits).map(Number)) + 1;
    mockVisits[id] = { ...clone(v), visitId: id };
    saveMock();
    return clone(mockVisits[id]);
  }
  return request('/api/patients/' + encodeURIComponent(v.ssn) + '/visits',
                 { method: 'POST', body: JSON.stringify(v) });
}