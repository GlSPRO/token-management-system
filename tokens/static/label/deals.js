(() => {
  if (!window.LabelDashboard) { return; }
  const { apiFetch, setMessage, formatMoney, formatNumber, openModal } = window.LabelDashboard;

  const dealsBody = document.getElementById('deals-body');
  const dealsMessage = document.getElementById('deals-message');
  const exportBtn = document.getElementById('export-deals');
  const detailsModal = document.getElementById('deal-details-modal');
  const detailsBody = document.getElementById('deal-details-body');

  if (!dealsBody) { return; }

  let dealsCache = [];

  function renderDeals(deals) {
    if (!deals.length) {
      dealsBody.innerHTML = '<tr><td colspan="7">Сделок пока нет.</td></tr>';
      return;
    }
    dealsBody.innerHTML = deals.map(deal => `
      <tr>
        <td>${new Date(deal.created_at).toLocaleString()}</td>
        <td>${deal.token_symbol || '—'}</td>
        <td>${formatMoney(deal.price_per_token)}</td>
        <td>${formatNumber(deal.amount)}</td>
        <td>${formatMoney((deal.price_per_token || 0) * (deal.amount || 0))}</td>
        <td>${deal.investor_name || '—'}</td>
        <td><button class="secondary-btn" data-deal-id="${deal.id}">Детали</button></td>
      </tr>
    `).join('');
  }

  async function loadDeals() {
    setMessage(dealsMessage, 'Загружаем сделки...');
    try {
      const data = await apiFetch('/api/label/deals/');
      dealsCache = data.deals || [];
      renderDeals(dealsCache);
      setMessage(dealsMessage, '');
    } catch (err) {
      setMessage(dealsMessage, err.message || 'Не удалось загрузить сделки', true);
    }
  }

  dealsBody.addEventListener('click', evt => {
    const btn = evt.target.closest('[data-deal-id]');
    if (!btn) { return; }
    const deal = dealsCache.find(item => String(item.id) === btn.dataset.dealId);
    if (!deal || !detailsBody) { return; }
    detailsBody.innerHTML = `
      <p><strong>Токен:</strong> ${deal.token_symbol}</p>
      <p><strong>Количество:</strong> ${formatNumber(deal.amount)}</p>
      <p><strong>Цена:</strong> ${formatMoney(deal.price_per_token)}</p>
      <p><strong>Инвестор:</strong> ${deal.investor_name || '—'}</p>
      <p><strong>Дата:</strong> ${new Date(deal.created_at).toLocaleString()}</p>
    `;
    openModal(detailsModal);
  });

  if (exportBtn) {
    exportBtn.addEventListener('click', () => {
      window.location.href = '/api/label/deals/export/';
    });
  }

  document.addEventListener('label-deals-refresh', loadDeals);

  loadDeals();
})();
