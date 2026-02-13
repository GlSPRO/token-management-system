# Локальный запуск и эксплуатация

## 1. Базовая настройка окружения
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
Скрипт `.\scripts\run_local.ps1` автоматизирует создание виртуального окружения, установку зависимостей и запуск `python manage.py runserver` на `http://127.0.0.1:8000`.

## 2. Переменные окружения
Основной файл `.env` создаётся из `.env.example`. Минимальный набор для PostgreSQL:
```properties
DATABASE_HOST=localhost
DATABASE_NAME=tokensdb
DATABASE_USER=postgres
DATABASE_PASSWORD=postgres
```
*SQLite используется автоматически, если переменные не заданы.*

## 3. Миграции и хранимые процедуры
```powershell
python manage.py migrate
```
Команда применяет все ORM‑миграции и, при подключении к PostgreSQL, разворачивает SQL из `tokens/migrations/0004_business_sql.py`, в том числе `sp_issue_tokens`, `sp_label_sell_tokens`, `sp_run_dividend_schedule` и VIEW `token_performance_view`, `investor_dividend_view`.

Проверка на стенде: выполните `python manage.py run_dividend_schedule <id>` и убедитесь, что в `tokens_dividendpayout` появились записи.

## 4. Доступы и роли
- Superuser создаётся через `python manage.py createsuperuser`.
- Остальные пользователи регистрируются через `/api/auth/register/` с ролью `issuer|label|investor`. Права в API контролируются `tokens/permissions.py`.

## 5. Бэкапы/restore
Скрипты PowerShell:
- `.\scripts\backup.ps1` — формирует дамп (для SQLite копия `db.sqlite3`, для PostgreSQL использует `pg_dump` с параметрами из `.env`).
- `.\scripts\restore.ps1` — разворачивает дамп, затем автоматически запускает `python manage.py migrate` и `python manage.py runserver` (при необходимости можно закомментировать).

Рекомендуемый регламент: ежедневные инкрементальные бэкапы + еженедельный полный; хранение на отдельном диске/облаке; ежемесячная проверка восстановления на тестовом сервере.

## 6. Полезные команды
```powershell
# загрузка демо-данных
python manage.py seed_demo

# выполнение дивидендного расписания
python manage.py run_dividend_schedule 1

# экспорт/импорт можно дополнять своими скриптами в каталоге scripts/
```

## 7. Клиент и отчёты
- Демо UI: `frontend/index.html` (локальный сервер `python -m http.server 3000`).
- Отчётные данные доступны через `/api/analytics-snapshots/`, `token_performance_view`, `investor_dividend_view` (подключайтесь напрямую из BI‑инструментов или экспортируйте CSV через API).

## 8. Пояснительная записка
При подготовке курсового материала зафиксируйте:
- ER‑диаграмму из `Диаграмма без названия.drawio.pdf`,
- описание процедур/триггеров, мер защиты, backup/restore,
- тест-план и журналы прогонов (`python manage.py test`, отчёты по SQL-инъекциям и т.п.).

История Git должна отражать ключевые этапы (анализ, проектирование, реализация, тестирование, документирование).
