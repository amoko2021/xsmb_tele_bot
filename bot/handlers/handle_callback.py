from aiogram.types import CallbackQuery, Message, LabeledPrice
from bot.config import CHANNEL_ID, ADMIN_ID, REWARD_AMOUNT
from bot.database import db
from bot.keyboards import get_reply_keyboard, get_admin_confirm_pay_keyboard
from aiogram.fsm.context import FSMContext
from bot.states.wallet_state import ChangeWalletState
from bot.states.amount_withdraw_state import AmountState
from bot.states.decline_withdraw_state import DeclineWithdrawState
from aiogram import F
from bot.keyboards import (
    get_guess_number_keyboard,
    get_amount_withdraw_keyboard,
    get_settings_keyboard,
    get_language_keyboard,
    get_webapp_keyboard
)
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from bot.utils import is_guess_time_over, validate_wallet_input, parse_withdraw_callback
from asyncpg.exceptions import UniqueViolationError
from bot.logger import get_logger
from aiogram.exceptions import TelegramBadRequest
from bot.localization import _, _user

logger = get_logger(__name__)


async def check_channel(callback: CallbackQuery):
    user_id = callback.from_user.id

    bot = callback.bot

    try:
        member = await bot.get_chat_member(chat_id=CHANNEL_ID, user_id=user_id)
        if member.status in ["member", "administrator", "creator"]:
            # Add user to database when they join
            await db.add_user(user_id)
            # Send welcome message and remove the callback message
            await callback.answer(_("messages.channel_joined"))
            await callback.message.delete()

            await callback.message.answer(
                _("messages.welcome"), reply_markup=get_reply_keyboard
            )
            logger.info(f"User {user_id} successfully verified channel membership.")
        else:
            await callback.answer(_("messages.join_channel_first"))
            logger.warning(f"User {user_id} has not joined the channel yet.")
    except Exception as e:
        await callback.message.answer(
            "⚠️ Không thể kiểm tra trạng thái của bạn. Vui lòng thử lại sau"
        )
        logger.error(
            f"Error checking channel membership for user {user_id}: {e}", exc_info=True
        )

    await callback.answer()  # bắt buộc để đóng "loading animation" trên nút


async def check_join_bonus(callback: CallbackQuery):
    user_id = callback.from_user.id

    bot = callback.bot

    try:
        member = await bot.get_chat_member(chat_id=CHANNEL_ID, user_id=user_id)
        if member.status in ["member", "administrator", "creator"]:
            # Add 5000 to balance
            await db.add_balance(user_id, 5000)
            # Get updated balance
            user_info = await db.get_user_data(user_id)
            # Send confirmation and delete the message
            await callback.answer(_("messages.join_bonus_received"))
            await callback.message.delete()
            logger.info(
                f"User {user_id} received 5000 VND bonus for joining channel. New balance: {user_info['balance']}"
            )
        else:
            await callback.answer(_("messages.not_joined_channel"))
            logger.warning(
                f"User {user_id} tried to claim bonus but has not joined the channel."
            )
    except Exception as e:
        await callback.message.answer(
            "⚠️ Không thể kiểm tra trạng thái của bạn. Vui lòng thử lại sau"
        )
        logger.error(
            f"Error checking channel membership for bonus claim by user {user_id}: {e}",
            exc_info=True,
        )

    await callback.answer()  # bắt buộc để đóng "loading animation" trên nút


async def change_wallet(callback: CallbackQuery, state: FSMContext):
    await callback.answer()  # đóng loading

    await callback.message.answer(_("messages.enter_wallet"))

    await state.set_state(ChangeWalletState.waiting_for_wallet)

    logger.info(f"User {callback.from_user.id} initiated wallet change.")


async def receive_wallet(message: Message, state: FSMContext):
    wallet_number = message.text.strip()
    user_id = message.from_user.id

    if not await validate_wallet_input(message.text):
        await message.answer(_("messages.invalid_wallet"))
        return

    # update database
    await db.update_wallet(user_id, wallet_number)

    await message.answer(_("messages.wallet_updated"))

    await state.clear()

    logger.info(f"User {user_id} updated wallet to {wallet_number}.")


async def change_page(callback: CallbackQuery, state: FSMContext):
    page = int(callback.data.split("_")[-1])
    data = await state.get_data()

    # Nếu page không đổi thì không edit
    if data.get("page") == page:
        await callback.answer()
        return

    await state.update_data(page=page)

    await callback.message.edit_reply_markup(
        reply_markup=get_guess_number_keyboard(page=page, selected=data.get("selected"))
    )
    await callback.answer()


async def pick_number(callback: CallbackQuery, state: FSMContext):
    number = callback.data.split("_")[-1]

    data = await state.get_data()
    page = data.get("page", 0)
    prev_selected = data.get("selected")

    # Nếu bấm lại cùng số thì chỉ answer callback
    if prev_selected == number:
        await callback.answer(_("messages.already_selected_number", number=number))
        logger.info(
            f"User {callback.from_user.id} re-selected guess number {number} on page {page}."
        )
        return

    await state.update_data(selected=number)

    try:
        await callback.message.edit_reply_markup(
            reply_markup=get_guess_number_keyboard(page=page, selected=number)
        )
    except TelegramBadRequest as e:
        if "message is not modified" not in str(e):
            raise

    await callback.answer(_("messages.number_selected", number=number))
    logger.info(
        f"User {callback.from_user.id} selected guess number {number} on page {page}."
    )


async def confirm_guess(callback: CallbackQuery, state: FSMContext):
    # 🔒 Chặn sau 18:00
    if is_guess_time_over():
        await callback.answer(_("messages.time_over_guess"), show_alert=True)
        logger.warning(
            f"User {callback.from_user.id} attempted to confirm guess after cutoff time."
        )
        return

    user_id = callback.from_user.id

    # 🔒 Check đã đoán hôm nay CHƯA (runtime)
    today_guess = await db.get_today_guess(user_id)
    if today_guess:
        await callback.answer(_("messages.already_guessed_today"), show_alert=True)

        # xoá keyboard cũ để tránh bấm tiếp
        await callback.message.edit_reply_markup(reply_markup=None)
        await state.clear()

        logger.warning(
            f"User {user_id} attempted to confirm guess but has already guessed today."
        )
        return

    data = await state.get_data()
    number = data.get("selected")

    if not number:
        await callback.answer(_("messages.select_number_first"), show_alert=True)
        logger.warning(
            f"User {user_id} attempted to confirm guess without selecting a number."
        )
        return

    time_guess = datetime.now(timezone.utc).replace(tzinfo=None)

    try:
        await db.insert_minigame(
            user_id=user_id, guess_number=number, time_guess=time_guess
        )
        logger.info(f"User {user_id} successfully confirmed guess number {number}.")
    except UniqueViolationError:
        # 🔥 chống double-click / double-message
        await callback.answer(_("messages.already_guessed_today"), show_alert=True)
        await callback.message.edit_reply_markup(reply_markup=None)
        await state.clear()
        logger.warning(
            f"User {user_id} attempted to confirm guess but has already guessed today (UniqueViolation)."
        )
        return

    # ✅ Thành công
    await state.clear()

    await callback.message.edit_text(
        _("messages.guess_success", number=number, amount=REWARD_AMOUNT)
    )
    await callback.answer()


async def withdraw_money(callback: CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id

    # user = await db.get_user_data(user_id)

    # if user["wallet"] == "":
    #     await callback.answer(_("messages.set_wallet_first"), show_alert=True)
    #     logger.warning(f"User {user_id} attempted to withdraw without a wallet set.")
    #     return

    # balance = user["balance"]

    # if balance < 10000:
    #     await callback.answer(_("messages.min_balance_withdraw"), show_alert=True)
    #     logger.warning(
    #         f"User {user_id} attempted to withdraw with insufficient balance ({balance} VNĐ)."
    #     )
    #     return

    # await state.set_state(AmountState.amount)
    # await state.update_data(select=None)

    # await callback.message.answer(
    #     _("messages.enter_withdraw_amount", balance=balance, wallet=user["wallet"]),
    #     reply_markup=get_amount_withdraw_keyboard(),
    # )
    await callback.message.answer(
        "Vui lòng sử dụng WebApp để thực hiện rút tiền:", 
        reply_markup=get_webapp_keyboard(url="https://tele-web-app-production-81db.up.railway.app", text="Mở")
    )

    await callback.answer()

    logger.info(f"User {user_id} initiated a withdrawal request.")


async def pick_withdraw_amount(callback: CallbackQuery, state: FSMContext):
    amount = int(callback.data.split("_")[-1])

    await state.update_data(select=amount)

    await callback.message.edit_reply_markup(
        reply_markup=get_amount_withdraw_keyboard(selected=amount)
    )

    await callback.answer(_("messages.withdraw_selected", amount=amount))

    logger.info(
        f"User {callback.from_user.id} selected withdraw amount {amount*1000} VNĐ."
    )


async def confirm_withdraw(callback: CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id
    data = await state.get_data()
    amount = data.get("select")
    user_data = await db.get_user_data(user_id)

    if not amount:
        await callback.answer(_("messages.select_amount_first"), show_alert=True)
        logger.warning(
            f"User {user_id} attempted to confirm withdraw without selecting an amount."
        )
        return

    withdraw_amount = amount * 1000

    async with db.pool.acquire() as conn:
        async with conn.transaction():

            # 🔒 trừ tiền atomic
            success = await conn.execute(
                """
                UPDATE users
                SET balance = balance - $1
                WHERE user_id = $2
                  AND balance >= $1
                """,
                withdraw_amount,
                user_id,
            )

            if not success.endswith("1"):
                await callback.answer(_("messages.withdraw_processed"), show_alert=True)
                return

            # 📝 lưu request
            withdraw_id = await conn.fetchval(
                """
                INSERT INTO withdraw_requests (user_id, amount)
                VALUES ($1, $2)
                RETURNING id
                """,
                user_id,
                withdraw_amount,
            )
    logger.info(f"User {user_id} requested withdrawal of {withdraw_amount} VNĐ.")
    # ✅ UI
    await callback.message.edit_text(
        _("messages.withdraw_request_recorded", amount=withdraw_amount, id=withdraw_id)
    )

    parts = [p.strip() for p in user_data["wallet"].split("-")]

    # Phải có đúng 3 phần
    if len(parts) != 3:
        await callback.answer(_("messages.invalid_wallet_format"), show_alert=True)
        return False

    name, account_number, bank = parts

    # send notification to admin
    await callback.bot.send_message(
        ADMIN_ID,
        _(
            "messages.withdraw_notification",
            user_id=user_id,
            withdraw_id=withdraw_id,
            amount=withdraw_amount,
            name=name,
            account_number=account_number,
            bank=bank,
            time=datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).strftime(
                "%Y-%m-%d %H:%M:%S"
            ),
        ),
        reply_markup=get_admin_confirm_pay_keyboard(user_id, withdraw_id),
        parse_mode="HTML",
    )

    await state.clear()
    await callback.answer(_("messages.success"))


async def admin_withdraw_confirm(callback: CallbackQuery):
    user_id, withdraw_id = parse_withdraw_callback(callback.data)

    success = await db.mark_withdraw_as_paid(withdraw_id)

    if not success:
        await callback.answer(
            "❌ Yêu cầu này đã được xử lý hoặc không tồn tại", show_alert=True
        )
        return

    await callback.message.edit_text(_("messages.withdraw_confirmed"))
    await callback.bot.send_message(user_id, _("messages.withdraw_success_user"))

    await callback.answer(_("messages.withdraw_confirmed_payment"))


async def admin_withdraw_decline(callback: CallbackQuery, state: FSMContext):
    user_id, withdraw_id = parse_withdraw_callback(callback.data)

    # Store the user_id and withdraw_id in state for later use
    await state.update_data(user_id=user_id, withdraw_id=withdraw_id)

    await callback.message.answer(_("messages.enter_decline_reason"))
    await callback.answer()
    await state.set_state(DeclineWithdrawState.waiting_for_reason)


async def admin_withdraw_decline_privacy(callback: CallbackQuery):
    user_id, withdraw_id = parse_withdraw_callback(callback.data)

    success = await db.mark_withdraw_as_canceled(withdraw_id)

    if not success:
        await callback.answer(
            "❌ Yêu cầu này đã được xử lý hoặc không tồn tại", show_alert=True
        )
        return

    await callback.message.edit_text(_("messages.withdraw_declined_security"))
    await callback.bot.send_message(
        user_id, _("messages.withdraw_declined_security_user")
    )

    await callback.answer(_("messages.withdraw_declined_security_admin"))


async def receive_decline_reason(message: Message, state: FSMContext):
    user_id = message.from_user.id

    if user_id != ADMIN_ID:
        await message.answer(_("messages.no_permission"))
        return

    data = await state.get_data()
    target_user_id = data.get("user_id")
    withdraw_id = data.get("withdraw_id")
    reason = message.text.strip()

    if not reason:
        await message.answer(_("messages.reason_empty"))
        return

    # Mark as canceled
    success = await db.mark_withdraw_as_canceled(withdraw_id)

    if not success:
        await message.answer(_("messages.withdraw_already_processed"))
        await state.clear()
        return

    # Send message to user with the custom reason
    await message.bot.send_message(
        target_user_id, _("messages.withdraw_declined_custom", reason=reason)
    )

    await message.answer(
        _("messages.withdraw_declined_admin", user_id=target_user_id, reason=reason)
    )
    await state.clear()


# Settings and Language handlers
async def settings_callback(callback: CallbackQuery):
    """Handle settings button callback"""
    user_id = callback.from_user.id
    # await callback.message.edit_text(
    #     _user(user_id, "messages.settings_menu")
    # )
    await callback.message.edit_reply_markup(
        reply_markup=get_language_keyboard(user_id)
    )
    await callback.answer()


async def language_callback(callback: CallbackQuery):
    """Handle language selection callback"""
    user_id = callback.from_user.id
    await callback.message.edit_text(
        await _user(user_id, "messages.select_language"),
        reply_markup=get_language_keyboard(user_id),
    )
    await callback.message.edit_reply_markup(
        reply_markup=get_language_keyboard(user_id)
    )
    # await callback.message.answer(
    #     _user(user_id, "messages.select_language"),
    #     reply_markup=get_language_keyboard(user_id)
    # )
    await callback.answer()


async def switch_language_callback(callback: CallbackQuery):
    """Handle language switching callback"""
    user_id = callback.from_user.id
    language = callback.data.split("_")[
        -1
    ]  # Extract language from callback data like "lang_en" or "lang_vi"

    # Update user's language preference in database
    await db.update_user_language(user_id, language)

    # Send confirmation and return to settings menu
    await callback.message.edit_text(
        await _user(user_id, "messages.language_changed"),
        reply_markup=get_settings_keyboard(user_id),
    )
    await callback.answer(await _user(user_id, "messages.language_updated"))
