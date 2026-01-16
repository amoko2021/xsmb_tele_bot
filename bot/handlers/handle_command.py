from aiogram.types import Message, LabeledPrice
from aiogram import F, Router
from bot.keyboards import (
    get_start_keyboard,
    get_results_keyboard,
    get_capcha_keyboard,
    get_reply_keyboard,
    get_webapp_keyboard
)
from bot.database import db
from bot.config import CHANNEL_ID, WELCOME_BONUS, INVITE_BONUS, CAPCHA_VERIFY_URL, BOT_LINK
from bot.utils import get_xsmb_data
import secrets
from aiogram.filters import CommandObject
from bot.logger import get_logger
from bot.localization import _

logger = get_logger(__name__)


async def handle_start(message: Message):
    start_param = message.text.split()[1] if len(message.text.split()) > 1 else None
    
    if start_param:
        # Extract invite_id from format: 1402603938_{campaign_id}_{banner_id}...
        invite_id = start_param.split('_')[0]
    else:
        invite_id = message.from_user.id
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
    await db.add_invite_if_not_exists(user_id, int(invite_id))
    await db.mark_user_active_today(user_id)
    await db.create_user_if_not_exists(user_id)
    await db.add_user(user_id)
    # Nếu đã verify rồi → bỏ qua
    if await db.is_verified(user_id):
        logger.info(f"User {user_id} started the bot but is already verified.")
        return await message.answer(
            "Click vào nút bên dưới để tham gia dự đoán miễn phí", reply_markup=get_webapp_keyboard(url="https://tele-web-app-production-81db.up.railway.app", text="Mở")
        )

    token = secrets.token_hex(16)
    await db.set_pending_token(user_id, token)

    url = f"{CAPCHA_VERIFY_URL}/verify?uid={user_id}&token={token}&invite_id={invite_id}"
    await message.answer(
        _("messages.need_verification"), reply_markup=get_capcha_keyboard(url)
    )

    logger.info(f"New user {user_id} started the bot with invite ID {invite_id}.")


async def handle_xsmb(message: Message):
    await db.mark_user_active_today(message.from_user.id)

    loading = await message.answer(text=_("messages.loading_results"))

    results, date = await get_xsmb_data()

    try:
        await loading.edit_text(
            text=_("messages.xsmb_results", date=date),
            parse_mode="HTML",
            reply_markup=get_results_keyboard(results),
        )

        logger.info(f"Successfully fetched results for user {message.from_user.id}")
    except Exception:
        # If editing fails (permissions or other), send as a new message
        await message.answer(text=results, parse_mode="HTML")
        logger.error(f"Failed to send results to user {message.from_user.id}", exc_info=True)


async def handle_test(message: Message):
    user_id = message.from_user.id
    await db.create_user_if_not_exists(user_id)
    # Nếu đã verify rồi → bỏ qua
    if await db.is_verified(user_id):
        logger.info(f"User {user_id} attempted to verify but is already verified.")
        return await message.answer(_("messages.already_verified"))

    token = secrets.token_hex(16)
    await db.set_pending_token(user_id, token)

    url = f"{CAPCHA_VERIFY_URL}/verify?uid={user_id}&token={token}"
    await message.answer(
        _("messages.need_verification"), reply_markup=get_capcha_keyboard(url)
    )
    logger.info(f"Sent verification request to user {user_id} with token {token}.")

async def handle_invite(message: Message):
    await db.mark_user_active_today(message.from_user.id)

    user_id = message.from_user.id
    await message.answer(
        _("messages.invite_message", link=f"{BOT_LINK}?start={user_id}"),
        parse_mode="HTML"
    )
    logger.info(f"Sent invite link to user {user_id}.")   
    
