document.addEventListener('DOMContentLoaded', function() {
  const btn = document.getElementById('favBtn');
  if (!btn) return;
  btn.addEventListener('click', async function() {
    const isOn = btn.dataset.state === 'on';
    const kind = btn.dataset.type;
    const id = btn.dataset.id;
    const url = isOn ? '/gallery/api/favorites/remove/' : '/gallery/api/favorites/add/';
    btn.disabled = true; // bonus: block during request
    try {
      const res = await fetch(url, {
        method: 'POST',
        headers: {'Content-Type': 'application/json', 'X-CSRFToken': window.CSRF_TOKEN, 'X-Requested-With': 'XMLHttpRequest'},
        body: JSON.stringify({type: kind, id: Number(id)})
      });
      const data = await res.json();
      if (data.ok) {
        if (isOn) {
          btn.dataset.state = 'off';
          btn.classList.remove('btn-warning');
          btn.classList.add('btn-primary');
          btn.textContent = 'Добавить в избранное';
        } else {
          btn.dataset.state = 'on';
          btn.classList.remove('btn-primary');
          btn.classList.add('btn-warning');
          btn.textContent = 'Удалить из избранного';
        }
      } else {
        console.error('API error:', data);
      }
    } catch (e) {
      console.error('Network error', e);
    } finally {
      btn.disabled = false;
    }
  });
});
