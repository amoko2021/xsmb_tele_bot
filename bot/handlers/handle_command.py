from aiogram.types import Message, LabeledPrice
from aiogram import F, Router
from bot.keyboards import (
    get_start_keyboard,
    get_results_keyboard,
    get_capcha_keyboard,
    get_reply_keyboard,
)
from bot.database import db
from bot.config import CHANNEL_ID, WELCOME_BONUS, INVITE_BONUS, CAPCHA_VERIFY_URL, BOT_LINK
from bot.utils import get_results_v2, get_results_json
import secrets

from aiogram.filters import CommandObject


async def handle_start(message: Message):
    invite_id = (
        message.text.split()[1]
        if len(message.text.split()) > 1
        else message.from_user.id
    )
    # print(f"Invite ID: {int(invite_id)}")

    # if await db.check_user_exist(message.from_user.id):
    #     return await message.answer(
    #         "✅ Update bot...", reply_markup=get_reply_keyboard()
    #     )

    # await message.answer(
    #     "Tham gia channel để nhận các thông tin và event nhé.",
    #     reply_markup=get_start_keyboard(id=str(invite_id)),
    # )

    user_id = message.from_user.id
    await db.mark_user_active_today(user_id)
    await db.create_user_if_not_exists(user_id)
    await db.add_user(user_id)
    # Nếu đã verify rồi → bỏ qua
    if await db.is_verified(user_id):
        return await message.answer(
            "✅ Update bot...", reply_markup=get_reply_keyboard()
        )

    token = secrets.token_hex(16)
    await db.set_pending_token(user_id, token)

    url = f"{CAPCHA_VERIFY_URL}/verify?uid={user_id}&token={token}&invite_id={invite_id}"
    await message.answer(
        f"🔐 Bạn cần xác thực để sử dụng bot.", reply_markup=get_capcha_keyboard(url)
    )


async def handle_xsmb_hom_nay(message: Message):
    await db.mark_user_active_today(message.from_user.id)

    loading = await message.answer(text="Đang lấy kết quả...")

    results = await get_results_v2()

    try:
        await loading.edit_text(text=results, parse_mode="HTML")
    except Exception:
        # If editing fails (permissions or other), send as a new message
        await message.answer(text=results, parse_mode="HTML")


async def handle_xsmb(message: Message):
    await db.mark_user_active_today(message.from_user.id)

    loading = await message.answer(text="Đang lấy kết quả...")

    results = await get_results_json()

    try:
        await loading.edit_text(
            text="Kết quả XSMB hôm nay",
            parse_mode="HTML",
            reply_markup=get_results_keyboard(results),
        )
    except Exception:
        # If editing fails (permissions or other), send as a new message
        await message.answer(text=results, parse_mode="HTML")


async def handle_test(message: Message):
    user_id = message.from_user.id
    await db.create_user_if_not_exists(user_id)
    # Nếu đã verify rồi → bỏ qua
    if await db.is_verified(user_id):
        return await message.answer("Bạn đã xác thực rồi!")

    token = secrets.token_hex(16)
    await db.set_pending_token(user_id, token)

    url = f"{CAPCHA_VERIFY_URL}/verify?uid={user_id}&token={token}"
    await message.answer(
        f"🔐 Bạn cần xác thực để sử dụng bot.", reply_markup=get_capcha_keyboard(url)
    )

async def handle_invite(message: Message):
    await db.mark_user_active_today(message.from_user.id)

    user_id = message.from_user.id
    await message.answer(
    f"🤝 <b>Mời bạn bè tham gia bot để cả hai cùng nhận thưởng!</b>\n"
    f"➡️ Link mời của bạn : <code>{BOT_LINK}?start={user_id}</code>\n",
    parse_mode="HTML"
    )   
    
