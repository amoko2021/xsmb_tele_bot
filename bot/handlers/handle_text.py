from aiogram.types import Message, PreCheckoutQuery
from bot.database import db
from bot.config import ADMIN_ID
from bot.keyboards import (
    get_results_keyboard,
    get_change_wallet_keyboard,
    get_guess_number_keyboard,
)
from bot.utils import is_guess_time_over, get_xsmb_data
from aiogram.fsm.context import FSMContext
from bot.states.guess_number_state import GuessState
from bot.logger import get_logger

logger = get_logger(__name__)


async def handle_text_xsmb_hom_nay(message: Message):
    await db.mark_user_active_today(message.from_user.id)

    loading = await message.answer(text="Đang lấy kết quả...")

    results, date = await get_xsmb_data()

    try:
        await loading.edit_text(
            text=f"Kết quả XSMB ngày {date}:",
            parse_mode="HTML",
            reply_markup=get_results_keyboard(results),
        )
        logger.info(f"User {message.from_user.id} requested XSMB results for {date}.")
    except Exception:
        # If editing fails (permissions or other), send as a new message
        await message.answer(text=results, parse_mode="HTML")
        logger.error(f"Failed to send XSMB results to user {message.from_user.id}", exc_info=True)


async def handle_text_account(message: Message):
    await db.mark_user_active_today(message.from_user.id)

    user_id = message.from_user.id
    user_data = await db.get_user_data(user_id)

    response = (
        f"👤 <b>Thông tin tài khoản của bạn:</b>\n\n"
        f"🆔 <b>User ID:</b> {user_id}\n"
        f"💰 <b>Số dư:</b> {user_data['balance']} VND\n"
        f"📥 <b>Ví:</b> {user_data['wallet']}\n"
        f"📅 <b>Ngày tham gia:</b> {user_data['join_date']}\n"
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
        await message.answer("⚠️ Vui lòng xác thực captcha trước khi dự đoán số.")
        logger.warning(f"User {user_id} attempted to guess number without verification.")
        return

    # 2️⃣ Check giờ VN (trước 18:00)
    if is_guess_time_over():
        await message.answer(
            "⏰ Đã quá 18:00 hôm nay.\n"
            "🎯 Thời gian dự đoán đã kết thúc, vui lòng quay lại vào ngày mai!"
        )
        logger.warning(f"User {user_id} attempted to guess number after cutoff time.")
        return

    # 3️⃣ Check đã dự đoán hôm nay chưa
    today_guess = await db.get_today_guess(user_id)
    if today_guess:
        number = today_guess["guess_number"]
        await message.answer(
            f"🎯 Hôm nay bạn đã dự đoán số **{number}** rồi.\n"
            "⏰ Vui lòng quay lại vào ngày mai!"
        )
        logger.warning(f"User {user_id} attempted to guess number but has already guessed today.")
        return

    # 4️⃣ OK → cho chọn số
    await state.set_state(GuessState.choosing)
    await state.update_data(page=0, selected=None)

    await message.answer(
        "🎯 Chọn 1 số (00–99):", reply_markup=get_guess_number_keyboard()
    )
    logger.info(f"User {user_id} started the number guessing process.")
