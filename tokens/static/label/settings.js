(() => {
  if (!window.LabelDashboard) { return; }
  const { apiFetch, setMessage } = window.LabelDashboard;

  const settingsForm = document.getElementById('label-settings-form');
  const settingsMessage = document.getElementById('settings-message');

  if (!settingsForm) { return; }

  settingsForm.addEventListener('submit', async evt => {
    evt.preventDefault();
    const formData = new FormData(settingsForm);
    const payload = Object.fromEntries(formData.entries());
    setMessage(settingsMessage, 'Сохраняем профиль...');
    try {
      await apiFetch('/api/label/profile/update/', { method: 'POST', body: payload });
      setMessage(settingsMessage, 'Профиль обновлён');
    } catch (err) {
      setMessage(settingsMessage, err.message || 'Не удалось обновить профиль', true);
    }
  });
})();
