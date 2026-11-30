import asyncio

from aiogram.fsm.storage.base import StorageKey
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.storage.redis import RedisStorage

import loader
from data import config
from data.config import Settings


def test_admins_are_parsed_as_ints():
    assert config.ADMINS == [111, 222]
    settings = Settings(_env_file=None, bot_token="1:x", admins=" 5 , 6,")
    assert settings.admins == [5, 6]


def test_memory_storage_by_default():
    assert config.REDIS_URL is None
    assert isinstance(loader.build_storage(), MemoryStorage)


def test_redis_storage_when_url_set(monkeypatch):
    monkeypatch.setattr(config, "REDIS_URL", "redis://localhost:6379/0")
    assert isinstance(loader.build_storage(), RedisStorage)


def test_redis_storage_roundtrip():
    from fakeredis import FakeAsyncRedis

    storage = RedisStorage(redis=FakeAsyncRedis())
    key = StorageKey(bot_id=1, chat_id=42, user_id=42)

    async def run():
        await storage.set_state(key, "Form:name")
        await storage.set_data(key, {"name": "Ali"})
        return await storage.get_state(key), await storage.get_data(key)

    assert asyncio.run(run()) == ("Form:name", {"name": "Ali"})
