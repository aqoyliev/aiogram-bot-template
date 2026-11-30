from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.base import BaseStorage
from aiogram.fsm.storage.memory import MemoryStorage

from data import config


def build_storage() -> BaseStorage:
    """Use Redis for FSM when REDIS_URL is set, otherwise keep states in memory."""
    if config.REDIS_URL:
        from aiogram.fsm.storage.redis import RedisStorage

        return RedisStorage.from_url(config.REDIS_URL)
    return MemoryStorage()


bot = Bot(
    token=config.BOT_TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML),
)
storage = build_storage()
dp = Dispatcher(storage=storage)
