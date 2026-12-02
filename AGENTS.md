# Project Context

## 1. Project Overview
`xsmb_tele_bot` is a Telegram bot for Vietnamese Northern Lottery (XSMB) services, daily number-guessing minigames, referral/invite tracking, user balance/wallet management, withdrawal requests, and admin management. It runs as an `aiohttp` webhook server backed by `aiogram` and PostgreSQL (`asyncpg`), and delegates some user flows (guessing, withdrawals, captcha verification) to external web services/Telegram WebApps.

## 2. Tech Stack
- **Language:** Python (3.13 observed in stack traces; `README.md` lists 3.8+, `zoneinfo` requires 3.9+)
- **Bot Framework:** `aiogram` (v3 style: `Router`, `Dispatcher`, `DefaultBotProperties`, `SimpleRequestHandler`, FSM `StatesGroup`)
- **Web Server / HTTP:** `aiohttp` (webhook server + `aiohttp.ClientSession` for async HTTP), `requests` (used in `get_results_v2`)
- **Database:** PostgreSQL via `asyncpg` (`asyncpg.create_pool` with `ssl="require"`)
- **Configuration:** `python-dotenv` (`load_dotenv()`) + `os.getenv`
- **Deployment Target:** Railway (uses `RAILWAY_PUBLIC_DOMAIN`, `PORT`, `DATABASE_URL` `postgres://` → `postgresql://` rewrite)

## 3. Project Structure
```text
xsmb_tele_bot/
├── main.py                     # Webhook server & aiogram Dispatcher startup
├── requirements.txt            # Python dependencies (unpinned)
├── locales.json                # Localization strings ("vi", "en")
├── localization_example.py     # Developer example for localization usage
├── README.md                   # Setup & Railway deployment docs
├── .env                        # Local environment variables (do not read/commit)
└── bot/
    ├── config.py               # Environment variable loading & constants
    ├── database.py             # Database class, schema creation, and SQL methods
    ├── keyboards.py            # Inline & Reply keyboard builders
    ├── localization.py         # Localization loader and _ / _user helpers
    ├── logger.py               # Logging setup (get_logger)
    ├── utils.py                # XSMB API fetch, time cutoff, wallet & callback helpers
    ├── handlers/
    │   ├── __init__.py         # Central register_handlers(router) wiring
    │   ├── handle_command.py   # /start, /xsmb, /invite (+ unused handle_test)
    │   ├── handle_command_admin.py # /admin command
    │   ├── handle_text.py      # Private-chat reply button & /dudoan handlers
    │   ├── handle_callback.py  # User & withdrawal callbacks + settings/language
    │   └── handle_callback_admin.py # Admin panel callbacks & FSM flows
    └── states/                 # aiogram FSM StatesGroup definitions (10 files)
```

## 4. Architecture
The project uses a flat, modular handler-based architecture standard to `aiogram` v3:
- **Entry & Transport (`main.py`):** Creates `Bot` (HTML parse mode) and `Dispatcher`, registers all handlers via `register_handlers(dp)`, registers `on_startup`, and mounts `SimpleRequestHandler` on an `aiohttp.web.Application`.
- **Routing (`bot/handlers/__init__.py`):** Single `register_handlers(router: Router)` function binds commands, exact-match reply keyboard texts, callback prefixes/actions, and FSM state handlers.
- **Handlers (`bot/handlers/*.py`):** Directly orchestrate `aiogram` FSM state (`FSMContext`), call `db` methods (and occasionally `db.pool` directly, e.g., `confirm_withdraw`), and return `keyboards.py` markups. There is no separate service/repository/use-case layer.
- **Data Access (`bot/database.py`):** Single `Database` class instantiated as module-level singleton `db = Database()`. Uses raw parameterized SQL via `asyncpg`.

## 5. Important Modules
- `bot.config`: Loads `.env` and exports `TOKEN`, `WEBHOOK_PATH`, `WEBHOOK_URL`, `WEBHOOK_SECRET`, `BOT_LINK`, `CHANNEL_ID`, `WELCOME_BONUS`, `INVITE_BONUS`, `ADMIN_ID`, `CAPCHA_VERIFY_URL`, `REWARD_AMOUNT`.
- `bot.database`: Manages `asyncpg` pool, creates tables/indexes on startup (`create_tables`), and provides async CRUD/query methods.
- `bot.handlers`: Splits message/callback handling across user commands, text buttons, user/withdrawal callbacks, and admin callbacks.
- `bot.keyboards`: Builds all `InlineKeyboardMarkup` and `ReplyKeyboardMarkup` objects.
- `bot.localization`: Loads `locales.json` once at import time into global `locales = Localization()`.
- `bot.utils`: External XSMB result fetching (`RESULT_URL_V2`), cutoff check (`is_guess_time_over` at 18:00 `Asia/Ho_Chi_Minh`), wallet string validation, and safe Telegram send wrappers.

## 6. Important Files
- [main.py](file:///c:/Users/My/Desktop/xsmb%20bot/telebot_v2/xsmb_tele_bot/main.py) — App entry point, webhook setup, and startup hook.
- [bot/handlers/__init__.py](file:///c:/Users/My/Desktop/xsmb%20bot/telebot_v2/xsmb_tele_bot/bot/handlers/__init__.py) — Central router registration for all commands, callbacks, and FSM states.
- [bot/database.py](file:///c:/Users/My/Desktop/xsmb%20bot/telebot_v2/xsmb_tele_bot/bot/database.py) — PostgreSQL schema (`users`, `invites`, `verify`, `minigame`, `xsmb_result`, `user_activity`, `withdraw_requests`) and queries.
- [bot/handlers/handle_callback.py](file:///c:/Users/My/Desktop/xsmb%20bot/telebot_v2/xsmb_tele_bot/bot/handlers/handle_callback.py) — Channel checks, wallet updates, guessing callbacks, withdrawal flow, and language settings.
- [bot/handlers/handle_callback_admin.py](file:///c:/Users/My/Desktop/xsmb%20bot/telebot_v2/xsmb_tele_bot/bot/handlers/handle_callback_admin.py) — Admin stats, broadcasts, user lookup, balance addition, and Telegram Stars paid media (`send_paid_media`).
- [bot/keyboards.py](file:///c:/Users/My/Desktop/xsmb%20bot/telebot_v2/xsmb_tele_bot/bot/keyboards.py) — All bot keyboards and hardcoded WebApp/channel URLs.
- [locales.json](file:///c:/Users/My/Desktop/xsmb%20bot/telebot_v2/xsmb_tele_bot/locales.json) — `vi` and `en` message/button templates.

## 7. Data Flow
1. **Incoming Update:** Telegram POSTs to `{WEBHOOK_URL}{WEBHOOK_PATH}` (verified by `WEBHOOK_SECRET`) → `SimpleRequestHandler` → `Dispatcher` → matched handler in `bot/handlers/`.
2. **User Onboarding (`/start`):** `handle_start` parses optional invite payload (`{invite_id}_{campaign}...`), records invite/activity/user/verify rows in PostgreSQL, checks `db.is_verified(user_id)`. If verified, returns WebApp keyboard; otherwise generates a 16-byte hex `pending_token`, saves it in `verify`, and sends a link to `{CAPCHA_VERIFY_URL}/verify?uid=...&token=...&invite_id=...`.
3. **XSMB Results (`/xsmb` or `🎯 Xổ số hôm nay`):** Handler marks user active → `get_xsmb_data()` fetches JSON from `RESULT_URL_V2` via `aiohttp` → `get_results_keyboard(results)` renders prize numbers as inline buttons.
4. **Daily Guess:** `/dudoan` or `🎁Dự đoán XSMB` checks `is_verified`, `get_today_guess`, and `is_guess_time_over()` (`>= 18:00` VN time). Currently opens the external WebApp (`handle_text_guess_number`), while legacy inline number-picker callbacks (`change_page`, `pick_number`, `confirm_guess`) remain registered and insert into `minigame` with `UniqueViolationError` protection.
5. **Withdrawals:** `withdraw_money` currently redirects users to the external WebApp. Legacy `confirm_withdraw` runs an atomic `conn.transaction()` deducting `users.balance`, inserting into `withdraw_requests`, and notifying `ADMIN_ID` with confirm/decline inline buttons.

## 8. Coding Conventions
- **Async/Await:** All handlers, Telegram API calls, and database methods are `async def` using `asyncio` and `asyncpg`.
- **Handler Registration:** Handlers are plain module-level async functions (not router decorators) registered centrally in `bot/handlers/__init__.py`.
- **FSM States:** One `StatesGroup` class per file under `bot/states/`.
- **Logging:** `logger = get_logger(__name__)` from `bot.logger` (some older prints remain in `database.py` and `handle_callback_admin.py`).
- **Localization:** `_(key, **kwargs)` for default language (`vi`) or `await _user(user_id, key, **kwargs)` for per-user language.
- **HTML Parse Mode:** Set globally on `Bot` via `DefaultBotProperties(parse_mode=ParseMode.HTML)`.

## 9. Important Constraints
- **Database Startup:** `db.init()` runs in `on_startup` with `ssl="require"` and executes `CREATE TABLE IF NOT EXISTS` / `CREATE UNIQUE INDEX IF NOT EXISTS`. PostgreSQL index expressions must be `IMMUTABLE` (hence `DATE(time_guess + INTERVAL '7 hours')` on `TIMESTAMP` without time zone).
- **Private Chat Scope:** Most user/admin commands and text handlers are filtered with `F.chat.type == ChatType.PRIVATE` (except `/xsmb`).
- **Admin Authorization:** Admin handlers must check `user_id != ADMIN_ID` before performing privileged actions.
- **Rate Limiting:** Admin broadcasts (`receive_broadcast_message`, `callback_admin_send_channel_join_message`, `receive_amount_for_paid_content_all`) batch 30 users (`BATCH_SIZE = 30`) with `await asyncio.sleep(1)` between batches.
- **Wallet Format:** `validate_wallet_input` requires exactly 3 `-`-separated parts: `Name (alpha/spaces) - AccountNumber (digits) - Bank (alpha/spaces)`.

## 10. Build / Run / Test
- **Install dependencies:** `pip install -r requirements.txt`
- **Run locally:** `python main.py` (requires `.env` with valid Telegram token, public webhook domain, and SSL-enabled PostgreSQL `DATABASE_URL`)
- **Tests:** Not present in the repository (no `tests/` directory, no `pytest`/`unittest` files).
- **CI/CD:** Not present in the repository (no `.github/workflows/` or Railway config files beyond `README.md` instructions).

## 11. Current Implementation Status
- **Implemented:** Webhook server, PostgreSQL schema initialization, user/invite/verify/activity tracking, XSMB results lookup (`RESULT_URL_V2`), inline & WebApp guessing/withdrawal hooks, admin panel (stats, DM, broadcast, channel-join promo, user info, add balance, Telegram Stars paid photos), and `vi`/`en` localization system.
- **Partially Migrated / Transitioned:** Guessing (`handle_text_guess_number`) and withdrawals (`withdraw_money`) now prompt users to open an external Railway WebApp (`https://tele-web-app-production-81db.up.railway.app`), leaving the older inline-keyboard FSM flows (`GuessState`, `AmountState`, `pick_withdraw_amount`, `confirm_withdraw`) partially bypassed.

## 12. Known TODOs / Technical Debt
- **No explicit `TODO`/`FIXME` comments** exist in the codebase, but several issues are visible in the source:
  - `Localization.get_text_for_user` (`bot/localization.py:76`) calls `db.get_user_data(user_id)` **without `await`**, causing `user_data` to be an unawaited coroutine object and silently falling back to default language (`"vi"`).
  - `check_channel` (`bot/handlers/handle_callback.py:43`) passes `reply_markup=get_reply_keyboard` (function reference instead of `get_reply_keyboard()`).
  - `handle_callback.py:464-470` calls `edit_text` and then `edit_reply_markup` with the same markup, which can trigger a Telegram "message is not modified" error.
  - `receive_file_id_for_paid_content` (`bot/handlers/handle_callback_admin.py:335-337`) catches `ValueError`, whereas `message.photo[-1]` raises `TypeError`/`IndexError` if no photo is sent.
  - Hardcoded URLs (`https://tele-web-app-production-81db.up.railway.app`, `https://t.me/lamgiau_online`, `https://t.me/trathuongonline`, and default `ADMIN_DASHBOARD_URL` with `?token=ahihi123` in `bot/keyboards.py`).
  - `bot/config.py:18` runs `int(os.getenv("REWARD_AMOUNT"))` with no default, which raises `TypeError` if `REWARD_AMOUNT` is unset; `RESULT_URL_V2` and `ADMIN_DASHBOARD_URL` are read directly in `utils.py` / `keyboards.py` instead of `config.py`.
  - `get_results_v2` in `bot/utils.py` uses synchronous `requests.get` inside an `async def` and appears unused in favor of `get_xsmb_data`.

## 13. Important Architectural Decisions
- **Webhook-only execution:** `main.py` deletes any existing webhook (`drop_pending_updates=True`) and sets a new webhook on startup; there is no polling mode.
- **No ORM / Direct `asyncpg`:** All queries are raw SQL strings against `db.pool` with `$1, $2` placeholders.
- **In-memory FSM storage:** `Dispatcher()` is initialized with default `MemoryStorage`, so multi-step FSM state is lost on process restart.
- **External companion services:** Captcha verification (`CAPCHA_VERIFY_URL`), guessing/withdraw WebApp (`tele-web-app-production-81db.up.railway.app`), and admin web dashboard (`ADMIN_DASHBOARD_URL`) live outside this repository.

## 14. Rules for AI Agents
- Register all new handlers in `bot/handlers/__init__.py` inside `register_handlers(router)` rather than creating separate unattached routers.
- Keep `bot/database.py` compatible with existing `asyncpg` pool usage (`ssl="require"`) and PostgreSQL `IMMUTABLE` index requirements; treat `minigame.time_guess` as naive UTC `TIMESTAMP`.
- Never log, print, or commit `.env` values or tokens.
- Read specialized rules in `.agents/rules/` before modifying architecture, database queries, localization/keyboards, or security-sensitive flows.
