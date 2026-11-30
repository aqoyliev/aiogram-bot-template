from aiogram import Router, types
from aiogram.filters import Command

router = Router(name="help")


@router.message(Command("help"))
async def bot_help(message: types.Message):
    text = ("Commands: ", "/start - Start the bot", "/help - Help")

    await message.answer("\n".join(text))
