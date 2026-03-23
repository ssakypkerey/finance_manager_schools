# Finance Dashboard — Школы Казахстана

## Контекст проекта

Финансовый дашборд для сети из 10 школ в Казахстане. Владелец (Shynggys) использует для еженедельного мониторинга P&L, KPI директоров и формирования экшн-планов.

## Данные

- **Google Sheet**: `1NXZDe1Sb3ScofJUncnWLd-kYXmpm9bMSr_W9BeQy7Vo`
  - `auezov_P&L_plan` (gid=503847709) — План P&L
  - `auezov_P&L_fact` (gid=9587694) — Факт P&L
  - `auezov_extract` (gid=1166879238) — Выписка транзакций (2957 строк)
  - `auezov_report_1` (gid=424036622) — Аналитический отчёт (123 строки)
- CSV export URL: `https://docs.google.com/spreadsheets/d/{id}/gviz/tq?tqx=out:csv&gid={gid}`
- Лист нужно сделать публичным (Файл → Поделиться → Все у кого есть ссылка)

## Стек

- **Backend**: FastAPI + httpx (async) + pandas
- **Frontend**: React 18 + Tailwind CSS + Recharts (single-file SPA `frontend/index.html`)
- **Standalone**: `dashboard.jsx` — React-компонент с mock-данными для превью

## Структура P&L

- 78 строк × 12 месяцев (Авг 2025 — Июл 2026)
- Два вида дохода: Обучение (родительская оплата) + Подушевое (гос. финансирование)
- Гос. финансирование задерживается (~25 млн тенге), считать что придёт позже
- Ключевой KPI директора: EBITDA без аренды > 30% от выручки
- Отток учеников: 630→560 (11% за Сен-Фев)

## Backend архитектура

```
backend/
├── app/
│   ├── main.py          # FastAPI + CORS + serve frontend
│   ├── config.py         # SchoolConfig + JSON persistence
│   ├── models.py         # Pydantic: SchoolConfig, PnLRow, MonthlyKPI, SchoolReport
│   ├── routes/api.py     # REST API (6 endpoints)
│   └── services/
│       ├── extract.py    # Google Sheets CSV fetcher (httpx async, proxy support)
│       └── analysis.py   # Financial analysis, KPI calc, recommendations (Russian)
├── requirements.txt      # fastapi, uvicorn, httpx, pandas, python-dotenv, pydantic
└── run.py                # Launcher (default port 8000, --port flag)
```

### API endpoints

- `GET /api/schools` — список школ
- `POST /api/schools` — добавить школу (body: {id, name, spreadsheet_id, plan_gid, fact_gid})
- `GET /api/schools/{id}/report` — полный отчёт с рекомендациями
- `GET /api/schools/{id}/pnl` — P&L данные
- `GET /api/owner/dashboard` — сводка по всем школам

### extract.py — важные детали

- Proxy handling для httpx: проверяет HTTP_PROXY/HTTPS_PROXY, пропускает socks
- KEY_ROWS mapping: 0-indexed строки из CSV для каждого показателя P&L
- Парсит CSV с Google Sheets, извлекает числа (убирает пробелы и запятые)

## Frontend

- `frontend/index.html` — полноценный SPA (~50KB), React 18 через CDN, Babel standalone
- Sidebar с навигацией по школам, overview page, school detail page
- Mock data fallback если backend недоступен
- Все тексты на русском

## Что сделано

1. ✅ Анализ P&L данных школы Ауезов (план vs факт)
2. ✅ Аналитический отчёт в Google Sheets (7 блоков, 123 строки)
3. ✅ Backend FastAPI с extract service и analysis engine
4. ✅ Frontend React SPA с графиками и рекомендациями
5. ✅ Standalone dashboard.jsx для превью

## Что нужно сделать

1. **Запушить в GitHub**: `https://github.com/ssakypkerey/finance_manager_schools`
2. **Сделать Google Sheet публичным** для доступа из backend
3. **Задеплоить на Railway**: root dir `backend`, start command `python run.py --port $PORT`
4. **Добавить остальные школы** (сейчас только Ауезов с данными)
5. **Позже**: заменить Google Sheets на прямой ввод данных через web-интерфейс

## Деплой Railway

- Root directory: `backend`
- Start command: `python run.py --port $PORT`
- Environment: PORT назначается автоматически
