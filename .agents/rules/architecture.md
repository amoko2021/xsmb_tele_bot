---
trigger: model_decision
description: "When modifying bot startup, webhook configuration, handler registration, FSM states, or user/admin command flows."
---

# Architecture & Handler Rules

## Current Implementation
- **Startup (`main.py`):** `on_startup` initializes `db.init()`, drops pending updates, and registers the Telegram webhook at `{WEBHOOK_URL}{WEBHOOK_PATH}` with `WEBHOOK_SECRET`. `Dispatcher()` uses default in-memory `FSMContext` storage.
- **Routing (`bot/handlers/__init__.py`):** All handlers are registered in `register_handlers(router: Router)`. Handlers in `handle_command.py`, `handle_command_admin.py`, `handle_text.py`, `handle_callback.py`, and `handle_callback_admin.py` do not use `@router.*` decorators.
- **Reply Keyboard Matching:** `handle_text.py` handlers match exact Vietnamese button labels (`"🎯 Xổ số hôm nay"`, `"Tài khoản"`, `"🎁Dự đoán XSMB"`, `"Mời bạn bè nhận thưởng"`, `"⚙️ Cài đặt"`).
- **WebApp Delegation:** `handle_start` (when verified), `handle_text_guess_number`, and `withdraw_money` send `get_webapp_keyboard(...)` pointing to `https://tele-web-app-production-81db.up.railway.app`.

## Must Be Preserved
- Keep `F.chat.type == ChatType.PRIVATE` on private user and admin flows so group messages do not trigger account/FSM handlers.
- Always call `await callback.answer()` in `CallbackQuery` handlers to clear Telegram's loading spinner.
- Always `await state.clear()` at the end (or cancellation) of multi-step FSM flows.

## Patterns to Follow
- Add new FSM `StatesGroup` classes as individual files under `bot/states/` and import them into `bot/handlers/__init__.py` and the corresponding handler module.
- Register new handlers in `register_handlers(router)` in `bot/handlers/__init__.py`.
- For bulk Telegram sends, follow the batching pattern (`BATCH_SIZE = 30`, `await asyncio.sleep(1)`) and use `_send_message` / `_send_channel_join_message` from `bot/utils.py` to swallow `TelegramForbiddenError` / `TelegramBadRequest`.

## Mistakes to Avoid
- Do not change reply keyboard text in `bot/keyboards.py` without updating the matching `F.text == "..."` filters in `bot/handlers/__init__.py`.
- Do not add blocking synchronous I/O (like `requests.get` in `get_results_v2`) inside async handlers; use `aiohttp.ClientSession` as in `get_xsmb_data`.
- Do not assume FSM state persists across Railway restarts (`MemoryStorage` is used).
