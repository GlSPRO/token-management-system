# Django Token Investment

Полноценное учебное приложение для демонстрации защищённой клиент‑серверной системы инвестиций в токены. Проект включает элементы серверной логики (ORM + хранимые процедуры), аудит, бэкапы, API, клиентский прототип и тесты.

## Состав предметной области
Основные сущности (все представлены в `tokens/models.py`):
- **Issuer / Label / Investor / Token / Holding / Transaction / PriceHistory** — базовый цикл эмиссии и продаж.
- **UserProfile** — связывает Django‑пользователя с ролью и доменным объектом.
- **UserPreference** — серверное хранилище тем, форматов дат/чисел, размера страниц, горячих клавиш и сохранённых фильтров.
- **TokenOrder** — заявки лейблов и инвесторов (покупка/продажа); служат входом для процедур и аналитики.
- **DividendSchedule / DividendPayout** — расписание начислений и фактические выплаты процентов инвесторам.
- **AnalyticsSnapshot** — материал для отчётов и визуализаций (агрегаты по токенам).

Отчётные представления (`sql/business_operations.sql`):
- `token_performance_view` — текущие остатки лейблов/инвесторов и рыночная стоимость портфеля.
- `investor_dividend_view` — свод по выплаченным дивидендам.

## Быстрый старт (PowerShell, SQLite по умолчанию)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
UI‑демо: получив JWT (`POST /api/auth/token/`), сохраните `access` в `localStorage` и откройте `frontend/index.html` (например, `python -m http.server 3000` из каталога `frontend`).

## Postgres и миграции
Хранимые процедуры/VIEW применяются только при работе с PostgreSQL (используются из API и management-команд). Настройка окружения через переменные:
```powershell
$env:DATABASE_HOST = 'localhost'
$env:DATABASE_NAME = 'tokensdb'
$env:DATABASE_USER = 'postgres'
$env:DATABASE_PASSWORD = 'postgres'
python manage.py migrate --noinput
```
Используемые процедуры (см. `sql/business_operations.sql`):
1. `sp_issue_tokens` — атомарное размещение токенов эмитента лейблу.
2. `sp_label_sell_tokens` — продажа лейблом инвестору с обновлением остатков и журнала.
3. `sp_run_dividend_schedule` — начисление процентов всем инвесторам по расписанию.

При работе через ORM код автоматически переключается на эти процедуры, если `connection.vendor == 'postgresql'`. Управляемый запуск расписаний доступен:
```powershell
python manage.py run_dividend_schedule <schedule_id>
```
и по API `POST /api/dividend-schedules/{id}/execute/` (для роли Issuer).

## API
Базовое пространство `/api/` (см. `tokens/urls.py`). Дополнительно к CRUD по основным моделям доступны:
- `/api/user-preferences/` — сохранение настроек интерфейса (горячие клавиши, тема, фильтры).
- `/api/orders/` — заявки лейблов/инвесторов.
- `/api/dividend-schedules/` (+ `/execute/`) и `/api/dividend-payouts/`.
- `/api/analytics-snapshots/` — готовые к выгрузке срезы для отчётов.

JWT: `POST /api/auth/token/`, `POST /api/auth/token/refresh/`. Профиль — `GET /api/auth/me/`. Дашборды по ролям находятся в `/api/dashboard/*`.

## Тестирование
Команда `python manage.py test` покрывает базовые e2e‑сценарии (эмиссия → продажа → портфель), работу настроек/ордеров и выполнение дивидендов. Расширяйте `tokens/tests.py` под собственные кейсы.

## Бэкапы и восстановление
PowerShell‑скрипты в `scripts/`:
- `scripts/backup.ps1` — создание дампа БД (для Postgres — `pg_dump`, для SQLite — копия файла).
- `scripts/restore.ps1` — восстановление из дампа.
Регламент: описывайте частоту и места хранения дампов в README_LOCAL или пояснительной записке, демонстрируйте восстановление на стенде.

## Документация
- `README_LOCAL.md` — зачистка под локальный запуск и регламенты (Postgres/Docker, секреты, backup/restore).
- Пояснительная записка (структура из задания) должна ссылаться на: ER‑диаграмму, словарь данных, меры защиты (RBAC, аудит, шифрование), план тестирования, регламент резервных копий.

## Полезные команды
```powershell
# загрузка демонстрационных данных
python manage.py seed_demo

# бэкап / восстановление
.\scripts\backup.ps1
.\scripts\restore.ps1

# запуск начисления дивидендов через ORM/процедуру
python manage.py run_dividend_schedule 1
```

Следите за обновлением переменных окружения (`.env`, `.env.example`), параметров JWT/CORS и зафиксируйте изменения в Git с понятной историей (требование курсового проекта).