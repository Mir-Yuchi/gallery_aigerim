document.addEventListener('DOMContentLoaded', function() {
  const btn = document.getElementById('genShareBtn');
  if (!btn) return;
  btn.addEventListener('click', async function() {
    btn.disabled = true;
    try {
      const res = await fetch(btn.dataset.url, {
        method: 'POST',
        headers: {'X-CSRFToken': window.CSRF_TOKEN, 'X-Requested-With': 'XMLHttpRequest'}
      });
      const data = await res.json();
      if (data.ok) {
        const box = document.getElementById('shareResult');
        if (data.link) {
          box.innerHTML = '<div class="input-group"><input class="form-control" value="'+data.link+'" readonly><button class="btn btn-outline-secondary" onclick="navigator.clipboard.writeText(\''+data.link+'\')">Копировать</button></div>';
        } else if (data.already && data.link) {
          box.innerHTML = '<div class="alert alert-info">Ссылка уже была сгенерирована ранее.</div>';
        } else {
          box.innerHTML = '<div class="alert alert-success">Ссылка создана. Перезагрузите страницу, если не видите её.</div>';
        }
      } else {
        console.error('Share API error:', data);
      }
    } catch (e) {
      console.error('Network error', e);
    } finally {
      btn.disabled = false;
    }
  });
});
