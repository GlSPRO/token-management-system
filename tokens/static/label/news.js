(() => {
  if (!window.LabelDashboard) { return; }
  const { apiFetch, setMessage } = window.LabelDashboard;

  const newsList = document.getElementById('news-list');
  const refreshBtn = document.getElementById('refresh-news');
  const newsMessage = document.getElementById('news-message');

  if (!newsList) { return; }

  function renderNews(items) {
    if (!items.length) {
      newsList.innerHTML = '<p>Новостей пока нет.</p>';
      return;
    }
    newsList.innerHTML = items.map(item => `
      <article class="stat-card" style="padding:16px;margin-bottom:12px;">
        <h4 style="margin:0 0 4px;">${item.title}</h4>
        <p class="meta" style="margin:0 0 8px;">${new Date(item.created_at).toLocaleString()}</p>
        <p style="margin:0;">${item.message}</p>
      </article>
    `).join('');
  }

  async function loadNews() {
    setMessage(newsMessage, 'Загружаем новости...');
    try {
      const data = await apiFetch('/api/label/news/');
      renderNews(data.news || []);
      setMessage(newsMessage, '');
    } catch (err) {
      setMessage(newsMessage, err.message || 'Не удалось загрузить новости', true);
    }
  }

  loadNews();
  if (refreshBtn) {
    refreshBtn.addEventListener('click', loadNews);
  }
})();
