const sel = document.getElementById('visitSelect');
const msg = document.getElementById('message');
const openBtn = document.getElementById('openBtn');

(async function init() {
  const ssn = sessionStorage.getItem('ssn');
  if (!ssn) { window.location.href = 'search.html'; return; }

  try {
    const patient = await getPatient(ssn);
    document.getElementById('title').textContent = 'Visits: ' + patient.name;

    const visits = await getVisitsForPatient(ssn);
    visits.sort((a, b) => b.visitDate.localeCompare(a.visitDate));   // newest first

    if (visits.length === 0) {
      sel.disabled = true;
      openBtn.disabled = true;
      msg.textContent = 'No visits yet for this patient.';
      return;
    }

    visits.forEach(v => {
      const reason = (v.reasons || []).join(', ');
      const label = `${v.visitDate} - ${v.department}` + (reason ? ` - ${reason}` : '');
      sel.add(new Option(label, v.visitId));
    });
  } catch (err) {
    sel.disabled = true;
    openBtn.disabled = true;
    msg.textContent = 'Could not load visits: ' + err.message;
  }
})();

document.getElementById('visitForm').addEventListener('submit', function (e) {
  e.preventDefault();
  if (!sel.value) return;
  goTo('visit.html', { visitId: sel.value, visitMode: 'view' });
});