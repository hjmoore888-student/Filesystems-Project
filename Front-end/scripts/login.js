document.getElementById('loginForm').addEventListener('submit', async function (e) {
  e.preventDefault();
  try {
    const result = await login(this.uname.value, this.psw.value);
    if (result.ok) window.location.href = 'select.html';
  } catch (err) {
    alert('Invalid username or password');
  }
});