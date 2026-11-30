from aiogram import F, Router, types
from aiogram.filters import StateFilter

router = Router(name="echo")


# Echo bot
@router.message(StateFilter(None), F.text)
async def bot_echo(message: types.Message):
    await message.answer(message.text)
