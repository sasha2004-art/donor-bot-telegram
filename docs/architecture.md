# Архитектура «Донор-бота МИФИ»

Диаграмма в Mermaid — GitHub рендерит её прямо в этом файле. Растровую версию (для README и презентаций) см. в [`screenshots/01-architecture.png`](screenshots/01-architecture.png).

## Компоненты и потоки

```mermaid
flowchart LR
    subgraph TG["Telegram"]
        D["Донор<br/>студент / внешний"]
        V["Волонтёр<br/>подтверждает донацию"]
        A["Администратор<br/>мероприятия, рассылки"]
        WA["Web App<br/>анкета (17 вопросов)"]
    end

    subgraph APP["Python-процесс (main.py)"]
        MW["middlewares<br/>DbSession · BlockUser"]
        RT["routers<br/>common · student · volunteer · admin"]
        FSM["FSM-состояния<br/>RedisStorage"]
        UT["utils<br/>scheduler · QR · ICS · analytics"]
        API["FastAPI<br/>/health · /api/submit_survey<br/>раздача webapp"]
    end

    DB[("PostgreSQL 15<br/>users · events · registrations<br/>donations · surveys · waivers")]
    RD[("Redis 7<br/>состояния диалогов")]
    SCH["APScheduler<br/>7 / 3 / 2 дня, сутки, 2 часа"]
    NG["ngrok<br/>публичный HTTPS"]

    D --> MW
    V --> MW
    A --> MW
    MW --> RT
    RT --> FSM
    FSM --> RD
    RT --> UT
    RT --> DB
    UT --> DB
    SCH --> DB
    SCH --> D
    WA --> NG
    NG --> API
    API --> DB
    API --> D
```

## Правила и данные

| Сущность | Роль |
| --- | --- |
| `users` | донор / волонтёр / админ / главный админ, вуз, факультет, группа, ДКМ |
| `events` | День Донора: дата и время, адрес и геоточка, тип донации, лимит, центр крови, флаг регистрации |
| `event_registrations` | запись донора на мероприятие + флаги отправленных напоминаний |
| `donations` | факт донации, дата, центр, объём: из него считается дата следующей сдачи |
| `surveys` | ответы анкеты и вердикт (ok / temp_waiver / отказ) |
| `medical_waivers` | медотвод: дата окончания, причина, кто оформил (бот или админ) |
| `info_texts` | редактируемые информационные разделы бота |

## Ключевые инварианты

1. **Запись** возможна только если мероприятие активно, у него открыта регистрация, не превышен лимит и у донора нет действующего медотвода.
2. **Медотвод** создаётся только по ответам анкеты (`surveys`) или вручную администратором; все проверки читают `medical_waivers`.
3. **Напоминание** отправляется ровно один раз на мероприятие и донора — флаг хранится в `event_registrations`.
4. **QR-код** содержит подпись `sha256(json + QR_SECRET_KEY)` и валиден только вместе с регистрацией на конкретное мероприятие.
5. **Web App** принимает данные только при валидной подписи `initData` (HMAC-SHA256, ключ `WebAppData` + `BOT_TOKEN`).
