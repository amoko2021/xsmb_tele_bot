---
trigger: model_decision
description: "When editing locales.json, bot/localization.py, bot/keyboards.py, or user-facing bot messages."
---

# Localization & UI Rules

## Current Implementation
- **Localization (`bot/localization.py` & `locales.json`):** Supports `"vi"` (default) and `"en"` via dot-separated keys (`messages.*`, `buttons.*`) with `{variable}` formatting.
- **Helpers:**
  - `_(key, language=None, **kwargs)` — synchronous lookup using default `"vi"` unless `language` is passed.
  - `await _user(user_id, key, **kwargs)` — async lookup intended to read `users.language` from `db`.
- **Keyboards (`bot/keyboards.py`):** Most button labels are currently hardcoded in Vietnamese (e.g., `get_reply_keyboard`, `get_guess_number_keyboard`, `get_amount_withdraw_keyboard`, `get_admin_manager_keyboard`), even though `locales.json` defines `buttons.*` keys.
- **Formatting:** `Bot` uses `ParseMode.HTML` by default (`main.py`).

## Must Be Preserved
- Keep `locales.json` valid UTF-8 JSON with matching key paths across `"vi"` and `"en"`.
- Keep `callback_data` prefixes consistent with `bot/handlers/__init__.py` (`check_channel:`, `guess_page_`, `guess_pick_`, `withdraw_pick_`, `admin_withdraw_confirm_to_`, `admin_withdraw_decline_`, `admin_withdraw_decline_privacy_`, `lang_`).

## Patterns to Follow
- Use HTML tags (`<b>`, `<code>`, `<pre>`) rather than Markdown in messages unless explicitly overriding `parse_mode`. Note: a few strings in `locales.json` contain `**{number}**`—avoid introducing new Markdown syntax when `ParseMode.HTML` is active.
- Ensure `get_user_data(user_id)` is `await`ed if modifying or calling `get_text_for_user` / `_user` (currently `bot/localization.py:76` omits `await`, which is a known defect).

## Mistakes to Avoid
- Do not pass function references instead of markup objects (e.g., `reply_markup=get_reply_keyboard()` vs `get_reply_keyboard`).
- Do not change `locales.json` placeholder names without updating the callers in `bot/handlers/`.
