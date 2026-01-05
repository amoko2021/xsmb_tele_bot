from aiogram.types import Message, PreCheckoutQuery
from bot.database import db
from bot.config import ADMIN_ID
from bot.keyboards import (
    get_results_keyboard,
    get_change_wallet_keyboard,
    get_guess_number_keyboard,
    get_settings_keyboard,
    get_webapp_keyboard,
)
from bot.utils import is_guess_time_over, get_xsmb_data
from aiogram.fsm.context import FSMContext
from bot.states.guess_number_state import GuessState
from bot.logger import get_logger
from bot.localization import _, _user

logger = get_logger(__name__)


async def handle_text_xsmb_hom_nay(message: Message):
    await db.mark_user_active_today(message.from_user.id)

    loading = await message.answer(text=_("messages.loading_results"))

    results, date = await get_xsmb_data()

    try:
        await loading.edit_text(
            text=_("messages.xsmb_results", date=date),
            parse_mode="HTML",
            reply_markup=get_results_keyboard(results),
        )
        logger.info(f"User {message.from_user.id} requested XSMB results for {date}.")
    except Exception:
        # If editing fails (permissions or other), send as a new message
        await message.answer(text=results, parse_mode="HTML")
        logger.error(
            f"Failed to send XSMB results to user {message.from_user.id}", exc_info=True
        )


async def handle_text_account(message: Message):
    await db.mark_user_active_today(message.from_user.id)

    user_id = message.from_user.id
    user_data = await db.get_user_data(user_id)

    response = _(
        "messages.account_info",
        user_id=user_id,
        balance=user_data["balance"],
        wallet=user_data["wallet"],
        join_date=user_data["join_date"],
    )

    await message.answer(
        response, parse_mode="HTML", reply_markup=get_change_wallet_keyboard()
    )
    logger.info(f"Displayed account info for user {user_id}.")


async def handle_text_guess_number(message: Message, state: FSMContext):
    await db.mark_user_active_today(message.from_user.id)

    user_id = message.from_user.id

    # 1️⃣ Check user verified
    if not await db.is_verified(user_id):
        await message.answer(_("messages.verify_captcha_first"))
        logger.warning(
            f"User {user_id} attempted to guess number without verification."
        )
        return

    # 2️⃣ Check đã dự đoán hôm nay chưa
    today_guess = await db.get_today_guess(user_id)
    if today_guess:
        number = today_guess["guess_number"]
        await message.answer(_("messages.already_guessed", number=number))
        logger.warning(
            f"User {user_id} attempted to guess number but has already guessed today."
        )
        return

    # 3️⃣ Check giờ VN (trước 18:00)
    if is_guess_time_over():
        await message.answer(_("messages.guess_time_over"))
        logger.warning(f"User {user_id} attempted to guess number after cutoff time.")
        return

    # 4️⃣ OK → cho chọn số
    await state.set_state(GuessState.choosing)
    await state.update_data(page=0, selected=None)

    await message.answer(
        _("messages.select_number"),
        reply_markup=get_webapp_keyboard(
            "https://tele-web-app-production-81db.up.railway.app", text="Dự đoán"
        ),
    )
    logger.info(f"User {user_id} started the number guessing process.")


async def handle_text_settings(message: Message):
    """Handle settings button press"""
    await db.mark_user_active_today(message.from_user.id)

    user_id = message.from_user.id
    await message.answer(
        await _user(user_id, "messages.settings_menu"),
        reply_markup=get_settings_keyboard(user_id),
    )
