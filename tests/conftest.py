import datetime
import os

# Must run before any project module reads the settings.
# Environment variables take priority over .env, so a local .env is never used in tests.
os.environ["BOT_TOKEN"] = "123456:TEST-TOKEN"
os.environ["ADMINS"] = "111,222"
os.environ["REDIS_URL"] = ""

import pytest  # noqa: E402
from aiogram import Bot, Dispatcher  # noqa: E402
from aiogram.client.session.base import BaseSession  # noqa: E402
from aiogram.methods import SendMessage, TelegramMethod  # noqa: E402
from aiogram.types import Chat, Message, Update, User  # noqa: E402


class RecordingSession(BaseSession):
    """Fake Telegram session: records sent messages instead of calling the API."""

    def __init__(self) -> None:
        super().__init__()
        self.sent: list[SendMessage] = []

    async def make_request(self, bot: Bot, method: TelegramMethod, timeout: int | None = None):
        if isinstance(method, SendMessage):
            self.sent.append(method)
            return Message(
                message_id=len(self.sent),
                date=datetime.datetime.now(),
                chat=Chat(id=int(method.chat_id), type="private"),
                text=method.text,
            )
        return True

    async def close(self) -> None:
        pass

    async def stream_content(self, *args, **kwargs):
        yield b""


def make_update(update_id: int, text: str, user_id: int = 42) -> Update:
    entities = None
    if text.startswith("/"):
        entities = [{"type": "bot_command", "offset": 0, "length": len(text.split()[0])}]
    return Update(
        update_id=update_id,
        message=Message(
            message_id=update_id,
            date=datetime.datetime.now(),
            chat=Chat(id=user_id, type="private"),
            from_user=User(id=user_id, is_bot=False, first_name="Test", last_name="User"),
            text=text,
            entities=entities,
        ),
    )


@pytest.fixture
def make_upd():
    return make_update


@pytest.fixture
def bot() -> Bot:
    return Bot("123456:TEST-TOKEN", session=RecordingSession())


@pytest.fixture(scope="session")
def dispatcher() -> Dispatcher:
    # A router can be attached only once, so the wired dispatcher is shared by all tests.
    from app import setup_dispatcher

    dp = Dispatcher()
    setup_dispatcher(dp)
    return dp
