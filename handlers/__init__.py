from aiogram import Router

from . import channels, errors, groups, users

router = Router(name="handlers")
# Order matters: the echo handler in `users` is a catch-all, so it goes last.
router.include_routers(
    errors.router,
    groups.router,
    channels.router,
    users.router,
)
