(() => {
  if (!window.LabelDashboard) { return; }
  const { apiFetch, setMessage, formatMoney } = window.LabelDashboard;

  const historyBody = document.getElementById('history-body');
  const historyMessage = document.getElementById('history-message');

  if (!historyBody) { return; }

  function renderHistory(entries) {
    if (!entries.length) {
      historyBody.innerHTML = '<tr><td colspan="4">История пуста.</td></tr>';
      return;
    }
    historyBody.innerHTML = entries.map(item => `
      <tr>
        <td>${new Date(item.timestamp).toLocaleString()}</td>
        <td>${item.event_type}</td>
        <td>${item.description}</td>
        <td>${item.amount === null ? '—' : formatMoney(item.amount)}</td>
      </tr>
    `).join('');
  }

  async function loadHistory() {
    setMessage(historyMessage, 'Загружаем историю...');
    try {
      const data = await apiFetch('/api/label/history/');
      renderHistory(data.history || []);
      setMessage(historyMessage, '');
    } catch (err) {
      setMessage(historyMessage, err.message || 'Ошибка загрузки истории', true);
    }
  }

  loadHistory();
})();
