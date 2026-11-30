import time
from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware
from aiogram.dispatcher.flags import get_flag
from aiogram.types import Message

DEFAULT_RATE_LIMIT = 0.5  # seconds between messages from the same user


class ThrottlingMiddleware(BaseMiddleware):
    """
    Simple in-memory anti-flood middleware.

    Register it as an *inner* message middleware so handler flags are available:
        dp.message.middleware(ThrottlingMiddleware())

    Per-handler limits are set with aiogram flags:
        from aiogram import flags

        @router.message(Command("report"))
        @flags.rate_limit(5)                  # 5 seconds for this handler
        @flags.throttling_key("report")       # optional custom key
        async def report(message: Message): ...
    """

    def __init__(self, limit: float = DEFAULT_RATE_LIMIT):
        self.rate_limit = limit
        self._last_seen: dict[tuple[int, str], float] = {}
        self._warned: dict[tuple[int, str], int] = {}

    async def __call__(
        self,
        handler: Callable[[Message, dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: dict[str, Any],
    ) -> Any:
        user = event.from_user
        if user is None:
            return await handler(event, data)

        limit = get_flag(data, "rate_limit", default=self.rate_limit)
        handler_obj = data.get("handler")
        default_key = handler_obj.callback.__qualname__ if handler_obj else "default"
        key = (user.id, get_flag(data, "throttling_key", default=default_key))

        now = time.monotonic()
        last = self._last_seen.get(key)
        self._last_seen[key] = now

        if last is not None and now - last < limit:
            count = self._warned.get(key, 0) + 1
            self._warned[key] = count
            if count <= 2:
                await event.reply("Too many requests!")
            return None

        self._warned.pop(key, None)
        return await handler(event, data)
