from aiogram import Router

from . import echo, help, start

router = Router(name="users")
router.include_routers(
    help.router,
    start.router,
    echo.router,  # last: catches every text message
)
