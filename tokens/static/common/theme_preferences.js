(() => {
  const themeSelect = document.getElementById('theme-select');
  const dateFormatSelect = document.getElementById('date-format-select');
  const timeFormatSelect = document.getElementById('time-format-select');
  const telegramChatInput = document.getElementById('telegram-chat-id');
  const saveButton = document.getElementById('theme-save-btn');
  const messageNode = document.getElementById('theme-message');

  if (!saveButton && !themeSelect && !dateFormatSelect && !timeFormatSelect && !telegramChatInput) {
    return;
  }

  function getCookie(name) {
    const value = `; ${document.cookie}`;
    const parts = value.split(`; ${name}=`);
    if (parts.length === 2) {
      return decodeURIComponent(parts.pop().split(';').shift());
    }
    return '';
  }

  function setMessage(text, isError) {
    if (!messageNode) {
      return;
    }
    messageNode.textContent = text || '';
    messageNode.style.color = isError ? 'var(--danger)' : 'var(--muted)';
  }

  function normalizeTheme(value) {
    return value === 'light' ? 'light' : 'dark';
  }

  function normalizeDateFormat(value) {
    return value === 'YYYY-MM-DD' ? 'YYYY-MM-DD' : 'DD.MM.YYYY';
  }

  function normalizeTimeFormat(value) {
    return value === '12h' ? '12h' : '24h';
  }

  function formatDateByMask(dateObj, mask) {
    const dd = String(dateObj.getDate()).padStart(2, '0');
    const mm = String(dateObj.getMonth() + 1).padStart(2, '0');
    const yyyy = String(dateObj.getFullYear());
    if (mask === 'YYYY-MM-DD') {
      return `${yyyy}-${mm}-${dd}`;
    }
    return `${dd}.${mm}.${yyyy}`;
  }

  function formatTimeByMask(dateObj, mask) {
    const hh = dateObj.getHours();
    const min = String(dateObj.getMinutes()).padStart(2, '0');
    if (mask === '12h') {
      const period = hh >= 12 ? 'PM' : 'AM';
      const h12 = hh % 12 || 12;
      return `${String(h12).padStart(2, '0')}:${min} ${period}`;
    }
    return `${String(hh).padStart(2, '0')}:${min}`;
  }

  function applyDateTimeFormatting(dateMask, timeMask) {
    const nodes = document.querySelectorAll('[data-datetime-iso]');
    nodes.forEach((node) => {
      const iso = node.getAttribute('data-datetime-iso');
      if (!iso) {
        return;
      }
      const dt = new Date(iso);
      if (Number.isNaN(dt.getTime())) {
        return;
      }
      const datePart = formatDateByMask(dt, dateMask);
      const dateOnly = node.getAttribute('data-date-only') === '1';
      node.textContent = dateOnly ? datePart : `${datePart} ${formatTimeByMask(dt, timeMask)}`;
    });
  }

  function applyTheme(themeValue) {
    const normalized = normalizeTheme(themeValue);
    if (document.body) {
      document.body.setAttribute('data-theme', normalized);
    }
    if (themeSelect) {
      themeSelect.value = normalized;
    }
    try {
      localStorage.setItem('tockens_theme', normalized);
    } catch (err) {
      // ignore storage errors
    }
    return normalized;
  }

  function readCachedTheme() {
    try {
      const cached = localStorage.getItem('tockens_theme');
      if (cached) {
        return normalizeTheme(cached);
      }
    } catch (err) {
      // ignore storage errors
    }
    return null;
  }

  const csrfMeta = document.querySelector('meta[name="csrf-token"]');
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
    return fetch(url, init).then(async (response) => {
      let data = null;
      try {
        data = await response.json();
      } catch (err) {
        data = null;
      }
      if (!response.ok) {
        const detail = data && (data.detail || data.message || data.non_field_errors?.join(', '));
        throw new Error(detail || 'Preferences request failed');
      }
      return data || {};
    });
  }

  let preferenceId = null;

  function applyPreferenceValues(pref) {
    const safeTheme = applyTheme(pref.theme || 'dark');
    const safeDateFormat = normalizeDateFormat(pref.date_format);
    const safeTimeFormat = normalizeTimeFormat(pref.time_format);
    const safeTelegramChatId = (pref.telegram_chat_id || '').toString().trim();
    if (themeSelect) {
      themeSelect.value = safeTheme;
    }
    if (dateFormatSelect) {
      dateFormatSelect.value = safeDateFormat;
    }
    if (timeFormatSelect) {
      timeFormatSelect.value = safeTimeFormat;
    }
    if (telegramChatInput) {
      telegramChatInput.value = safeTelegramChatId;
    }
    applyDateTimeFormatting(safeDateFormat, safeTimeFormat);
  }

  async function loadPreferences() {
    const cachedTheme = readCachedTheme();
    if (cachedTheme) {
      applyTheme(cachedTheme);
    }
    try {
      const listData = await apiFetch('/api/user-preferences/');
      const items = Array.isArray(listData) ? listData : (listData.results || []);
      if (!items.length) {
        applyPreferenceValues({
          theme: cachedTheme || 'dark',
          date_format: 'DD.MM.YYYY',
          time_format: '24h',
        });
        return;
      }
      preferenceId = items[0].id;
      applyPreferenceValues(items[0]);
    } catch (err) {
      applyPreferenceValues({
        theme: cachedTheme || 'dark',
        date_format: 'DD.MM.YYYY',
        time_format: '24h',
      });
      setMessage('Не удалось загрузить настройки из профиля', true);
    }
  }

  async function savePreferences() {
    const payload = {
      theme: normalizeTheme(themeSelect ? themeSelect.value : 'dark'),
      date_format: normalizeDateFormat(dateFormatSelect ? dateFormatSelect.value : 'DD.MM.YYYY'),
      time_format: normalizeTimeFormat(timeFormatSelect ? timeFormatSelect.value : '24h'),
      telegram_chat_id: telegramChatInput ? telegramChatInput.value.trim() : '',
    };
    applyTheme(payload.theme);
    setMessage('Сохраняем настройки...');

    try {
      if (preferenceId) {
        await apiFetch(`/api/user-preferences/${preferenceId}/`, {
          method: 'PATCH',
          body: payload,
        });
      } else {
        const created = await apiFetch('/api/user-preferences/', {
          method: 'POST',
          body: payload,
        });
        preferenceId = created.id || null;
      }
      setMessage('Настройки сохранены');
    } catch (err) {
      setMessage(err.message || 'Не удалось сохранить настройки', true);
    }
  }

  if (themeSelect) {
    themeSelect.addEventListener('change', () => {
      applyTheme(themeSelect.value);
    });
  }
  if (saveButton) {
    saveButton.addEventListener('click', () => {
      savePreferences();
    });
  }

  loadPreferences();
})();
