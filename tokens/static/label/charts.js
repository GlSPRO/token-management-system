(() => {
  if (!window.LabelDashboard) { return; }
  const { apiFetch } = window.LabelDashboard;

  const chartEl = document.getElementById('labelIndexChart');
  const statusEl = document.getElementById('label-index-status');
  const dateFromEl = document.getElementById('label-index-date-from');
  const dateToEl = document.getElementById('label-index-date-to');
  const applyBtn = document.getElementById('label-index-apply');
  const exportBtn = document.getElementById('label-index-export');
  if (!chartEl || !window.Chart) { return; }
  let chart = null;

  function setStatus(text, isError) {
    if (!statusEl) { return; }
    statusEl.textContent = text;
    statusEl.style.color = isError ? 'var(--danger)' : 'var(--muted)';
  }

  function renderChart(history) {
    const labels = history.map(point => new Date(point.timestamp).toLocaleString());
    const values = history.map(point => point.price);
    if (chart) { chart.destroy(); }
    chart = new Chart(chartEl.getContext('2d'), {
      type: 'line',
      data: {
        labels,
        datasets: [{
          label: 'Индекс лейбла',
          data: values,
          borderColor: '#f962d3',
          backgroundColor: 'rgba(249,98,211,0.25)',
          fill: true,
          tension: 0.3,
        }],
      },
      options: {
        plugins: { legend: { display: true } },
        scales: {
          x: { ticks: { color: 'rgba(255,255,255,0.7)' } },
          y: { ticks: { color: 'rgba(255,255,255,0.7)' } },
        },
      },
    });
  }

  function buildQuery() {
    const params = new URLSearchParams();
    if (dateFromEl && dateFromEl.value) { params.set('date_from', dateFromEl.value); }
    if (dateToEl && dateToEl.value) { params.set('date_to', dateToEl.value); }
    return params.toString();
  }

  async function loadIndex() {
    setStatus('Загружаем индекс...');
    try {
      const query = buildQuery();
      const data = await apiFetch(query ? `/api/label/index/?${query}` : '/api/label/index/');
      const history = data.history || [];
      if (!history.length) {
        setStatus('Недостаточно данных для графика', true);
        return;
      }
      renderChart(history);
      setStatus('Индекс обновлён');
    } catch (err) {
      setStatus(err.message || 'Не удалось загрузить индекс', true);
    }
  }

  if (applyBtn) { applyBtn.addEventListener('click', loadIndex); }
  if (exportBtn) {
    exportBtn.addEventListener('click', () => {
      const query = buildQuery();
      const suffix = query ? `?${query}&export=csv` : '?export=csv';
      window.location.href = `/api/label/index/${suffix}`;
    });
  }

  loadIndex();
})();
