(() => {
  const csrfMeta = document.querySelector('meta[name="csrf-token"]');
  function getCookie(name) {
    const value = `; ${document.cookie}`;
    const parts = value.split(`; ${name}=`);
    if (parts.length === 2) {
      return decodeURIComponent(parts.pop().split(';').shift());
    }
    return '';
  }
  const csrfToken = (csrfMeta && csrfMeta.content && csrfMeta.content !== 'NOTPROVIDED')
    ? csrfMeta.content
    : getCookie('csrftoken');

  function apiFetch(url, options) {
    const init = Object.assign({
      credentials: 'include',
      headers: {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrfToken,
        'X-Requested-With': 'XMLHttpRequest',
      },
    }, options || {});
    if (init.body && typeof init.body !== 'string') {
      init.body = JSON.stringify(init.body);
    }
    return fetch(url, init).then(async response => {
      let data = null;
      try { data = await response.json(); } catch (err) { data = null; }
      if (!response.ok) {
        const detail = data && (data.detail || data.message || data.non_field_errors?.join(', '));
        throw new Error(detail || 'Ошибка запроса');
      }
      return data || {};
    });
  }

  function setMessage(node, text, isError) {
    if (!node) { return; }
    node.textContent = text || '';
    node.style.color = isError ? 'var(--danger)' : 'var(--muted)';
  }

  function formatNumber(value) {
    if (value === null || value === undefined) { return '—'; }
    const num = Number(value);
    if (Number.isNaN(num)) { return value; }
    return num.toLocaleString('ru-RU', { maximumFractionDigits: 4 });
  }

  function formatMoney(value) {
    if (value === null || value === undefined) { return '—'; }
    const num = Number(value);
    if (Number.isNaN(num)) { return value; }
    return num.toLocaleString('ru-RU', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + ' ₽';
  }

  const tabs = document.querySelectorAll('.tab-button');
  const panels = document.querySelectorAll('[data-tab-panel]');
  tabs.forEach(btn => {
    btn.addEventListener('click', () => {
      const target = btn.dataset.tab;
      tabs.forEach(node => node.classList.toggle('active', node === btn));
      panels.forEach(panel => panel.classList.toggle('active', panel.dataset.tabPanel === target));
    });
  });

  function switchTab(tabName) {
    const btn = document.querySelector(`.tab-button[data-tab="${tabName}"]`);
    if (btn) { btn.click(); }
  }

  const logoutBtn = document.getElementById('investor-logout');
  if (logoutBtn) {
    logoutBtn.addEventListener('click', () => {
      apiFetch('/api/session/logout/', { method: 'POST' }).finally(() => window.location.href = '/');
    });
  }

  const stats = {
    cash: document.getElementById('stat-cash'),
    portfolio: document.getElementById('stat-portfolio'),
    tokens: document.getElementById('stat-total-tokens'),
    avgPrice: document.getElementById('stat-avg-price'),
    roi: document.getElementById('stat-roi'),
  };

  const portfolioBody = document.getElementById('portfolio-body');
  const portfolioMessage = document.getElementById('portfolio-message');
  const portfolioStatus = document.getElementById('portfolio-status');
  const tokenSelect = document.getElementById('investor-token-select');
  const labelsScript = document.getElementById('investor-labels-data');
  let allLabels = labelsScript ? JSON.parse(labelsScript.textContent) : [];
  let filteredLabels = allLabels.slice();
  let selectedLabelId = null;
  const labelTableBody = document.getElementById('label-list-body');
  const labelSearchInput = document.getElementById('label-search');
  const labelSortSelect = document.getElementById('label-sort');
  const labelsMessage = document.getElementById('labels-message');
  const selectedLabelNode = document.getElementById('selected-label');
  const labelsRefreshBtn = document.getElementById('labels-refresh');

  function renderPortfolio(data) {
    if (!portfolioBody) { return; }
    const balances = data.balances || [];
    if (!balances.length) {
      portfolioBody.innerHTML = '<tr><td colspan="5">Портфель пуст.</td></tr>';
      setMessage(portfolioStatus, 'Нет позиций');
    } else {
      portfolioBody.innerHTML = balances.map(balance => `
        <tr>
          <td><strong>${balance.token_name}</strong><div class="meta">${balance.token_symbol}</div></td>
          <td>${formatNumber(balance.amount)}</td>
          <td>${formatMoney(balance.invested_sum)}</td>
          <td>${balance.amount ? formatMoney(balance.invested_sum / balance.amount) : '—'}</td>
          <td></td>
        </tr>
      `).join('');
      setMessage(portfolioStatus, `Позиций: ${balances.length}`);
    }
    if (stats.cash) { stats.cash.textContent = formatMoney(data.cash_balance || 0); }
    const totalInvested = balances.reduce((sum, item) => sum + Number(item.invested_sum || 0), 0);
    const totalTokens = balances.reduce((sum, item) => sum + Number(item.amount || 0), 0);
    if (stats.portfolio) { stats.portfolio.textContent = formatMoney(totalInvested); }
    if (stats.tokens) { stats.tokens.textContent = formatNumber(totalTokens); }
    const avgPrice = totalTokens > 0 ? totalInvested / totalTokens : 0;
    if (stats.avgPrice) { stats.avgPrice.textContent = formatMoney(avgPrice); }
  }

  async function loadPortfolio() {
    setMessage(portfolioMessage, 'Загружаем портфель...');
    try {
      const data = await apiFetch('/api/investor/portfolio/');
      renderPortfolio(data);
      setMessage(portfolioMessage, '');
    } catch (err) {
      setMessage(portfolioMessage, err.message || 'Не удалось загрузить портфель', true);
    }
  }

  const labelTokensCache = {};

  async function loadTokensForLabel(labelId) {
    if (!tokenSelect) { return; }
    if (!labelId) {
      tokenSelect.innerHTML = '<option value="">Выберите лейбл</option>';
      return;
    }
    try {
      if (!labelTokensCache[labelId]) {
        const data = await apiFetch(`/api/investor/labels/${labelId}/tokens/`);
        labelTokensCache[labelId] = data.tokens || [];
      }
      const tokens = labelTokensCache[labelId];
      if (!tokens.length) {
        tokenSelect.innerHTML = '<option value="">Нет доступных токенов</option>';
      } else {
        tokenSelect.innerHTML = tokens.map(token => `<option value="${token.id}">${token.name} (${token.symbol})</option>`).join('');
      }
    } catch (err) {
      console.warn('tokens list error', err);
      tokenSelect.innerHTML = '<option value="">Не удалось загрузить токены</option>';
    }
  }

  const buyForm = document.getElementById('investor-buy-form');
  const buyMessage = document.getElementById('buy-message');
  const labelField = buyForm ? buyForm.querySelector('[name="label_id"]') : null;
  if (labelField && labelField.value) {
    selectedLabelId = Number(labelField.value);
    selectLabel(selectedLabelId, true);
    loadTokensForLabel(selectedLabelId);
  }

  async function loadLabels(showStatus = false) {
    if (!labelTableBody && !labelsMessage) { return; }
    if (showStatus && labelsMessage) {
      setMessage(labelsMessage, 'Обновляем список лейблов...');
    }
    try {
      const data = await apiFetch('/api/investor/labels/');
      const labels = data.labels || [];
      allLabels = labels;
      applyLabelFilters();
    } catch (err) {
      if (labelsMessage) {
        setMessage(labelsMessage, err.message || 'Не удалось обновить лейблы', true);
      }
    }
  }

  function renderLabelTable(items) {
    if (!labelTableBody) { return; }
    if (!items.length) {
      labelTableBody.innerHTML = '<tr><td colspan="5">Лейблы не найдены.</td></tr>';
      setMessage(labelsMessage, 'Нет доступных лейблов');
      return;
    }
    labelTableBody.innerHTML = items.map(item => `
      <tr data-label-row="${item.id}">
        <td>
          <strong>${item.name}</strong>
          <div class="meta">Лимит: ${formatMoney(item.sales_limit || 0)}</div>
        </td>
        <td>${formatNumber(item.popularity)}</td>
        <td>${formatNumber(item.profitability)}</td>
        <td>${formatMoney(item.cash_balance)}</td>
        <td><button class="primary-btn" data-select-label="${item.id}">Выбрать</button></td>
      </tr>
    `).join('');
    setMessage(labelsMessage, `Найдено: ${items.length}`);
    if (!selectedLabelId && items.length) {
      selectLabel(items[0].id, true);
    }
  }

  function applyLabelFilters() {
    if (!allLabels.length) {
      if (labelsMessage) { setMessage(labelsMessage, 'Список лейблов пуст'); }
      if (labelTableBody) { labelTableBody.innerHTML = '<tr><td colspan="5">Нет данных.</td></tr>'; }
      return;
    }
    const term = (labelSearchInput?.value || '').trim().toLowerCase();
    const sortValue = labelSortSelect ? labelSortSelect.value : 'name';
    let items = allLabels.slice();
    if (term) {
      items = items.filter(label => label.name.toLowerCase().includes(term));
    }
    items.sort((a, b) => {
      if (sortValue === 'popularity') {
        return Number(b.popularity || 0) - Number(a.popularity || 0);
      }
      if (sortValue === 'profitability') {
        return Number(b.profitability || 0) - Number(a.profitability || 0);
      }
      return a.name.localeCompare(b.name, 'ru');
    });
    filteredLabels = items;
    renderLabelTable(items);
  }

  function selectLabel(labelId, silent = false) {
    const label = allLabels.find(item => item.id === Number(labelId));
    if (!label || !labelField) {
      selectedLabelId = null;
      if (labelField) { labelField.value = ''; }
      if (selectedLabelNode) { selectedLabelNode.textContent = 'Not selected'; }
      loadTokensForLabel(null);
      return;
    }
    selectedLabelId = label.id;
    labelField.value = label.id;
    if (selectedLabelNode) {
      selectedLabelNode.textContent = label.name;
    }
    loadTokensForLabel(label.id);
    if (labelsMessage && !silent) {
      setMessage(labelsMessage, 'Label ' + label.name + ' selected');
    }
  }

  if (labelSearchInput) {
    labelSearchInput.addEventListener('input', () => applyLabelFilters());
  }
  if (labelSortSelect) {
    labelSortSelect.addEventListener('change', () => applyLabelFilters());
  }
  if (labelTableBody) {
    labelTableBody.addEventListener('click', evt => {
      const btn = evt.target.closest('[data-select-label]');
      if (!btn) { return; }
      selectLabel(btn.dataset.selectLabel);
    });
  }
  if (labelsRefreshBtn) {
    labelsRefreshBtn.addEventListener('click', () => loadLabels(true));
  }
  if (labelTableBody && allLabels.length) {
    applyLabelFilters();
  } else if (labelsMessage) {
    setMessage(labelsMessage, 'No labels to display');
  }
  loadLabels(!allLabels.length);
  window.addEventListener('storage', evt => {
    if (evt.key === 'tockens:lastLabelRegistration') {
      loadLabels(true);
    }
  });
  setInterval(() => loadLabels(false), 60000);

  if (buyForm) {
    buyForm.addEventListener('submit', async evt => {
      evt.preventDefault();
      const formData = new FormData(buyForm);
      const payload = {
        token_id: formData.get('token_id'),
        label_id: formData.get('label_id'),
        quantity: formData.get('quantity'),
        price: formData.get('price'),
        investment_amount: formData.get('investment_amount'),
        investment_term_days: formData.get('investment_term_days'),
        comment: formData.get('comment'),
      };
      if (!payload.label_id) {
        setMessage(buyMessage, 'Выберите лейбл перед отправкой заявки', true);
        return;
      }
      setMessage(buyMessage, 'Отправляем заявку...');
      try {
        await apiFetch('/api/investor/requests/', { method: 'POST', body: payload });
        setMessage(buyMessage, 'Запрос отправлен, ожидайте подтверждения лейбла');
        buyForm.reset();
        selectedLabelId = null;
        if (labelField) { labelField.value = ''; }
        if (selectedLabelNode) { selectedLabelNode.textContent = 'Not selected'; }
        loadTokensForLabel(null);
        await loadInvestorRequests();
      } catch (err) {
        setMessage(buyMessage, err.message || 'Ошибка', true);
      }
    });
  }

  const investorRequestsBody = document.getElementById('investor-requests-table');
  const investorRequestsMessage = document.getElementById('investor-requests-message');
  const investorRequestsPill = document.getElementById('investor-requests-pill');

  function renderInvestorRequests(requests) {
    if (!investorRequestsBody) { return; }
    if (!requests.length) {
      investorRequestsBody.innerHTML = '<tr><td colspan="6">Заявок пока нет.</td></tr>';
      if (investorRequestsPill) { investorRequestsPill.textContent = '0'; }
      return;
    }
    investorRequestsBody.innerHTML = requests.map(req => {
      const status = req.status_display || req.status;
      const action = req.status === 'APPROVED'
        ? `<button class="primary-btn" data-request-execute="${req.id}">Купить</button>`
        : '';
      return `
        <tr>
          <td>${req.label_name || '—'}</td>
          <td>${req.token_symbol || '—'}</td>
          <td>${formatNumber(req.quantity)}</td>
          <td>${formatMoney(req.price_per_unit)}</td>
          <td><span class="pill">${status}</span></td>
          <td>${action}</td>
        </tr>
      `;
    }).join('');
  }

  async function loadInvestorRequests() {
    if (!investorRequestsBody) { return; }
    setMessage(investorRequestsMessage, 'Заявки загружаются...');
    try {
      const data = await apiFetch('/api/investor/requests/list/');
      const requests = data.requests || [];
      renderInvestorRequests(requests);
      if (investorRequestsPill) {
        const pending = data.pending_new !== undefined ? data.pending_new : requests.length;
        investorRequestsPill.textContent = pending;
      }
      setMessage(investorRequestsMessage, '');
    } catch (err) {
      setMessage(investorRequestsMessage, err.message || 'Не удалось загрузить заявки', true);
    }
  }

  if (investorRequestsBody) {
    investorRequestsBody.addEventListener('click', evt => {
      const btn = evt.target.closest('[data-request-execute]');
      if (!btn) { return; }
      const requestId = btn.dataset.requestExecute;
      if (!requestId) { return; }
      setMessage(investorRequestsMessage, 'Подготавливаем покупку...');
      apiFetch(`/api/investor/requests/${requestId}/execute/`, { method: 'POST' })
        .then(() => {
          setMessage(investorRequestsMessage, 'Покупка выполнена');
          loadInvestorRequests();
          loadPortfolio();
        })
        .catch(err => {
          setMessage(investorRequestsMessage, err.message || 'Не удалось завершить покупку', true);
        });
    });
  }

  const payoutsBody = document.getElementById('payouts-body');
  const payoutsMessage = document.getElementById('payouts-message');

  async function loadPayouts() {
    if (!payoutsBody) { return; }
    setMessage(payoutsMessage, 'Загружаем выплаты...');
    try {
      const data = await apiFetch('/api/investor/payouts/');
      const payouts = data.payouts || [];
      if (!payouts.length) {
        payoutsBody.innerHTML = '<tr><td colspan="4">Выплаты ещё не поступали.</td></tr>';
      } else {
        payoutsBody.innerHTML = payouts.map(item => `
          <tr>
            <td>${new Date(item.created_at).toLocaleString()}</td>
            <td>${item.token_symbol}</td>
            <td>${formatMoney(item.payout_sum)}</td>
            <td>${formatNumber(item.percent)} %</td>
          </tr>
        `).join('');
      }
      setMessage(payoutsMessage, '');
    } catch (err) {
      setMessage(payoutsMessage, err.message || 'Не удалось загрузить выплаты', true);
    }
  }

  const roiBody = document.getElementById('roi-body');
  const roiMessage = document.getElementById('roi-message');
  const roiStatus = document.getElementById('roi-status');
  const roiChartCanvas = document.getElementById('roiChart');
  const roiDateFromInput = document.getElementById('roi-date-from');
  const roiDateToInput = document.getElementById('roi-date-to');
  const roiApplyBtn = document.getElementById('roi-apply');
  const roiExportBtn = document.getElementById('roi-export');
  let roiChart = null;

  function buildRoiQuery() {
    const params = new URLSearchParams();
    if (roiDateFromInput && roiDateFromInput.value) { params.set('date_from', roiDateFromInput.value); }
    if (roiDateToInput && roiDateToInput.value) { params.set('date_to', roiDateToInput.value); }
    return params.toString();
  }

  async function loadROI() {
    if (!roiBody) { return; }
    setMessage(roiMessage, 'Загружаем ROI...');
    try {
      const query = buildRoiQuery();
      const url = query ? `/api/investor/roi/?${query}` : '/api/investor/roi/';
      const data = await apiFetch(url);
      const items = data.roi || [];
      if (!items.length) {
        roiBody.innerHTML = '<tr><td colspan="4">Нет данных.</td></tr>';
        setMessage(roiStatus, 'Нет инвестиций');
      } else {
        roiBody.innerHTML = items.map(item => `
          <tr>
            <td>${item.token}</td>
            <td>${formatMoney(item.invested_sum)}</td>
            <td>${formatMoney(item.payout_total)}</td>
            <td>${formatNumber(item.roi_percent)} %</td>
          </tr>
        `).join('');
        setMessage(roiStatus, `Токенов: ${items.length}`);
      }
      if (roiChartCanvas && window.Chart) {
        if (roiChart) { roiChart.destroy(); }
        roiChart = new Chart(roiChartCanvas.getContext('2d'), {
          type: 'bar',
          data: {
            labels: items.map(item => item.token),
            datasets: [{
              label: 'ROI %',
              data: items.map(item => item.roi_percent),
              backgroundColor: 'rgba(76,224,179,0.6)',
            }],
          },
          options: {
            plugins: { legend: { display: false } },
            scales: {
              x: { ticks: { color: 'rgba(255,255,255,0.7)' } },
              y: { ticks: { color: 'rgba(255,255,255,0.7)' } },
            },
          },
        });
      }
      setMessage(roiMessage, '');
    } catch (err) {
      setMessage(roiMessage, err.message || 'Не удалось загрузить ROI', true);
    }
  }

  if (roiApplyBtn) {
    roiApplyBtn.addEventListener('click', () => loadROI());
  }
  if (roiExportBtn) {
    roiExportBtn.addEventListener('click', () => {
      const query = buildRoiQuery();
      const suffix = query ? `?${query}&export=csv` : '?export=csv';
      window.location.href = `/api/investor/roi/${suffix}`;
    });
  }

  const historyBody = document.getElementById('history-body');
  const historyMessage = document.getElementById('history-message');

  function renderHistory(payouts) {
    if (!historyBody) { return; }
    if (!payouts.length) {
      historyBody.innerHTML = '<tr><td colspan="4">История пуста.</td></tr>';
      return;
    }
    historyBody.innerHTML = payouts.slice(0, 10).map(item => `
      <tr>
        <td>${new Date(item.created_at).toLocaleString()}</td>
        <td>Выплата</td>
        <td>${item.token_symbol}</td>
        <td>${formatMoney(item.payout_sum)}</td>
      </tr>
    `).join('');
  }

  Promise.all([loadPortfolio(), loadPayouts(), loadROI(), loadInvestorRequests()])
    .then(async () => {
      try {
        const payouts = await apiFetch('/api/investor/payouts/');
        renderHistory(payouts.payouts || []);
        setMessage(historyMessage, '');
      } catch (err) {
        setMessage(historyMessage, err.message || 'Не удалось загрузить историю', true);
      }
    });

  document.addEventListener('keydown', evt => {
    if (!(evt.altKey && evt.shiftKey)) { return; }
    const key = evt.code;
    const map = {
      'Digit1': () => switchTab('portfolio'),
      'Digit2': () => switchTab('buy'),
      'Digit3': () => switchTab('payouts'),
      'Digit4': () => switchTab('roi'),
      'Digit5': () => switchTab('history'),
      'Digit6': () => switchTab('settings'),
      'KeyR': () => Promise.all([loadPortfolio(), loadPayouts(), loadROI(), loadInvestorRequests()]),
      'KeyF': () => labelSearchInput && labelSearchInput.focus(),
      'KeyL': () => logoutBtn && logoutBtn.click(),
    };
    if (!map[key]) { return; }
    evt.preventDefault();
    map[key]();
  });
})();

