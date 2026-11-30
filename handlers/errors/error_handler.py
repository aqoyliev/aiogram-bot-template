import logging

from aiogram import Router
from aiogram.exceptions import (
    TelegramAPIError,
    TelegramBadRequest,
    TelegramForbiddenError,
    TelegramRetryAfter,
    TelegramUnauthorizedError,
)
from aiogram.types import ErrorEvent

router = Router(name="errors")


@router.error()
async def errors_handler(event: ErrorEvent):
    """
    Exceptions handler. Catches all exceptions raised inside handlers.
    :param event: holds the update and the exception
    :return: stdout logging
    """
    update, exception = event.update, event.exception

    if isinstance(exception, TelegramUnauthorizedError):
        logging.exception(f"Unauthorized (bad bot token): {exception}")
        return True

    if isinstance(exception, TelegramForbiddenError):
        # The bot was blocked by the user or kicked from the chat
        logging.exception(f"Forbidden: {exception}")
        return True

    if isinstance(exception, TelegramRetryAfter):
        logging.exception(f"RetryAfter: {exception} \nUpdate: {update}")
        return True

    if isinstance(exception, TelegramBadRequest):
        # Message is not modified, message to delete not found,
        # can't parse entities, message text is empty, etc.
        logging.exception(f"BadRequest: {exception} \nUpdate: {update}")
        return True

    if isinstance(exception, TelegramAPIError):
        logging.exception(f"TelegramAPIError: {exception} \nUpdate: {update}")
        return True

    logging.exception(f"Update: {update} \n{exception}")
