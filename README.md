# Донор-бот МИФИ

Telegram-бот записи и сопровождения доноров крови для донорского движения НИЯУ МИФИ: анкета противопоказаний, запись на День Донора, автоматические напоминания, QR-подтверждение донации и админ-панель с аналитикой — вместо ручных списков в Excel и очереди в чате.

[![CI](https://github.com/sasha2004-art/donor-bot-telegram/actions/workflows/ci.yml/badge.svg)](https://github.com/sasha2004-art/donor-bot-telegram/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![aiogram](https://img.shields.io/badge/aiogram-3.4-2CA5E0?logo=telegram&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker_Compose-ready-2496ED?logo=docker&logoColor=white)
![tests](https://img.shields.io/badge/tests-124_passed-2ea44f)
![ruff](https://img.shields.io/badge/style-ruff_+_bandit-261230)
![license](https://img.shields.io/badge/license-MIT-blue)

## О проекте

Донорское движение МИФИ проводит Дни Донора несколько раз в семестр. До появления бота запись велась вручную: организатор публиковал форму, собирал ответы в таблицу, сверял, кто уже сдавал кровь и у кого действует медотвод, и вручную напоминал каждому о дате. Ошибки в этих списках стоили донорам лишних поездок, а организаторам — часов переписки.

Бот закрывает весь цикл:

- **донор** проходит регистрацию по контакту Telegram, заполняет анкету, видит только те Дни Донора, куда реально может записаться, и получает напоминания по расписанию;
- **организатор** создаёт мероприятия в боте, видит заполняемость и явку, выгружает списки участников и делает рассылки по сегментам аудитории;
- **волонтёр** на площадке подтверждает донацию сканированием QR-кода — донация сразу попадает в профиль донора.

Анкета из 17 вопросов, расчёт медотвода, лимиты участников, роли и напоминания исполняются на стороне бота — организатору не нужно считать это вручную.

## Визуальный обзор

**01 · Архитектура и путь донора.** Telegram-клиент → aiogram-диспетчер (middlewares, FSM в Redis, роутеры по ролям) → FastAPI для Web App; данные в PostgreSQL, автоматизация в APScheduler. Ниже — шесть шагов от регистрации до обратной связи.

![Схема архитектуры и пользовательского пути](docs/screenshots/01-architecture.png)

**02 · Путь донора в боте.** Главное меню с пятью сценариями, список открытых мероприятий с учётом медотвода и лимита, карточка записи с QR-кодом, добавлением в календарь и отменой в один тап.

![Три экрана бота: меню, список мероприятий, карточка записи](docs/screenshots/02-donor-flow.png)

**03 · Админ-панель.** Управление мероприятиями, рассылки с выбором аудитории и превью, KPI и отчёты — всё внутри Telegram. Экспорт и импорт XLSX доступны только главному администратору.

![Админ-панель бота: меню, рассылка, KPI](docs/screenshots/03-admin-panel.png)

**04 · Напоминания и Web App.** Планировщик отправляет напоминания за 7, 3 и 2 дня, за сутки и за 2 часа до донации; анкета противопоказаний открывается как Telegram Web App и оформляет медотвод автоматически.

![Напоминание о донации и анкета в Telegram Web App](docs/screenshots/04-reminders-webapp.png)

## Ключевой функционал

**Донор**

- Регистрация по контакту Telegram с проверкой принадлежности номера, анкета (ФИО, вуз, факультет, группа, пол) и согласие на обработку персональных данных.
- Профиль: количество и история донаций, дата, с которой возможна следующая сдача, статус донора костного мозга (ДКМ).
- Запись на День Донора: список открытых мероприятий, проверка лимита участников и действующего медотвода перед записью.
- QR-код донации с подписью HMAC-SHA256 — подделать или переиспользовать чужой код нельзя.
- Экспорт события в календарь (`.ics`), отмена записи, информация о подготовке, противопоказаниях и восстановлении после донации.
- Вопрос организаторам прямо из бота.

**Организатор**

- Создание мероприятий по шагам: название, дата и время, адрес и геоточка, тип донации, лимит участников, центр крови; открытие и закрытие регистрации, отмена мероприятия с уведомлением всех записавшихся.
- Списки участников и отчёты в XLSX (топ доноров, «угасающие» доноры, донации, явка), графики `matplotlib`.
- Рассылки по сегментам: все пользователи, волонтёры и админы, участники конкретного мероприятия — с превью и подтверждением.
- Аналитика: KPI, разбор по мероприятиям, конверсия анкет, кандидаты в регистр ДКМ.
- Редактирование информационных разделов и управление пользователями (роли, блокировки, ручные медотводы).

**Волонтёр**

- Меню волонтёра, поиск донора по QR-коду или вручную, подтверждение донации с расчётом даты следующей возможной сдачи.

## Стек и архитектура

| Слой | Технологии |
| --- | --- |
| Бот | Python 3.11, aiogram 3.4 (long polling, FSM, inline-клавиатуры, фильтры ролей) |
| Web | FastAPI, uvicorn, Telegram Web App (`webapp/index.html`), проверка `initData` по HMAC-SHA256 |
| Данные | PostgreSQL 15, SQLAlchemy 2.0 async + asyncpg, Alembic, Redis 7 для FSM |
| Автоматизация | APScheduler (напоминания, опрос после донации), `qrcode` + `pyzbar` для QR, `ics` для календаря |
| Отчёты | pandas, openpyxl, matplotlib |
| Инфраструктура | Docker, Docker Compose (bot + db + redis + ngrok), GitHub Actions CI |
| Качество | pytest + pytest-asyncio (124 теста на SQLite in-memory), ruff, bandit |

### Инженерные решения

- **Роли без «магических» проверок.** `RoleFilter` читает роль пользователя из БД и применяется к каждому callback-хендлеру админ-панели; главный администратор задаётся `SUPER_ADMIN_ID` при первом запуске. Экспорт и импорт базы доступны только ему.
- **Медотвод как данные, а не как переписка.** Ответы анкеты сохраняются в `surveys`, вердикт считается по правилам абсолютных и временных противопоказаний, а `medical_waivers` хранит дату окончания отвода. Все проверки записи и напоминаний читают эти таблицы — один источник правды и в боте, и в отчётах.
- **Идемпотентные напоминания.** Планировщик запускается ежедневно и проходит по мероприятиям в окнах «7 / 3 / 2 дня, сутки, 2 часа»; флаги отправки (`survey_reminder_sent` и аналоги) пишутся в БД в той же транзакции, поэтому повторных сообщений при рестарте контейнера нет.
- **QR-код, которому можно доверять.** В QR кладётся JSON с подписью `sha256(json + QR_SECRET_KEY)`; сканирование проверяет подпись и статус регистрации. Даже если код сфотографирован, без записи на конкретное мероприятие он бесполезен.
- **Проверка Web App на сервере.** `POST /api/submit_survey` валидирует `initData` (HMAC-SHA256 с ключом `WebAppData` + `BOT_TOKEN`), ищет пользователя по `telegram_id`, а если тот ещё не заходил в бота — досвязывает `telegram_id` по username. Ответ приходит в чат от бота.
- **Один процесс на бота и API.** `main.py` поднимает FastAPI и polling в одном asyncio-цикле: меньше сущностей в проде, общий пул соединений и одна точка healthcheck (`GET /health`).
- **Конфигурация только в окружении.** `pydantic-settings` читает `.env`, все секреты — `SecretStr`, в репозитории лежит только `.env.example` с заглушками; в `.gitignore` исключены `.env`, базы, `.session`, дампы `.xlsx`, логи.
- **Дисциплина качества.** 124 pytest-теста покрывают регистрацию, FSM админки, права доступа, правила медотвода, планировщик, API и утилиты; `ruff check` + `ruff format --check` + `bandit` прогоняются в CI на каждый push.

## Быстрый запуск

### Docker Compose (рекомендуется)

```bash
git clone https://github.com/sasha2004-art/donor-bot-telegram.git
cd donor-bot-telegram

cp .env.example .env      # BOT_TOKEN из @BotFather, SUPER_ADMIN_ID, пароли БД
docker compose up --build
```

Поднимаются четыре сервиса: `db` (PostgreSQL 15), `redis`, `bot` (aiogram + FastAPI на `:8000`) и `ngrok` — только в профиле `webapp`, он нужен для Telegram Web App:

```bash
docker compose --profile webapp up --build   # + публичный HTTPS для анкеты
```

Проверка живости: `curl http://localhost:8000/health` → `{"status":"ok"}`.

### Локально без Docker

```bash
docker compose up -d db redis          # инфраструктура в контейнерах
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt

cp .env.example .env                   # в .env поменяйте DB_HOST на localhost
python main.py                         # бот + API на http://localhost:8000
```

Демо-данные для локальной проверки (1000 доноров, прошедшие и будущие мероприятия, донации, медотводы).
Скриптам нужен `faker` из `requirements-dev.txt`:

```bash
python populate_db.py        # базовая база: доноры, мероприятия, регистрации, донации
python collector_faker.py    # история донаций по сегментам — для отчётов и аналитики
```

Вариант полностью в Docker:

```bash
docker compose run --rm bot sh -c "pip install -q -r requirements-dev.txt && python populate_db.py"
```

### Переменные окружения

| Переменная | Назначение |
| --- | --- |
| `BOT_TOKEN` | токен бота из @BotFather |
| `SUPER_ADMIN_ID` | Telegram ID главного администратора (создаётся при первом запуске) |
| `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASS` | подключение к PostgreSQL (`DB_HOST=db` в compose, `localhost` локально) |
| `QR_SECRET_KEY` | соль для подписи QR-кодов донаций |
| `NGROK_AUTHTOKEN` | токен ngrok для Web App; пустой — бот работает без анкеты |

## Тесты и качество кода

```bash
pip install -r requirements-dev.txt
pytest -q                     # 124 теста, SQLite in-memory, без внешних сервисов
ruff check . && ruff format --check .
bandit -q -r bot main.py -ll
```

Тесты не требуют ни PostgreSQL, ни Redis: `tests/conftest.py` подставляет безопасные заглушки окружения и поднимает схему на `sqlite+aiosqlite`. В CI (`.github/workflows/ci.yml`) выполняется тот же набор команд на Python 3.11.

## Структура репозитория

```
main.py                  # точка входа: FastAPI + polling, эндпоинт анкеты, lifespan
bot/
  config_reader.py       # pydantic-settings, все секреты через SecretStr
  db/                    # модели SQLAlchemy и запросы по доменам
    models.py            # User, Event, EventRegistration, Donation, Survey, MedicalWaiver…
    *_requests.py        # user / event / admin / analytics / info / question / merch
  handlers/              # роутеры по ролям: common, student, volunteer, admin/*
  keyboards/             # inline- и reply-клавиатуры
  middlewares/           # DbSession, BlockUser
  filters/role.py        # RoleFilter для админ-панели
  states/states.py       # FSM-состояния диалогов
  utils/                 # scheduler, qr_service, calendar_service, analytics, data_import
webapp/index.html        # Telegram Web App: анкета противопоказаний
alembic/                 # миграции
tests/                   # 124 pytest-теста
docs/screenshots/        # изображения для README
populate_db.py           # генерация демо-данных (Faker)
collector_faker.py       # фейковые донации и опросы для отчётов
verify.py                # ruff + bandit + pytest одной командой
Dockerfile, docker-compose.yml
```

## Ограничения и планы

- Бот работает на long polling; для нескольких инстансов нужен переход на webhook и вынесение планировщика в отдельный воркер, чтобы задачи не дублировались.
- Анкета доступна только при настроенном `NGROK_AUTHTOKEN`. В продакшене вместо ngrok нужен постоянный домен с TLS.
- Мерч и баллы выключены: код магазина остался в проекте, но бизнес-логика сознательно скрыта — фокус на донациях.
- Дальше: экспорт в федеральный регистр ДКМ, интеграция с календарём центра крови, PWA для волонтёров на площадке.

## Лицензия

MIT — см. [LICENSE](LICENSE).
