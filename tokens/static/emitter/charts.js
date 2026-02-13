const chartFetchOptions = {
  credentials: 'include',
  headers: {
    'Accept': 'application/json',
    'X-Requested-With': 'XMLHttpRequest',
  },
};

async function loadBaseIndex() {
  const resp = await fetch('/api/emitter/base_index/', chartFetchOptions);
  if (!resp.ok) {
    throw new Error('Не удалось загрузить базовый индекс');
  }
  return resp.json();
}

async function loadLabelIndexes() {
  const resp = await fetch('/api/emitter/label_indexes/', chartFetchOptions);
  if (!resp.ok) {
    throw new Error('Не удалось загрузить индексы лейблов');
  }
  return resp.json();
}

function renderBaseIndexChart(data) {
  const ctx = document.getElementById('baseIndexChart');
  if (!ctx || !window.Chart) {
    return;
  }
  const labels = (data.history || []).map(point => new Date(point.timestamp).toLocaleString());
  const values = (data.history || []).map(point => point.price);
  new Chart(ctx, {
    type: 'line',
    data: {
      labels: labels,
      datasets: [{
        label: 'Базовый индекс (цена токена)',
        data: values,
        borderColor: '#6c63ff',
        backgroundColor: 'rgba(108,99,255,0.15)',
        borderWidth: 2,
        fill: true,
        tension: 0.3,
      }]
    },
    options: {
      plugins: { legend: { display: true } },
      scales: {
        x: { ticks: { color: 'rgba(255,255,255,0.7)' } },
        y: { ticks: { color: 'rgba(255,255,255,0.7)' } },
      }
    }
  });
}

function renderLabelCharts(data) {
  const container = document.getElementById('labelChartsContainer');
  if (!container || !window.Chart) {
    return;
  }
  container.innerHTML = '';
  (data.labels || []).forEach(label => {
    const canvas = document.createElement('canvas');
    canvas.id = `label-chart-${label.label_id}`;
    container.appendChild(canvas);
    const labels = (label.history || []).map(point => new Date(point.timestamp).toLocaleString());
    const values = (label.history || []).map(point => point.price);
    new Chart(canvas, {
      type: 'line',
      data: {
        labels: labels,
        datasets: [{
          label: `Индекс лейбла: ${label.label_name}`,
          data: values,
          borderColor: '#4ce0b3',
          backgroundColor: 'rgba(76,224,179,0.15)',
          borderWidth: 2,
          fill: true,
          tension: 0.3,
        }]
      },
      options: {
        plugins: { legend: { display: true } },
        scales: {
          x: { ticks: { color: 'rgba(255,255,255,0.7)' } },
          y: { ticks: { color: 'rgba(255,255,255,0.7)' } },
        }
      }
    });
  });
}
