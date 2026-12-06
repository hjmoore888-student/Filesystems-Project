const el = id => document.getElementById(id);
const dlg = el('diagnosisDialog');
let visit = null;
let catalog = [];
let departments = [];

const isNewVisit = () => sessionStorage.getItem('visitMode') === 'new';

function render() {
  el('name').value = visit.name || '';
  el('visitId').value = visit.visitId || '(assigned on save)';
  el('visitDate').value = visit.visitDate || '';
  el('department').value = visit.departmentId;
  el('reason').value = visit.reasons.join('\n');
  el('reason').readOnly = true;
  el('diagnosis').value = visit.diagnoses.map(d => d.name).join('\n');
  el('recommendations').value = visit.recommendations.join('\n');
}

async function load() {
  if (isNewVisit()) {
    const ssn = sessionStorage.getItem('ssn');
    const p = await getPatient(ssn);
    visit = {
      visitId: '', ssn: p.ssn, name: p.name,
      visitDate: new Date().toISOString().slice(0, 10),
      departmentId: departments[0] ? departments[0].id : null,
      reasons: [], diagnoses: [], recommendations: []
    };
  } else {
    visit = await getVisit(sessionStorage.getItem('visitId'));
  }
  render();
}

el('editReason').addEventListener('click', () => {
  const ta = el('reason');
  ta.readOnly = !ta.readOnly;
  if (!ta.readOnly) ta.focus();
});

// --- Diagnosis popup
function showSelected() {
  const d = catalog.find(x => String(x.id) === el('dDiagnosisName').value);
  el('dDiagnosisId').value = d ? d.id : '';
  el('dDescription').value = d ? d.description : '';
}

el('editDiagnosis').addEventListener('click', async () => {
  if (catalog.length === 0) catalog = await getDiagnoses();
  const sel = el('dDiagnosisName');
  sel.innerHTML = '';
  catalog.forEach(d => sel.add(new Option(d.name, d.id)));
  if (visit.diagnoses[0]) sel.value = visit.diagnoses[0].id;
  el('dVisitId').value = visit.visitId || '(new)';
  showSelected();
  dlg.showModal();
});

el('dDiagnosisName').addEventListener('change', showSelected);
el('dCancel').addEventListener('click', () => dlg.close());
el('dSave').addEventListener('click', () => {
  const d = catalog.find(x => String(x.id) === el('dDiagnosisName').value);
  visit.diagnoses = [{ id: d.id, name: d.name }];
  el('diagnosis').value = d.name;
  dlg.close();
});

el('backBtn').addEventListener('click', () => {
  window.location.href = isNewVisit() ? 'patient.html' : 'visits.html';
});
el('cancelBtn').addEventListener('click', load);

el('saveBtn').addEventListener('click', async () => {
  visit.visitDate = el('visitDate').value.trim();
  visit.departmentId = Number(el('department').value);
  visit.reasons = el('reason').value.split('\n').map(s => s.trim()).filter(Boolean);

  if (!/^\d{4}-\d{2}-\d{2}$/.test(visit.visitDate)) { alert('Visit date must be YYYY-MM-DD'); return; }

  try {
    if (isNewVisit()) {
      visit = await createVisit(visit);
      sessionStorage.setItem('visitId', visit.visitId);
      sessionStorage.setItem('visitMode', 'view');
    } else {
      visit = await updateVisit(visit);
    }
    render();
    alert('Visit saved');
  } catch (err) { alert('Save failed: ' + err.message); }
});

(async function init() {
  try {
    departments = await getDepartments();
    departments.forEach(d => el('department').add(new Option(d.name, d.id)));
    await load();
  } catch (err) {
    alert('Could not load visit: ' + err.message);
    window.location.href = 'patient.html';
  }
})();