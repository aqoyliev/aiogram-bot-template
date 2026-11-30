# aiogram-bot-template

A clean, batteries-included starter template for building Telegram bots with
[aiogram](https://docs.aiogram.dev/) 3.x. It gives you a sensible project
layout, throttling, an error handler, admin start-up notifications and bot
command registration out of the box, so you can focus on writing handlers.

> Use the green **"Use this template"** button on GitHub to spin up a new bot
> from this repository.

## Features

- 📁 Structured layout — handlers, keyboards, middlewares, states, filters and utils are pre-wired
- 🧩 aiogram 3 routers — every handler module has its own `Router`
- 🚦 Anti-flood throttling middleware with per-handler limits (`@flags.rate_limit`)
- 🛟 Centralized error handler for common Telegram API exceptions
- 🔔 Notifies admins when the bot starts
- 🧭 Registers default bot commands (`/start`, `/help`) automatically
- 🔐 Typed configuration from `.env` via `pydantic-settings`
- 🗄️ Optional Redis FSM storage — set `REDIS_URL` and states survive restarts
- ✅ Ruff lint/format, pytest smoke tests and GitHub Actions CI
- 🇬🇧 All code comments and bot messages are written in English

## Requirements

- **Python 3.12+** is recommended (tested on Python 3.14 with aiogram 3.34).
  Older Python 3.11.x patch releases can fail on import with
  `TypeError: unhashable type: 'FailFast'` — upgrade Python if you see it.

## Quick start

```bash
# 1. Clone (or use "Use this template" on GitHub)
git clone https://github.com/aqoyliev/aiogram-bot-template.git
cd aiogram-bot-template

# 2. Create and activate a virtual environment (Python 3.12+)
python3 -m venv .venv
source .venv/bin/activate          # Windows: .\.venv\Scripts\Activate.ps1

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure your bot
cp .env.example .env               # Windows: Copy-Item .env.example .env
#    then edit .env and set BOT_TOKEN and ADMINS

# 5. Run
python app.py
```

## Configuration

Copy `.env.example` to `.env` and fill in your values:

| Variable    | Required | Description                                                     |
|-------------|----------|-----------------------------------------------------------------|
| `BOT_TOKEN` | yes      | Token from [@BotFather](https://t.me/BotFather)                 |
| `ADMINS`    | no       | Comma-separated Telegram user IDs, parsed as `list[int]`        |
| `REDIS_URL` | no       | e.g. `redis://localhost:6379/0`. Empty → states kept in memory  |

Settings are validated on start-up (`data/config.py`), so a missing token or a
non-numeric admin ID fails immediately with a clear error. Real environment
variables override values from `.env`. Use them in code like this:

```python
from data.config import ADMINS, settings

if message.from_user.id in ADMINS:  # ADMINS holds ints
    ...
```

`.env` is gitignored, so your secrets are never committed.

## Development

```bash
pip install -r requirements-dev.txt
ruff check .          # lint
ruff format .         # format
pytest                # smoke tests (no real Telegram calls, no Redis needed)
```

GitHub Actions runs the same checks on every push and pull request
(Python 3.12, 3.13 and 3.14).

## Project structure

```
.
├── app.py                 # Entry point: routers, middleware, long polling
├── loader.py              # Bot, Dispatcher and FSM storage (memory / Redis)
├── tests/                 # pytest smoke tests with a fake Telegram session
├── data/
│   └── config.py          # Typed settings (pydantic-settings)
├── handlers/
│   ├── users/             # start, help, echo handlers
│   ├── groups/            # group chat handlers
│   ├── channels/          # channel post handlers
│   └── errors/            # global error handler (@router.error)
├── keyboards/
│   ├── default/           # reply keyboards
│   └── inline/            # inline keyboards
├── middlewares/           # throttling middleware (flag-aware)
├── states/                # FSM states
├── filters/               # custom filters
└── utils/
    ├── db_api/            # database helpers
    ├── misc/              # logging setup
    ├── notify_admins.py   # start-up notification
    └── set_bot_commands.py
```

## Adding a handler

Each handler module defines its own router and is included in its package's
`__init__.py`:

```python
# handlers/users/ping.py
from aiogram import Router, flags, types
from aiogram.filters import Command

router = Router(name="ping")


@router.message(Command("ping"))
@flags.rate_limit(3)  # optional: at most once every 3 seconds per user
async def ping(message: types.Message):
    await message.answer("pong")
```

Then add `ping.router` to `router.include_routers(...)` in
`handlers/users/__init__.py`, **before** `echo.router` — the echo handler
catches every text message, so it must stay last.

## Migrating from the aiogram 2.x version

| aiogram 2.x | aiogram 3.x (this template) |
|---|---|
| `@dp.message_handler(CommandStart())` | `@router.message(CommandStart())` |
| `@dp.message_handler(state=None)` | `@router.message(StateFilter(None), F.text)` |
| `@dp.errors_handler()` | `@router.error()` with `ErrorEvent` |
| `Bot(..., parse_mode=types.ParseMode.HTML)` | `Bot(..., default=DefaultBotProperties(parse_mode=ParseMode.HTML))` |
| `executor.start_polling(dp, on_startup=...)` | `dp.startup.register(...)` + `await dp.start_polling(bot)` |
| `@rate_limit(5, key="x")` | `@flags.rate_limit(5)` + `@flags.throttling_key("x")` |
| `environs`: `env.list("ADMINS")` (strings) | `pydantic-settings`: `ADMINS` is `list[int]` |

## License

[MIT](LICENSE) — based on
[anvarnarz/aiogram-bot-template](https://github.com/anvarnarz/aiogram-bot-template).
