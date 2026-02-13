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

  const TOKEN_EVENT = 'label-token-updated';
  let currentToken = null;
  function setCurrentToken(token) {
    currentToken = token || null;
    document.dispatchEvent(new CustomEvent(TOKEN_EVENT, { detail: currentToken }));
  }
  function getCurrentToken() {
    return currentToken;
  }

  function openModal(modal) { if (modal) { modal.style.display = 'flex'; } }
  function closeModal(modal) { if (modal) { modal.style.display = 'none'; } }

  window.LabelDashboard = {
    apiFetch,
    setMessage,
    formatNumber,
    formatMoney,
    openModal,
    closeModal,
    getCurrentToken,
    tokenEventName: TOKEN_EVENT,
  };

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

  document.querySelectorAll('.modal').forEach(modal => {
    modal.addEventListener('click', evt => { if (evt.target === modal) { closeModal(modal); } });
  });
  document.querySelectorAll('[data-close-modal]').forEach(btn => {
    btn.addEventListener('click', () => closeModal(btn.closest('.modal')));
  });

  const logoutBtn = document.getElementById('label-logout');
  if (logoutBtn) {
    logoutBtn.addEventListener('click', () => {
      apiFetch('/api/session/logout/', { method: 'POST' }).finally(() => window.location.href = '/');
    });
  }

  const statMap = {
    total_tokens: document.getElementById('stat-total-tokens'),
    avg_price: document.getElementById('stat-avg-price'),
    available: document.getElementById('stat-available'),
    active_deals: document.getElementById('stat-active-deals'),
    total_spent: document.getElementById('stat-total-spent'),
    pnl: document.getElementById('stat-pnl'),
    label_index: document.getElementById('stat-label-index'),
  };

  function updateStats(data) {
    if (statMap.total_tokens) { statMap.total_tokens.textContent = formatNumber(data.total_tokens); }
    if (statMap.avg_price) { statMap.avg_price.textContent = formatMoney(data.avg_price); }
    if (statMap.available) { statMap.available.textContent = formatNumber(data.available); }
    if (statMap.active_deals) { statMap.active_deals.textContent = formatNumber(data.active_deals); }
    if (statMap.total_spent) { statMap.total_spent.textContent = formatMoney(data.total_spent); }
    if (statMap.pnl) { statMap.pnl.textContent = formatMoney(data.pnl); }
    if (statMap.label_index) { statMap.label_index.textContent = formatMoney(data.label_index); }
  }

  async function loadStats() {
    try {
      const data = await apiFetch('/api/label/stats/');
      updateStats(data);
    } catch (err) {
      console.warn('stats error', err);
    }
  }

  const tokensBody = document.getElementById('issuer-tokens-body');
  const tokensMessage = document.getElementById('tokens-message');
  const tokensCount = document.getElementById('tokens-count');
  const buyModal = document.getElementById('buy-modal');
  const buyForm = document.getElementById('buy-form');
  const buyMessage = document.getElementById('buy-message');
  const requestModal = document.getElementById('label-request-create-modal');
  const requestForm = document.getElementById('label-request-create-form');
  const requestMessage = document.getElementById('label-request-create-message');

  function renderTokens(tokens) {
    if (!tokensBody) { return; }
    const token = tokens && tokens.length ? tokens[0] : null;
    setCurrentToken(token);
    if (!token) {
      tokensBody.innerHTML = '<tr><td colspan="6">Нет назначенного токена.</td></tr>';
      if (tokensCount) { tokensCount.textContent = 'Нет токена'; }
      return;
    }
    const displayName = token.display_name || token.name || '';
    const purchasedAmount = formatNumber(token.purchased_amount || 0);
    const available = token.available === null ? '∞' : formatNumber(token.available);
    const issuer = token.issuer || '';
    tokensBody.innerHTML = `
      <tr>
        <td>
          <strong>${token.name}</strong>
          <div class="meta">${issuer}</div>
        </td>
        <td>
          <input type="text" data-token-name-input value="${displayName}" placeholder="Название для инвестора" style="width:100%;min-width:180px;" />
        </td>
        <td>${purchasedAmount}</td>
        <td>${formatMoney(token.price)}</td>
        <td>${available}</td>
        <td>
          <button class="secondary-btn"
                  data-save-token-name
                  data-token-id="${token.id || ''}">Сохранить имя</button>
          <button class="primary-btn"
                  data-buy-token
                  data-token-id="${token.id || ''}"
                  data-token-name="${token.name || ''}"
                  data-token-price="${token.price || ''}">Buy</button>
          <button class="secondary-btn"
                  data-request-token
                  data-token-id="${token.id || ''}"
                  data-token-name="${token.name || ''}"
                  data-token-price="${token.price || ''}">Request</button>
        </td>
      </tr>
    `;
    if (tokensCount) {
      const symbol = token.symbol ? `(${token.symbol})` : '';
      tokensCount.textContent = `${displayName} ${symbol}`.trim();
    }
  }

  async function loadTokens() {
    if (!tokensBody) { return; }
    setMessage(tokensMessage, 'Загружаем токены...');
    try {
      const data = await apiFetch('/api/label/tokens/');
      renderTokens(data.tokens || []);
      setMessage(tokensMessage, '');
    } catch (err) {
      setMessage(tokensMessage, err.message || 'Не удалось загрузить токены', true);
    }
  }

  if (tokensBody) {
    tokensBody.addEventListener('click', evt => {
      const saveNameBtn = evt.target.closest('[data-save-token-name]');
      if (saveNameBtn) {
        const row = saveNameBtn.closest('tr');
        const input = row ? row.querySelector('[data-token-name-input]') : null;
        const tokenDisplayName = input ? input.value.trim() : '';
        setMessage(tokensMessage, 'Сохраняем название...');
        apiFetch('/api/label/profile/update/', {
          method: 'POST',
          body: { token_display_name: tokenDisplayName },
        })
          .then(() => {
            setMessage(tokensMessage, 'Название сохранено');
            return loadTokens();
          })
          .catch(err => {
            setMessage(tokensMessage, err.message || 'Не удалось сохранить название', true);
          });
        return;
      }
      const buyBtn = evt.target.closest('[data-buy-token]');
      if (buyBtn && buyForm) {
        buyForm.reset();
        buyForm.querySelector('[name="token_name"]').value = buyBtn.dataset.tokenName || '';
        buyForm.querySelector('[name="price"]').value = buyBtn.dataset.tokenPrice || '';
        buyForm.querySelector('[name="quantity"]').value = '';
        buyForm.querySelector('[name="comment"]').value = '';
        setMessage(buyMessage, '');
        openModal(buyModal);
        return;
      }
      const requestBtn = evt.target.closest('[data-request-token]');
      if (requestBtn && requestForm) {
        requestForm.reset();
        requestForm.querySelector('[name="token_name"]').value = requestBtn.dataset.tokenName || '';
        requestForm.querySelector('[name="price"]').value = requestBtn.dataset.tokenPrice || '';
        requestForm.querySelector('[name="quantity"]').value = '';
        requestForm.querySelector('[name="comment"]').value = '';
        setMessage(requestMessage, '');
        openModal(requestModal);
      }
    });
  }

  if (buyForm) {
    buyForm.addEventListener('submit', async evt => {
      evt.preventDefault();
      const token = getCurrentToken();
      if (!token) {
        setMessage(buyMessage, 'Назначьте токен перед покупкой', true);
        return;
      }
      const formData = new FormData(buyForm);
      const payload = {
        price: formData.get('price'),
        quantity: formData.get('quantity'),
        comment: formData.get('comment'),
      };
      setMessage(buyMessage, 'Покупаем токены...');
      try {
        await apiFetch('/api/label/buy/', { method: 'POST', body: payload });
        setMessage(buyMessage, 'Готово');
        await Promise.all([loadStats(), loadBalances()]);
        closeModal(buyModal);
        document.dispatchEvent(new CustomEvent('label-requests-refresh'));
      } catch (err) {
        setMessage(buyMessage, err.message || 'Ошибка', true);
      }
    });
  }

  if (requestForm) {
    requestForm.addEventListener('submit', async evt => {
      evt.preventDefault();
      const token = getCurrentToken();
      if (!token) {
        setMessage(requestMessage, 'Назначьте токен перед заявкой', true);
        return;
      }
      const formData = new FormData(requestForm);
      const payload = {
        price: formData.get('price'),
        quantity: formData.get('quantity'),
        comment: formData.get('comment'),
      };
      setMessage(requestMessage, 'Отправляем запрос...');
      try {
        await apiFetch('/api/label/requests/send/', { method: 'POST', body: payload });
        setMessage(requestMessage, 'Запрос отправлен');
        document.dispatchEvent(new CustomEvent('label-requests-refresh'));
        closeModal(requestModal);
      } catch (err) {
        setMessage(requestMessage, err.message || 'Ошибка', true);
      }
    });
  }

  const labelRequestsStatus = document.getElementById('requests-status');
  const requestsBody = document.getElementById('requests-body');
  const requestsMessage = document.getElementById('requests-table-message');

  function renderIssuerRequests(requests) {
    if (!requestsBody) { return; }
    if (!requests.length) {
      requestsBody.innerHTML = '<tr><td colspan="6">Пока нет запросов.</td></tr>';
      setMessage(labelRequestsStatus, 'Нет запросов');
      return;
    }
    requestsBody.innerHTML = requests.map(req => `
      <tr>
        <td>${req.token_symbol || '—'}</td>
        <td>${formatMoney(req.price_per_unit)}</td>
        <td>${formatNumber(req.quantity)}</td>
        <td>${req.processed_at ? new Date(req.processed_at).toLocaleString() : '—'}</td>
        <td><span class="pill">${req.status}</span></td>
        <td><button class="primary-btn"
                    data-request-open
                    data-request-id="${req.id}"
                    data-request-token="${req.token_symbol || ''}"
                    data-request-price="${req.price_per_unit}"
                    data-request-qty="${req.quantity}"
                    data-request-expire="${req.processed_at || ''}">
              Открыть
            </button></td>
      </tr>
    `).join('');
    setMessage(labelRequestsStatus, `Запросов: ${requests.length}`);
  }

  async function loadLabelRequests() {
    if (!requestsBody) { return; }
    setMessage(requestsMessage, 'Обновляем список запросов...');
    try {
      const data = await apiFetch('/api/label/requests/');
      renderIssuerRequests(data.requests || []);
      setMessage(requestsMessage, '');
    } catch (err) {
      setMessage(requestsMessage, err.message || 'Не удалось загрузить запросы', true);
    }
  }

  const modal = document.getElementById('request-modal');
  const modalToken = document.getElementById('request-token-name');
  const modalPrice = document.getElementById('request-price');
  const modalQty = document.getElementById('request-qty');
  const modalExpire = document.getElementById('request-expire');
  const modalMessage = document.getElementById('request-message');
  const acceptBtn = document.getElementById('request-accept');
  const rejectBtn = document.getElementById('request-reject');
  let currentRequest = null;

  function openRequestModal(req) {
    currentRequest = req;
    if (modalToken) { modalToken.textContent = req.token_symbol || '—'; }
    if (modalPrice) { modalPrice.textContent = formatMoney(req.price_per_unit); }
    if (modalQty) { modalQty.textContent = formatNumber(req.quantity); }
    if (modalExpire) { modalExpire.textContent = req.processed_at ? new Date(req.processed_at).toLocaleString() : '—'; }
    if (modalMessage) { modalMessage.textContent = ''; }
    openModal(modal);
  }

  if (requestsBody) {
    requestsBody.addEventListener('click', evt => {
      const btn = evt.target.closest('[data-request-open]');
      if (!btn) { return; }
      const req = {
        id: Number(btn.dataset.requestId),
        token_symbol: btn.dataset.requestToken,
        price_per_unit: Number(btn.dataset.requestPrice),
        quantity: Number(btn.dataset.requestQty),
        processed_at: btn.dataset.requestExpire || null,
      };
      openRequestModal(req);
    });
  }

  async function performRequestAction(action) {
    if (!currentRequest) { return; }
    setMessage(modalMessage, 'Выполняем действие...');
    try {
      await apiFetch(`/api/label/requests/${currentRequest.id}/${action}/`, { method: 'POST' });
      setMessage(modalMessage, 'Готово');
      closeModal(modal);
      loadLabelRequests();
      loadStats();
    } catch (err) {
      setMessage(modalMessage, err.message || 'Ошибка', true);
    }
  }

  if (acceptBtn) { acceptBtn.addEventListener('click', () => performRequestAction('accept')); }
  if (rejectBtn) { rejectBtn.addEventListener('click', () => performRequestAction('reject')); }

  document.addEventListener('label-requests-refresh', loadLabelRequests);

  const balancesBody = document.getElementById('label-balances-body');
  const balancesMessage = document.getElementById('balances-message');
  const balancesStatus = document.getElementById('balances-status');
  const sellModal = document.getElementById('label-sell-modal');
  const sellForm = document.getElementById('label-sell-form');
  const sellMessage = document.getElementById('label-sell-message');

  function renderBalances(balances) {
    if (!balancesBody) { return; }
    if (!balances.length) {
      balancesBody.innerHTML = '<tr><td colspan="4">Баланс пуст.</td></tr>';
      setMessage(balancesStatus, 'Нет позиций');
      return;
    }
    balancesBody.innerHTML = balances.map(balance => `
      <tr>
        <td><strong>${balance.token_name}</strong><div class="meta">${balance.token_symbol}</div></td>
        <td>${formatNumber(balance.amount)}</td>
        <td>${new Date(balance.updated_at).toLocaleString()}</td>
        <td><button class="primary-btn" data-sell-token data-token-id="${balance.token_id}" data-token-name="${balance.token_name}">Продать</button></td>
      </tr>
    `).join('');
    setMessage(balancesStatus, `Позиций: ${balances.length}`);
  }

  async function loadBalances() {
    if (!balancesBody) { return; }
    setMessage(balancesMessage, 'Загружаем баланс...');
    try {
      const data = await apiFetch('/api/label/balances/');
      renderBalances(data.balances || []);
      setMessage(balancesMessage, '');
    } catch (err) {
      setMessage(balancesMessage, err.message || 'Не удалось загрузить баланс', true);
    }
  }

  if (balancesBody) {
    balancesBody.addEventListener('click', evt => {
      const btn = evt.target.closest('[data-sell-token]');
      if (!btn || !sellForm) { return; }
      sellForm.reset();
      sellForm.querySelector('[name="token_name"]').value = btn.dataset.tokenName || '';
      setMessage(sellMessage, '');
      openModal(sellModal);
    });
  }

  if (sellForm) {
    sellForm.addEventListener('submit', async evt => {
      evt.preventDefault();
      const token = getCurrentToken();
      if (!token) {
        setMessage(sellMessage, 'Назначьте токен перед продажей', true);
        return;
      }
      const formData = new FormData(sellForm);
      const payload = {
        investor_id: formData.get('investor_id'),
        amount: formData.get('amount'),
        price_per_token: formData.get('price_per_token'),
        comment: formData.get('comment'),
      };
      setMessage(sellMessage, 'Создаём сделку...');
      try {
        await apiFetch('/api/label/deals/create/', { method: 'POST', body: payload });
        setMessage(sellMessage, 'Готово');
        closeModal(sellModal);
        document.dispatchEvent(new CustomEvent('label-deals-refresh'));
        await Promise.all([loadStats(), loadBalances(), loadProfit()]);
      } catch (err) {
        setMessage(sellMessage, err.message || 'Ошибка', true);
      }
    });
  }

  const profitBody = document.getElementById('profit-body');
  const profitMessage = document.getElementById('profit-message');
  const profitStatus = document.getElementById('profit-status');

  function renderProfit(items) {
    if (!profitBody) { return; }
    if (!items.length) {
      profitBody.innerHTML = '<tr><td colspan="4">Нет данных.</td></tr>';
      setMessage(profitStatus, 'Нет сделок');
      return;
    }
    profitBody.innerHTML = items.map(item => `
      <tr>
        <td>${item.token}</td>
        <td>${formatMoney(item.cost)}</td>
        <td>${formatMoney(item.revenue)}</td>
        <td>${formatMoney(item.profit)}</td>
      </tr>
    `).join('');
    setMessage(profitStatus, `Токенов: ${items.length}`);
  }

  async function loadProfit() {
    if (!profitBody) { return; }
    setMessage(profitMessage, 'Загружаем прибыль...');
    try {
      const data = await apiFetch('/api/label/profit/');
      renderProfit(data.profit || []);
      setMessage(profitMessage, '');
    } catch (err) {
      setMessage(profitMessage, err.message || 'Не удалось загрузить прибыль', true);
    }
  }

  loadStats();
  loadTokens();
  loadLabelRequests();
  loadBalances();
  loadProfit();

  document.addEventListener('keydown', evt => {
    if (!(evt.altKey && evt.shiftKey)) { return; }
    const key = evt.code;
    const map = {
      'Digit1': () => switchTab('tokens'),
      'Digit2': () => switchTab('balances'),
      'Digit3': () => switchTab('requests'),
      'Digit4': () => switchTab('deals'),
      'Digit5': () => switchTab('index'),
      'Digit6': () => switchTab('profit'),
      'Digit7': () => switchTab('history'),
      'Digit8': () => switchTab('news'),
      'Digit9': () => switchTab('settings'),
      'KeyR': () => Promise.all([loadStats(), loadTokens(), loadLabelRequests(), loadBalances(), loadProfit()]),
      'KeyL': () => logoutBtn && logoutBtn.click(),
    };
    if (!map[key]) { return; }
    evt.preventDefault();
    map[key]();
  });
})();




