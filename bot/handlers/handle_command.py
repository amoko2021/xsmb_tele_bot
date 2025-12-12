from aiogram.types import Message, LabeledPrice
from aiogram import F, Router
from bot.keyboards import get_start_keyboard, get_results_keyboard
from bot.database import db
from bot.config import CHANNEL_ID, WELCOME_BONUS, INVITE_BONUS
from bot.utils import get_results_v2, get_results_json

from aiogram.filters import CommandObject


async def handle_start(message: Message):

    invite_id = message.text.split()[1] if len(message.text.split()) > 1 else message.from_user.id
    print(f"Invite ID: {int(invite_id)}")
    
    await message.answer(
        "Tham gia channel để nhận các thông tin và event nhé.",
        reply_markup=get_start_keyboard(id=str(invite_id)),
    )

async def handle_xsmb_hom_nay(message: Message):
    loading = await message.answer(text="Đang lấy kết quả...")

    results = await get_results_v2()

    try:
        await loading.edit_text(text=results, parse_mode="HTML")
    except Exception:
        # If editing fails (permissions or other), send as a new message
        await message.answer(text=results, parse_mode="HTML")

async def handle_xsmb(message: Message):
    loading = await message.answer(text="Đang lấy kết quả...")

    results = await get_results_json()

    try:
        await loading.edit_text(text="Kết quả XSMB hôm nay", parse_mode="HTML", reply_markup=get_results_keyboard(results))
    except Exception:
        # If editing fails (permissions or other), send as a new message
        await message.answer(text=results, parse_mode="HTML")



