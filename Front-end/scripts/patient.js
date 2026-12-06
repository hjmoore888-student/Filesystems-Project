const base = document.querySelector('.base');
const editBtn = document.getElementById('editBtn');
const field = id => document.getElementById(id);

let isNew = sessionStorage.getItem('mode') === 'new';

function setMode(mode){
    base.dataset.mode = mode;
    const editing = mode === 'edit';
    editBtn.textContent = editing ? 'Save' : 'Edit';

    base.querySelectorAll('input, textarea').forEach(i => {i.readOnly = !editing;});


    if(!isNew) field('ssn').readOnly = true;

    field('addVisit').disabled = isNew;
    field('viewVisits').disabled = isNew;
}

function fill(p){
    field('name').value = p.name;
    field('ssn').value = p.ssn;
    field('dob').value = p.dob;
    field('phone').value = (p.phones || [])[0] || '';
    field('street').value = p.street || '';
    field('city').value = p.city || '';
    field('state').value = p.state || '';
    field('zip').value = p.zip || '';
    field('notes').value = p.notes || '';
}

function readForm(){
    const phone = field('phone').value.trim();
    return{
        ssn: field('ssn').value.trim(),
        name: field('name').value.trim(),
        dob: field('dob').value.trim(),
        street: field('street').value.trim(),
        city: field('city').value.trim(),
        state: field('state').value.trim().toUpperCase(),
        zip: field('zip').value.trim(),
        phones: phone ? [phone] : [],
        notes: field('notes').value
    };
}

function validate(p){
    if(!p.ssn || !p.name || !p.dob) return 'Name, SSN and date of birth are required';
    if(!/^\d{3}-\d{2}-\d{4}$/.test(p.ssn))return 'SSN must look like 123-45-6789';
    if (!/^\d{4}-\d{2}-\d{2}$/.test(p.dob)) return 'Date of birth must be YYYY-MM-DD';
    return null;

}

editBtn.addEventListener('click', async function () {
  if (base.dataset.mode === 'view') { setMode('edit'); return; }

  const p = readForm();
  const problem = validate(p);
  if (problem) { alert(problem); return; }

  try {
    if (isNew) {
      await createPatient(p);
      isNew = false;
      sessionStorage.setItem('mode', 'view');
    } else {
      await updatePatient(p);
    }
    sessionStorage.setItem('ssn', p.ssn);
    setMode('view');
    alert('Patient saved');
  } catch (err) {
    alert('Save failed: ' + err.message);
  }
});

field('viewVisits').addEventListener('click', () => goTo('visits.html'));   // page still to build
field('addVisit').addEventListener('click', () => {
  sessionStorage.removeItem('visitId');
  goTo('visit.html', { visitMode: 'new' });                                 // new-visit mode still to build
});

(async function init() {
  if (isNew) { setMode('edit'); return; }
  try {
    fill(await getPatient(sessionStorage.getItem('ssn')));
    setMode('view');
  } catch (err) {
    alert('Patient not found');
    window.location.href = 'search.html';
  }
})();