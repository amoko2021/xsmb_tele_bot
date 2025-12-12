from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from .handle_command import handle_start, handle_xsmb_hom_nay, handle_xsmb
from .handle_callback import check_channel

def register_handlers(router: Router):
    #Handle command
    router.message.register(handle_start, CommandStart())
    router.message.register(handle_xsmb_hom_nay, Command("xsmb_hom_nay"))
    router.message.register(handle_xsmb, Command("xsmb"))

    #Handle callback
    router.callback_query.register(check_channel, F.data.startswith("check_channel:"))