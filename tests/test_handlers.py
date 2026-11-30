import asyncio

from aiogram import Dispatcher, Router, flags, types
from aiogram.filters import Command

from middlewares import ThrottlingMiddleware


def sent_texts(bot) -> list[str]:
    return [m.text for m in bot.session.sent]


def test_start_help_echo(dispatcher, bot, make_upd):
    async def run():
        await dispatcher.feed_update(bot, make_upd(1, "/start", user_id=1001))
        await dispatcher.feed_update(bot, make_upd(2, "/help", user_id=1001))
        await dispatcher.feed_update(bot, make_upd(3, "hello there", user_id=1001))

    asyncio.run(run())
    texts = sent_texts(bot)
    assert texts[0] == "Hello, Test User!"
    assert "/start" in texts[1] and "/help" in texts[1]
    assert texts[2] == "hello there"


def test_throttling_blocks_fast_repeats(dispatcher, bot, make_upd):
    async def run():
        for i in range(4):
            await dispatcher.feed_update(bot, make_upd(10 + i, "/start", user_id=2002))

    asyncio.run(run())
    # 1 answer, then at most 2 warnings, then silence
    assert sent_texts(bot) == ["Hello, Test User!", "Too many requests!", "Too many requests!"]


def test_rate_limit_flag(bot, make_upd):
    router = Router()

    @router.message(Command("slow"))
    @flags.rate_limit(60)
    async def slow(message: types.Message):
        await message.answer("ok")

    dp = Dispatcher()
    dp.message.middleware(ThrottlingMiddleware(limit=0))
    dp.include_router(router)

    async def run():
        await dp.feed_update(bot, make_upd(20, "/slow", user_id=3003))
        await asyncio.sleep(0.05)  # longer than the default limit (0), shorter than the flag
        await dp.feed_update(bot, make_upd(21, "/slow", user_id=3003))

    asyncio.run(run())
    assert sent_texts(bot) == ["ok", "Too many requests!"]
