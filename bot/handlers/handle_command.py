from aiogram.types import Message, LabeledPrice
from aiogram import F, Router
from bot.keyboards import get_start_keyboard, get_tower_keyboard, get_invoice_payment_keyboard
from bot.database import db
from bot.config import CHANNEL_ID, WELCOME_BONUS, INVITE_BONUS
from aiogram.utils.deep_linking import create_start_link, decode_payload
from aiogram.filters import CommandObject


async def handle_start(message: Message):

    invite_id = message.text.split()[1] if len(message.text.split()) > 1 else message.from_user.id
    print(f"Invite ID: {int(invite_id)}")
    
    await message.answer(
        f"Tham gia channel để nhận các thông tin và event nhé <3",
        reply_markup=get_start_keyboard(id=str(invite_id)),
    )

async def handle_xsmb_hom_nay(message: Message):
    await message.answer(
        "Kết quả XSMB hôm nay là: ...",
    )

