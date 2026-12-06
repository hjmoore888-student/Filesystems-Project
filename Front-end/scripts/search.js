document.getElementById('searchForm').addEventListener('submit', async function (e) {
  e.preventDefault();
  const list = document.getElementById('results');
  const msg = document.getElementById('message');
  list.innerHTML = '';
  msg.textContent = '';

  try {
    const matches = await searchPatients(document.getElementById('q').value.trim());
    if (matches.length === 0) { msg.textContent = 'No patient found'; return; }

    matches.forEach(p => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.textContent = p.name + ' (' + p.ssn + ')';
      btn.onclick = () => goTo('patient.html', { mode: 'view', ssn: p.ssn });
      list.appendChild(btn);
    });
  } catch (err) {
    msg.textContent = 'Search failed: ' + err.message;
  }
});