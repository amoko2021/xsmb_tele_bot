---
trigger: model_decision
description: "When modifying bot/database.py, SQL queries, table schemas, indexes, or timestamp/balance logic."
---

# Database Rules

## Current Implementation
- **Driver & Pool (`bot/database.py`):** Uses `asyncpg.create_pool(dsn=self.DATABASE_URL, ssl="require", timeout=10)`. Converts `postgres://` prefix to `postgresql://` and strips whitespace.
- **Tables Created in `create_tables()`:**
  - `users (user_id BIGINT PRIMARY KEY, balance FLOAT DEFAULT 0, wallet TEXT DEFAULT '', join_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, language TEXT DEFAULT 'vi')`
  - `invites (id SERIAL PRIMARY KEY, invited_user_id BIGINT UNIQUE NOT NULL, inviter_user_id BIGINT NOT NULL, rewarded BOOLEAN DEFAULT FALSE, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)`
  - `verify (user_id BIGINT PRIMARY KEY, verified BOOLEAN DEFAULT FALSE, pending_token TEXT)`
  - `minigame (id SERIAL PRIMARY KEY, user_id BIGINT NOT NULL, guess_number CHAR(2) NOT NULL, time_guess TIMESTAMP NOT NULL)` with `UNIQUE INDEX unique_guess_per_day ON minigame (user_id, DATE(time_guess + INTERVAL '7 hours'))`
  - `xsmb_result (result_date DATE PRIMARY KEY, win_number TEXT NOT NULL, created_at TIMESTAMPTZ DEFAULT NOW())`
  - `user_activity (user_id BIGINT, active_date DATE, PRIMARY KEY (user_id, active_date))`
  - `withdraw_requests (id SERIAL PRIMARY KEY, user_id BIGINT NOT NULL, amount NUMERIC(15,2) NOT NULL, status VARCHAR(20) DEFAULT 'pending', created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, updated_at TIMESTAMP)`

## Must Be Preserved
- Keep `ssl="require"` for Railway PostgreSQL compatibility.
- Keep `create_tables()` idempotent (`CREATE TABLE IF NOT EXISTS`, `CREATE UNIQUE INDEX IF NOT EXISTS`, `ALTER TABLE ... ADD COLUMN IF NOT EXISTS`).
- Keep `unique_guess_per_day` using an `IMMUTABLE` expression: `DATE(time_guess + INTERVAL '7 hours')` on `TIMESTAMP` (without time zone).
- Keep withdrawal balance deduction + request insertion inside `async with conn.transaction():` with `WHERE user_id = $2 AND balance >= $1` and `result.endswith("1")` checks.

## Patterns to Follow
- Pass naive UTC `datetime` (`datetime.now(timezone.utc).replace(tzinfo=None)`) for `TIMESTAMP` (without time zone) columns like `minigame.time_guess`.
- Use `(NOW() AT TIME ZONE 'Asia/Ho_Chi_Minh')::date` when comparing against Vietnam calendar dates (`user_activity.active_date`, `get_today_guess`, `get_today_guess_users_count`).
- Use `ON CONFLICT (...) DO NOTHING` for idempotent inserts (`add_user`, `create_user_if_not_exists`, `mark_user_active_today`, `add_invite_if_not_exists`).

## Mistakes to Avoid
- Never use `AT TIME ZONE 'Asia/Ho_Chi_Minh'` or `DATE(timestamptz)` inside a PostgreSQL `CREATE INDEX` expression; PostgreSQL rejects `STABLE` functions with `InvalidObjectDefinitionError`.
- Never pass timezone-aware Python `datetime` objects into `asyncpg` parameters for `TIMESTAMP` (without time zone) columns.
- Never deduct user balance outside an explicit database transaction or without checking `balance >= $1` in the `UPDATE` statement.
