---
trigger: model_decision
description: "When modifying authentication, captcha verification, admin checks, webhook security, or environment configuration."
---

# Security & Access Control Rules

## Current Implementation
- **Webhook Verification (`main.py`):** `SimpleRequestHandler` validates incoming Telegram webhook requests using `secret_token=WEBHOOK_SECRET`.
- **Admin Authorization:** `ADMIN_ID` (integer from `os.getenv("ADMIN_ID", 0)`) is checked via `if user_id != ADMIN_ID:` in `handle_command_admin.py`, `handle_callback_admin.py`, and `receive_decline_reason` in `handle_callback.py`.
- **User Verification (`/start`):** Generates a random token with `secrets.token_hex(16)`, stores it in `verify.pending_token`, and directs unverified users to `{CAPCHA_VERIFY_URL}/verify?uid={user_id}&token={token}&invite_id={invite_id}`.
- **Admin Dashboard Link (`bot/keyboards.py`):** Reads `ADMIN_DASHBOARD_URL` from environment, with a hardcoded fallback URL containing a query token.

## Must Be Preserved
- Keep `secret_token=WEBHOOK_SECRET` on both `bot.set_webhook(...)` and `SimpleRequestHandler(...)`.
- Keep `secrets.token_hex(16)` (cryptographically secure randomness) for verification tokens.
- Keep `user_id != ADMIN_ID` guards on all admin commands, callbacks, and FSM state handlers.

## Patterns to Follow
- Read all secrets and environment-specific URLs from environment variables (`bot/config.py` / `os.getenv`), never hardcode new credentials or tokens in source files.
- Note that `admin_withdraw_confirm`, `admin_withdraw_decline`, and `admin_withdraw_decline_privacy` in `handle_callback.py` currently do not check `callback.from_user.id == ADMIN_ID` before running (only `receive_decline_reason` does); if touching admin withdrawal callbacks, ensure `ADMIN_ID` is enforced.

## Mistakes to Avoid
- Never inspect, print, or copy values from `.env` into code, logs, or documentation.
- Never add new hardcoded fallback tokens/URLs like the existing `ADMIN_DASHBOARD_URL` fallback in `bot/keyboards.py`.
