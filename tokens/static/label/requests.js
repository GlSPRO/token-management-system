(() => {
  if (!window.LabelDashboard) { return; }
  const {
    apiFetch,
    setMessage,
    openModal,
    closeModal,
    formatMoney,
    formatNumber,
    getCurrentToken,
    tokenEventName,
  } = window.LabelDashboard;

  const initialIssuerData = document.getElementById('label-initial-issuer-requests');
  const initialInvestorData = document.getElementById('label-initial-investor-requests');
  const initialDemandData = document.getElementById('label-initial-demand');

  const requestsBody = document.getElementById('requests-body');
  const requestsStatus = document.getElementById('requests-status');
  const requestsWaitingStatus = document.getElementById('requests-waiting-status');
  const requestsMessage = document.getElementById('requests-table-message');

  const investorBody = document.getElementById('investor-requests-body');
  const investorStatus = document.getElementById('investor-requests-status');
  const investorMessage = document.getElementById('investor-requests-message');

  const demandInfo = document.getElementById('demand-recommendation');
  const refreshDemandBtn = document.getElementById('refresh-demand');

  const demandModalTrigger = document.getElementById('open-topup-modal');
  const topupModal = document.getElementById('label-topup-modal');
  const topupForm = document.getElementById('label-topup-form');
  const topupMessage = document.getElementById('topup-message');
  const topupTokenName = topupForm ? topupForm.querySelector('#topup-token-name') : null;
  const topupRecommendedInput = document.getElementById('topup-recommended');
  const topupQuantityInput = topupForm ? topupForm.querySelector('[name="quantity"]') : null;
  const topupPriceInput = topupForm ? topupForm.querySelector('[name="price"]') : null;

  const requestModal = document.getElementById('request-modal');
  const requestToken = document.getElementById('request-token-name');
  const requestPrice = document.getElementById('request-price');
  const requestQty = document.getElementById('request-qty');
  const requestStatus = document.getElementById('request-status');
  const requestMessage = document.getElementById('request-message');
  const requestPayBtn = document.getElementById('request-pay');
  const requestCancelBtn = document.getElementById('request-cancel');
  const requestMethodSelect = document.getElementById('request-method');
  const requestReferenceInput = document.getElementById('request-reference');
  const requestPaymentFields = document.getElementById('request-payment-fields');

  let currentIssuerRequest = null;
  let demandTokens = [];

  function bootstrap() {
    try {
      if (initialIssuerData) {
        const payload = JSON.parse(initialIssuerData.textContent);
        renderIssuerRequests(payload || []);
      }
      if (initialInvestorData) {
        const payload = JSON.parse(initialInvestorData.textContent);
        renderInvestorRequests(payload || []);
      }
      if (initialDemandData) {
        const payload = JSON.parse(initialDemandData.textContent || '{}');
        renderDemandInfo(payload || {});
      }
    } catch (err) {
      console.warn('bootstrap error', err);
    }
  }
  const setPillValue = (node, text) => { if (node) { node.textContent = text; } };

  function renderIssuerRequests(requests) {
    if (!requestsBody) { return; }
    if (!requests.length) {
      requestsBody.innerHTML = '<tr><td colspan="5">Заявок пока нет.</td></tr>';
      setPillValue(requestsStatus, '0');
      setPillValue(requestsWaitingStatus, '0');
      return;
    }
    requestsBody.innerHTML = requests.map(req => {
      const status = req.status_display || req.status;
      const buttonAttrs = `data-request-open data-request-id="${req.id}" data-request-token="${req.token_symbol || ''}" data-request-price="${req.price_per_unit}" data-request-qty="${req.quantity}" data-request-status="${status}" data-request-state="${req.status || ''}" data-can-pay="${req.can_pay ? '1' : ''}" data-can-cancel="${req.can_cancel ? '1' : ''}"`;
      const actions = [];
      if (req.can_pay) {
        actions.push(`<button class="primary-btn" ${buttonAttrs} data-request-action="pay">Оплатить</button>`);
      }
      if (req.can_cancel) {
        actions.push(`<button class="secondary-btn" ${buttonAttrs} data-request-action="cancel">Отменить</button>`);
      }
      if (!actions.length) {
        actions.push('<span class="meta">Нет действий</span>');
      }
      return `
        <tr>
          <td>${req.token_symbol || '—'}</td>
          <td>${formatMoney(req.price_per_unit)}</td>
          <td>${formatNumber(req.quantity)}</td>
          <td><span class="pill">${status}</span></td>
          <td>${actions.join(' ')}</td>
        </tr>
      `;
    }).join('');
    const newCount = requests.filter(r => r.status === 'NEW').length;
    const waitingCount = requests.filter(r => r.status === 'WAIT_PAYMENT').length;
    setPillValue(requestsStatus, `${newCount}`);
    setPillValue(requestsWaitingStatus, `${waitingCount}`);
  }

  async function loadLabelRequests() {
    if (!requestsBody) { return; }
    setMessage(requestsMessage, 'Обновляем заявки...');
    try {
      const data = await apiFetch('/api/label/requests/');
      renderIssuerRequests(data.requests || []);
      setMessage(requestsMessage, '');
    } catch (err) {
      setMessage(requestsMessage, err.message || 'Не удалось загрузить заявки', true);
    }
  }

  


function renderInvestorRequests(requests) {
    if (!investorBody) { return; }
    if (!requests.length) {
      investorBody.innerHTML = '<tr><td colspan="6">No investor requests yet.</td></tr>';
      setPillValue(investorStatus, '0');
      return;
    }
    investorBody.innerHTML = requests.map(req => {
      const status = req.status_display || req.status;
      const actions = [];
      if (req.status === 'NEW') {
        const disabled = req.can_approve ? '' : 'disabled';
        const title = !req.can_approve && req.reason ? `title="${req.reason}"` : '';
        actions.push(`<button class="primary-btn" data-investor-action="approve" data-request-id="${req.id}" ${disabled} ${title}>Approve</button>`);
      }
      if (['NEW', 'APPROVED'].includes(req.status)) {
        actions.push(`<button class="secondary-btn" data-investor-action="reject" data-request-id="${req.id}">Reject</button>`);
      }
      const reasonRow = (!req.can_approve && req.reason)
        ? `<div class="meta" style="margin-top:6px;color:var(--danger);font-size:12px;">${req.reason}</div>`
        : '';
      return `
        <tr>
          <td>${req.investor_name || '-'}</td>
          <td>${req.token_symbol || '-'}</td>
          <td>${formatMoney(req.price_per_unit)}</td>
          <td>${formatNumber(req.quantity)}</td>
          <td><span class="pill">${status}</span>${reasonRow}</td>
          <td>${actions.join(' ') || '-'}</td>
        </tr>
      `;
    }).join('');
    setPillValue(investorStatus, `${requests.filter(r => r.status === 'NEW').length}`);
  }

  async function performInvestorRequestAction(id, action) {
    setMessage(investorMessage, 'Сохраняем...');
    try {
      await apiFetch(`/api/label/investor_requests/${id}/${action}/`, { method: 'POST' });
      setMessage(investorMessage, 'Готово');
      loadInvestorRequests();
      document.dispatchEvent(new CustomEvent('label-requests-refresh'));
    } catch (err) {
      setMessage(investorMessage, err.message || 'Ошибка выполнения действия', true);
    }
  }

  function renderDemandInfo(data) {
    if (!demandInfo) { return; }
    demandTokens = data.tokens || [];
    const tokenDemand = demandTokens[0] || null;
    const pending = data.pending_requests || 0;
    if (!tokenDemand) {
      demandInfo.innerHTML = '<p>Данных о спросе пока нет. Назначьте токен и соберите заявки от инвесторов, чтобы получить рекомендации.</p>';
    } else {
      demandInfo.innerHTML = `
        <p>Заявок от инвесторов: ${pending}</p>
        <table class="mini-table">
          <thead><tr><th>Токен</th><th>Спрос</th><th>На руках</th><th>Рекомендация</th></tr></thead>
          <tbody>
            <tr>
              <td>${tokenDemand.token_symbol || tokenDemand.token_name || '\u2014'}</td>
              <td>${formatNumber(tokenDemand.pending_quantity)}</td>
              <td>${formatNumber(tokenDemand.available_quantity)}</td>
              <td>${formatNumber(tokenDemand.recommended_quantity)}</td>
            </tr>
          </tbody>
        </table>
      `;
    }
    updateTopupTokenFields(tokenDemand);
  }

  function updateTopupTokenFields(tokenDemand) {
    const token = getCurrentToken();
    if (topupTokenName) {
      topupTokenName.value = token ? `${token.name} (${token.symbol || ''})` : 'Не назначен';
    }
    if (topupRecommendedInput) {
      topupRecommendedInput.value = tokenDemand ? formatNumber(tokenDemand.recommended_quantity) : '';
    }
    if (topupQuantityInput && tokenDemand && Number(tokenDemand.recommended_quantity) > 0) {
      topupQuantityInput.value = tokenDemand.recommended_quantity;
    }
  }

  async function loadDemandRecommendation() {
    if (!demandInfo) { return; }
    demandInfo.classList.add('loading');
    try {
      const data = await apiFetch('/api/label/demand/recommendation/');
      renderDemandInfo(data);
    } catch (err) {
      demandInfo.innerHTML = `<p class="error">${err.message || 'Не удалось получить рекомендации'}</p>`;
    } finally {
      demandInfo.classList.remove('loading');
    }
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
      status_display: btn.dataset.requestStatus || '',
      can_pay: btn.dataset.canPay === '1',
      can_cancel: btn.dataset.canCancel === '1',
    };
      openIssuerRequestModal(req);
    });
  }

  if (requestPayBtn) {
    requestPayBtn.addEventListener('click', () => performIssuerRequestAction('pay'));
  }
  if (requestCancelBtn) {
    requestCancelBtn.addEventListener('click', () => performIssuerRequestAction('cancel'));
  }
  if (requestMethodSelect) {
    requestMethodSelect.addEventListener('change', () => {
      if (requestMessage) { setMessage(requestMessage, ''); }
    });
  }

  if (investorBody) {
    investorBody.addEventListener('click', evt => {
      const btn = evt.target.closest('[data-investor-action]');
      if (!btn || btn.disabled) { return; }
      const id = btn.dataset.requestId;
      const action = btn.dataset.investorAction;
      if (id && action) {
        performInvestorRequestAction(id, action);
      }
    });
  }

  if (refreshDemandBtn) {
    refreshDemandBtn.addEventListener('click', () => loadDemandRecommendation());
  }

  if (demandModalTrigger && topupModal) {
    demandModalTrigger.addEventListener('click', () => {
      if (topupMessage) { setMessage(topupMessage, ''); }
      if (!demandTokens.length) {
        loadDemandRecommendation().then(() => openModal(topupModal));
      } else {
        openModal(topupModal);
      }
    });
  }

  if (topupForm) {
    topupForm.addEventListener('submit', async evt => {
      evt.preventDefault();
      const token = getCurrentToken();
      if (!token) {
        setMessage(topupMessage, 'Select a token before topping up', true);
        return;
      }
      const formData = new FormData(topupForm);
      const price = Number(formData.get('price'));
      const quantity = Number(formData.get('quantity'));
      if (!price || !quantity || price <= 0 || quantity <= 0) {
        setMessage(topupMessage, 'Price and quantity must be greater than zero', true);
        return;
      }
      const total = price * quantity;
      setMessage(topupMessage, 'Depositing dollars to the wallet...');
      try {
        await apiFetch('/api/label/wallet/deposit/', { method: 'POST', body: { amount: total } });
        setMessage(topupMessage, 'Wallet replenished, sending request...');
        await apiFetch('/api/label/requests/send/', {
          method: 'POST',
          body: {
            price: formData.get('price'),
            quantity: formData.get('quantity'),
            comment: formData.get('comment'),
          },
        });
        setMessage(topupMessage, 'Request submitted');
        closeModal(topupModal);
        topupForm.reset();
        loadLabelRequests();
      } catch (err) {
        setMessage(topupMessage, err.message || 'Top-up failed', true);
      }
    });
  }
  function openIssuerRequestModal(req) {
    currentIssuerRequest = req;
    if (!requestModal) { return; }
    if (requestToken) { requestToken.textContent = req.token_symbol || '-'; }
    if (requestPrice) { requestPrice.textContent = formatMoney(req.price_per_unit); }
    if (requestQty) { requestQty.textContent = formatNumber(req.quantity); }
    if (requestStatus) { requestStatus.textContent = req.status_display || req.status || '-'; }
    if (requestMessage) { setMessage(requestMessage, ''); }
    if (requestMethodSelect) { requestMethodSelect.value = ''; }
    if (requestReferenceInput) { requestReferenceInput.value = ''; }
    if (requestPaymentFields) {
      requestPaymentFields.style.display = req.can_pay ? 'grid' : 'none';
    }
    if (requestPayBtn) { requestPayBtn.disabled = !req.can_pay; }
    if (requestCancelBtn) { requestCancelBtn.disabled = !req.can_cancel; }
    openModal(requestModal);
  }

  async function performIssuerRequestAction(action) {
    if (!currentIssuerRequest) { return; }
    const payload = {};
    if (action === 'pay') {
      const method = requestMethodSelect ? requestMethodSelect.value : '';
      if (!method) {
        setMessage(requestMessage, 'Укажите способ оплаты', true);
        return;
      }
      payload.payment_method = method;
      if (requestReferenceInput) {
        payload.payment_reference = requestReferenceInput.value || '';
      }
    }
    setMessage(requestMessage, 'Обрабатываем запрос...');
    try {
      await apiFetch(`/api/label/requests/${currentIssuerRequest.id}/${action}/`, { method: 'POST', body: payload });
      setMessage(requestMessage, action === 'pay' ? 'Оплата подтверждена' : 'Запрос обновлён');
      closeModal(requestModal);
      loadLabelRequests();
      loadInvestorRequests();
    } catch (err) {
      setMessage(requestMessage, err.message || 'Не удалось выполнить действие', true);
    }
    currentIssuerRequest = null;
  }
  document.addEventListener(tokenEventName || 'label-token-updated', () => {
    const tokenDemand = demandTokens[0] || null;
    updateTopupTokenFields(tokenDemand);
  });

  document.addEventListener('label-requests-refresh', () => {
    loadLabelRequests();
    loadInvestorRequests();
  });

  loadLabelRequests();
  loadInvestorRequests();
  if (!initialDemandData) {
    loadDemandRecommendation();
  }
  bootstrap();
})();


