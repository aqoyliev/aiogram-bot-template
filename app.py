import asyncio

from aiogram import Bot, Dispatcher

import filters  # noqa: F401
import handlers
import utils.misc.logging  # noqa: F401  (configures logging)
from loader import bot, dp
from middlewares import ThrottlingMiddleware
from utils.notify_admins import on_startup_notify
from utils.set_bot_commands import set_default_commands


async def on_startup(bot: Bot) -> None:
    # Default commands (/start and /help)
    await set_default_commands(bot)

    # Notify admins that the bot has started
    await on_startup_notify(bot)


def setup_dispatcher(dispatcher: Dispatcher) -> None:
    # Inner middleware: runs only for matched handlers, so @flags.rate_limit works
    dispatcher.message.middleware(ThrottlingMiddleware())
    dispatcher.include_router(handlers.router)
    dispatcher.startup.register(on_startup)


async def main() -> None:
    setup_dispatcher(dp)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
