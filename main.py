import logging
import sys
import os
from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
from bot.config import TOKEN, WEBHOOK_URL, WEBHOOK_PATH, WEBHOOK_SECRET
from bot.database import db
from bot.handlers import register_handlers


async def on_startup(dispatcher: Dispatcher, bot: Bot):
    await db.init()
    await bot.delete_webhook(drop_pending_updates=True)
    await bot.set_webhook(f"{WEBHOOK_URL}{WEBHOOK_PATH}", secret_token=WEBHOOK_SECRET)


def main() -> None:

    bot = Bot(
        token=TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )

    dp = Dispatcher()
    register_handlers(dp)
    dp.startup.register(on_startup)

    app = web.Application()

    webhook_handler = SimpleRequestHandler(
        dispatcher=dp,
        bot=bot,
        secret_token=WEBHOOK_SECRET,
    )
    webhook_handler.register(app, path=WEBHOOK_PATH)

    setup_application(app, dp, bot=bot)

    host = "0.0.0.0"
    port = int(os.getenv("PORT", 8000))

    web.run_app(app, host=host, port=port)


if __name__ == "__main__":
    main()