(() => {
  const csrfMeta = document.querySelector('meta[name="csrf-token"]');
  const csrfToken = csrfMeta ? csrfMeta.content : '';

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

  const stats = {
    totalMinted: document.getElementById('stat-total-minted'),
    available: document.getElementById('stat-available'),
    basePrice: document.getElementById('stat-base-price'),
    revenue: document.getElementById('stat-revenue'),
    deals: document.getElementById('stat-deals'),
  };

  const tokensBody = document.getElementById('emitter-tokens-body');
  const tokensMessage = document.getElementById('tokens-message');
  const dealsBody = document.getElementById('emitter-deals-body');
  const dealsMessage = document.getElementById('deals-message');
  const sellTokenSelect = document.getElementById('sell-token-select');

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

  let tokensCache = [];

  function updateStats(tokens, dealsTotal) {
    const totalMinted = tokens.reduce((sum, token) => sum + Number(token.total_minted || 0), 0);
    const available = tokens.reduce((sum, token) => {
      if (token.max_supply === null || token.max_supply === undefined) { return sum; }
      return sum + Math.max(Number(token.max_supply) - Number(token.total_minted || 0), 0);
    }, 0);
    const avgBase = tokens.length ? (tokens.reduce((sum, token) => sum + Number(token.base_price || token.price || 0), 0) / tokens.length) : 0;
    if (stats.totalMinted) { stats.totalMinted.textContent = formatNumber(totalMinted); }
    if (stats.available) { stats.available.textContent = formatNumber(available); }
    if (stats.basePrice) { stats.basePrice.textContent = formatMoney(avgBase); }
    if (stats.revenue) { stats.revenue.textContent = formatMoney(dealsTotal || 0); }
  }

  function renderTokens(tokens) {
    tokensCache = tokens;
    if (!tokens.length) {
      tokensBody.innerHTML = '<tr><td colspan="6">Токены ещё не созданы.</td></tr>';
      if (sellTokenSelect) { sellTokenSelect.innerHTML = ''; }
      updateStats([], 0);
      return;
    }
    tokensBody.innerHTML = tokens.map(token => `
      <tr>
        <td><strong>${token.name}</strong><div class="meta">${token.symbol}</div></td>
        <td>${token.description || '—'}</td>
        <td>${formatNumber(token.total_minted)}</td>
        <td>${token.max_supply === null ? '∞' : formatNumber(token.max_supply)}</td>
        <td>${formatMoney(token.price || token.base_price)}</td>
        <td>
          <button class="secondary-btn" data-open-sell data-token-id="${token.id}" data-token-name="${token.name}">Продать</button>
        </td>
      </tr>
    `).join('');
    if (sellTokenSelect) {
      sellTokenSelect.innerHTML = tokens.map(token => `<option value="${token.id}">${token.name} (${token.symbol})</option>`).join('');
    }
  }

  async function loadTokens() {
    setMessage(tokensMessage, 'Загружаем токены...');
    try {
      const data = await apiFetch('/api/emitter/tokens/');
      renderTokens(data.tokens || []);
      setMessage(tokensMessage, '');
    } catch (err) {
      setMessage(tokensMessage, err.message || 'Не удалось загрузить токены', true);
    }
  }

  function renderDeals(deals) {
    if (!deals.length) {
      dealsBody.innerHTML = '<tr><td colspan="6">Сделки ещё не совершались.</td></tr>';
      if (stats.deals) { stats.deals.textContent = '0'; }
      updateStats(tokensCache, 0);
      return;
    }
    dealsBody.innerHTML = deals.map(deal => `
      <tr>
        <td>${new Date(deal.created_at).toLocaleString()}</td>
        <td>${deal.token_symbol || '—'}</td>
        <td>${deal.label_name || '—'}</td>
        <td>${formatNumber(deal.amount)}</td>
        <td>${formatMoney(deal.price_per_token)}</td>
        <td>${formatMoney((deal.amount || 0) * (deal.price_per_token || 0))}</td>
      </tr>
    `).join('');
    if (stats.deals) { stats.deals.textContent = deals.length.toString(); }
  }

  async function loadDeals() {
    setMessage(dealsMessage, 'Загружаем сделки...');
    try {
      const data = await apiFetch('/api/emitter/deals/');
      renderDeals(data.deals || []);
      updateStats(tokensCache, data.total_volume || 0);
      setMessage(dealsMessage, '');
    } catch (err) {
      setMessage(dealsMessage, err.message || 'Не удалось загрузить сделки', true);
    }
  }

  const createTokenModal = document.getElementById('create-token-modal');
  const createTokenBtn = document.getElementById('btn-open-create-token');
  const createTokenForm = document.getElementById('create-token-form');
  const createTokenMessage = document.getElementById('create-token-message');

  function openModal(modal) {
    if (modal) { modal.style.display = 'flex'; }
  }
  function closeModal(modal) {
    if (modal) { modal.style.display = 'none'; }
  }

  document.querySelectorAll('.modal').forEach(modal => {
    modal.addEventListener('click', evt => {
      if (evt.target === modal) { closeModal(modal); }
    });
  });
  document.querySelectorAll('[data-close-modal]').forEach(btn => {
    btn.addEventListener('click', () => closeModal(btn.closest('.modal')));
  });

  if (createTokenBtn && createTokenForm) {
    createTokenBtn.addEventListener('click', () => {
      createTokenForm.reset();
      setMessage(createTokenMessage, '');
      openModal(createTokenModal);
    });
    createTokenForm.addEventListener('submit', async evt => {
      evt.preventDefault();
      const formData = new FormData(createTokenForm);
      const payload = Object.fromEntries(formData.entries());
      setMessage(createTokenMessage, 'Создаём токен...');
      try {
        await apiFetch('/api/emitter/tokens/create/', { method: 'POST', body: payload });
        setMessage(createTokenMessage, 'Токен создан');
        await loadTokens();
        closeModal(createTokenModal);
      } catch (err) {
        setMessage(createTokenMessage, err.message || 'Ошибка', true);
      }
    });
  }

  const sellModal = document.getElementById('sell-modal');
  const sellForm = document.getElementById('sell-form');
  const sellMessage = document.getElementById('sell-message');
  const openSellBtn = document.getElementById('btn-open-sell');

  if (openSellBtn) {
    openSellBtn.addEventListener('click', () => {
      if (sellForm) { sellForm.reset(); }
      setMessage(sellMessage, '');
      openModal(sellModal);
    });
  }
  if (tokensBody) {
    tokensBody.addEventListener('click', evt => {
      const btn = evt.target.closest('[data-open-sell]');
      if (!btn || !sellForm) { return; }
      sellForm.reset();
      if (sellTokenSelect) {
        sellTokenSelect.value = btn.dataset.tokenId || '';
      }
      setMessage(sellMessage, '');
      openModal(sellModal);
    });
  }
  if (sellForm) {
    sellForm.addEventListener('submit', async evt => {
      evt.preventDefault();
      const formData = new FormData(sellForm);
      const payload = Object.fromEntries(formData.entries());
      setMessage(sellMessage, 'Выполняем продажу...');
      try {
        await apiFetch('/api/emitter/deals/', { method: 'POST', body: payload });
        setMessage(sellMessage, 'Сделка создана');
        await Promise.all([loadDeals(), loadTokens()]);
        closeModal(sellModal);
      } catch (err) {
        setMessage(sellMessage, err.message || 'Ошибка', true);
      }
    });
  }

  const tabs = document.querySelectorAll('.tab-button');
  const panels = document.querySelectorAll('[data-tab-panel]');
  tabs.forEach(btn => {
    btn.addEventListener('click', () => {
      const target = btn.dataset.tab;
      tabs.forEach(b => b.classList.toggle('active', b === btn));
      panels.forEach(panel => panel.classList.toggle('active', panel.dataset.tabPanel === target));
    });
  });

  async function loadBaseIndex() {
    const statusNode = document.getElementById('base-index-status');
    const canvas = document.getElementById('baseIndexChart');
    if (!canvas || !window.Chart) { return; }
    const setStatus = (text, isError) => {
      if (!statusNode) { return; }
      statusNode.textContent = text;
      statusNode.style.color = isError ? 'var(--danger)' : 'var(--muted)';
    };
    setStatus('Загружаем...', false);
    try {
      const data = await apiFetch('/api/emitter/base_index/');
      const history = data.history || [];
      if (!history.length) {
        setStatus('Данных для графика недостаточно', true);
        return;
      }
      const ctx = canvas.getContext('2d');
      new Chart(ctx, {
        type: 'line',
        data: {
          labels: history.map(item => new Date(item.timestamp).toLocaleString()),
          datasets: [{
            label: 'Базовый индекс',
            data: history.map(item => item.price),
            borderColor: '#ff9d6c',
            backgroundColor: 'rgba(255,157,108,0.25)',
            tension: 0.3,
            fill: true,
          }],
        },
        options: {
          plugins: { legend: { display: true } },
          scales: {
            x: { ticks: { color: 'rgba(255,255,255,0.6)' } },
            y: { ticks: { color: 'rgba(255,255,255,0.6)' } },
          },
        },
      });
      setStatus('График обновлён', false);
    } catch (err) {
      setStatus(err.message || 'Не удалось загрузить индекс', true);
    }
  }

  const logoutBtn = document.getElementById('emitter-logout');
  if (logoutBtn) {
    logoutBtn.addEventListener('click', () => {
      apiFetch('/api/session/logout/', { method: 'POST' })
        .finally(() => window.location.href = '/');
    });
  }

  loadTokens().then(loadDeals);
  loadBaseIndex();
})();
