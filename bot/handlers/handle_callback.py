from aiogram.types import CallbackQuery, Message, LabeledPrice
from bot.config import CHANNEL_ID, ADMIN_ID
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
)
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from bot.utils import is_guess_time_over, validate_wallet_input, parse_withdraw_callback
from asyncpg.exceptions import UniqueViolationError
from bot.logger import get_logger
from aiogram.exceptions import TelegramBadRequest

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
            await callback.answer("✅ Bạn đã tham gia channel!")
            await callback.message.delete()

            await callback.message.answer(
                "Chào mừng bạn đến với bot.", reply_markup=get_reply_keyboard
            )
            logger.info(f"User {user_id} successfully verified channel membership.")
        else:
            await callback.answer("❌ Tham gia channel để sử dụng bot.")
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
            await callback.answer("✅ Chúc mừng! Bạn đã nhận được 5000 VND thưởng tham gia channel!")
            await callback.message.delete()
            logger.info(f"User {user_id} received 5000 VND bonus for joining channel. New balance: {user_info['balance']}")
        else:
            await callback.answer("❌ Bạn chưa tham gia channel. Vui lòng tham gia trước!")
            logger.warning(f"User {user_id} tried to claim bonus but has not joined the channel.")
    except Exception as e:
        await callback.message.answer(
            "⚠️ Không thể kiểm tra trạng thái của bạn. Vui lòng thử lại sau"
        )
        logger.error(f"Error checking channel membership for bonus claim by user {user_id}: {e}", exc_info=True)

    await callback.answer()  # bắt buộc để đóng "loading animation" trên nút


async def change_wallet(callback: CallbackQuery, state: FSMContext):
    await callback.answer()  # đóng loading

    await callback.message.answer("💳 Vui lòng nhập số tài khoản:")

    await state.set_state(ChangeWalletState.waiting_for_wallet)

    logger.info(f"User {callback.from_user.id} initiated wallet change.")


async def receive_wallet(message: Message, state: FSMContext):
    wallet_number = message.text.strip()
    user_id = message.from_user.id

    if not await validate_wallet_input(message.text):
        await message.answer(
            "❌ Ví không hợp lệ\n"
            "Định dạng đúng:\n"
            "Tên chủ tài khoản - Số tài khoản - Ngân hàng"
        )
        return

    # update database
    await db.update_wallet(user_id, wallet_number)

    await message.answer("✅ Cập nhật số tài khoản thành công!")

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
        await callback.answer(f"Bạn đã chọn số {number} rồi")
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

    await callback.answer(f"Đã chọn số {number}")
    logger.info(
        f"User {callback.from_user.id} selected guess number {number} on page {page}."
    )


async def confirm_guess(callback: CallbackQuery, state: FSMContext):
    # 🔒 Chặn sau 18:00
    if is_guess_time_over():
        await callback.answer(
            "⏰ Đã quá 18:00!\nKhông thể xác nhận dự đoán.", show_alert=True
        )
        logger.warning(
            f"User {callback.from_user.id} attempted to confirm guess after cutoff time."
        )
        return

    user_id = callback.from_user.id

    # 🔒 Check đã đoán hôm nay CHƯA (runtime)
    today_guess = await db.get_today_guess(user_id)
    if today_guess:
        await callback.answer("❌ Bạn đã dự đoán hôm nay rồi!", show_alert=True)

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
        await callback.answer("⚠️ Vui lòng chọn số trước!", show_alert=True)
        logger.warning(
            f"User {user_id} attempted to confirm guess without selecting a number."
        )
        return

    time_guess = datetime.now(timezone.utc)

    try:
        await db.insert_minigame(
            user_id=user_id, guess_number=number, time_guess=time_guess
        )
        logger.info(f"User {user_id} successfully confirmed guess number {number}.")
    except UniqueViolationError:
        # 🔥 chống double-click / double-message
        await callback.answer("❌ Bạn đã dự đoán hôm nay rồi!", show_alert=True)
        await callback.message.edit_reply_markup(reply_markup=None)
        await state.clear()
        logger.warning(
            f"User {user_id} attempted to confirm guess but has already guessed today (UniqueViolation)."
        )
        return

    # ✅ Thành công
    await state.clear()

    await callback.message.edit_text(
        f"🎉 Bạn đã dự đoán số **{number}** thành công!\n"
        "💰 Bạn sẽ nhận được 50.000 VNĐ nếu trùng kết quả XSMB hôm nay."
    )
    await callback.answer()


async def withdraw_money(callback: CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id

    user = await db.get_user_data(user_id)

    if user["wallet"] == "":
        await callback.answer(
            "❌ Vui lòng thiết lập số tài khoản trước!", show_alert=True
        )
        logger.warning(f"User {user_id} attempted to withdraw without a wallet set.")
        return

    balance = user["balance"]

    if balance < 10000:
        await callback.answer(
            "❌ Số dư tối thiểu để rút là 10.000 VNĐ!", show_alert=True
        )
        logger.warning(
            f"User {user_id} attempted to withdraw with insufficient balance ({balance} VNĐ)."
        )
        return

    await state.set_state(AmountState.amount)
    await state.update_data(select=None)

    await callback.message.answer(
        f"💸 Vui lòng xác nhận số tiền bạn muốn rút (tối thiểu 10.000 VNĐ):\n"
        f"▶Số dư hiện tại: {balance} VNĐ\n"
        f"-----------\n"
        f"🎟Ví nhận thưởng: {user['wallet']}\n",
        reply_markup=get_amount_withdraw_keyboard(),
    )

    await callback.answer()

    logger.info(f"User {user_id} initiated a withdrawal request.")


async def pick_withdraw_amount(callback: CallbackQuery, state: FSMContext):
    amount = int(callback.data.split("_")[-1])

    await state.update_data(select=amount)

    await callback.message.edit_reply_markup(
        reply_markup=get_amount_withdraw_keyboard(selected=amount)
    )

    await callback.answer(f"Đã chọn rút {amount*1000} VNĐ")

    logger.info(f"User {callback.from_user.id} selected withdraw amount {amount*1000} VNĐ.")


async def confirm_withdraw(callback: CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id
    data = await state.get_data()
    amount = data.get("select")
    user_data = await db.get_user_data(user_id)

    if not amount:
        await callback.answer("⚠️ Vui lòng chọn số tiền trước!", show_alert=True)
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
                await callback.answer(
                    "❌ Yêu cầu đã được xử lý hoặc số dư không đủ!", show_alert=True
                )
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
        f"✅ Yêu cầu rút {withdraw_amount:,} VNĐ đã được ghi nhận!\n"
        f"Mã yêu cầu: #{withdraw_id}\n"
        "💸 Tiền sẽ được chuyển trong vòng 24 giờ."
    )

    parts = [p.strip() for p in user_data["wallet"].split("-")]

    # Phải có đúng 3 phần
    if len(parts) != 3:
        await callback.answer(
            "❌ Ví không hợp lệ. Vui lòng cập nhật lại ví rút tiền.", show_alert=True
        )
        return False

    name, account_number, bank = parts

    # send notification to admin
    await callback.bot.send_message(
        ADMIN_ID,
        f"📢 Yêu cầu rút tiền mới:\n\n"
        f"🆔 User ID: {user_id}\n"
        f"#️⃣ Mã yêu cầu: #{withdraw_id}\n"
        f"💰 Số tiền: {withdraw_amount:,} VNĐ\n"
        f"📥 Ví nhận thưởng: {name} - <code>{account_number}</code> - {bank}\n"
        f"⏰ Thời gian: {datetime.now(ZoneInfo('Asia/Ho_Chi_Minh')).strftime('%Y-%m-%d %H:%M:%S')}",
        reply_markup=get_admin_confirm_pay_keyboard(user_id, withdraw_id),
        parse_mode="HTML",
    )

    await state.clear()
    await callback.answer("✔️ Thành công")


async def admin_withdraw_confirm(callback: CallbackQuery):
    user_id, withdraw_id = parse_withdraw_callback(callback.data)

    success = await db.mark_withdraw_as_paid(withdraw_id)

    if not success:
        await callback.answer(
            "❌ Yêu cầu này đã được xử lý hoặc không tồn tại", show_alert=True
        )
        return

    await callback.message.edit_text("✅ Đã xác nhận đã trả tiền cho người dùng.")
    await callback.bot.send_message(
        user_id, "💰 Yêu cầu rút tiền của bạn đã được xử lý thành công"
    )

    await callback.answer("✔️ Đã xác nhận trả tiền")


async def admin_withdraw_decline(callback: CallbackQuery, state: FSMContext):
    user_id, withdraw_id = parse_withdraw_callback(callback.data)

    # Store the user_id and withdraw_id in state for later use
    await state.update_data(user_id=user_id, withdraw_id=withdraw_id)
    
    await callback.message.answer("📝 Vui lòng nhập lý do từ chối yêu cầu rút tiền này:")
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

    await callback.message.edit_text("❌ Yêu cầu rút tiền đã bị từ chối với lý do bảo mật.")
    await callback.bot.send_message(
        user_id,
        f"❌ Yêu cầu rút tiền của bạn đã bị từ chối với lý do bảo mật.\n"
        f"Vui lòng kiểm tra thông tin tài khoản và thử lại.",
    )

    await callback.answer("✔️ Đã từ chối yêu cầu rút tiền với lý do bảo mật")


async def receive_decline_reason(message: Message, state: FSMContext):
    user_id = message.from_user.id

    if user_id != ADMIN_ID:
        await message.answer("❌ Bạn không có quyền truy cập lệnh này.")
        return

    data = await state.get_data()
    target_user_id = data.get("user_id")
    withdraw_id = data.get("withdraw_id")
    reason = message.text.strip()

    if not reason:
        await message.answer("❌ Lý do không được để trống. Vui lòng nhập lại:")
        return

    # Mark as canceled
    success = await db.mark_withdraw_as_canceled(withdraw_id)

    if not success:
        await message.answer("❌ Yêu cầu này đã được xử lý hoặc không tồn tại")
        await state.clear()
        return

    # Send message to user with the custom reason
    await message.bot.send_message(
        target_user_id,
        f"❌ Yêu cầu rút tiền của bạn đã bị từ chối.\n"
        f"Lý do: {reason}\n"
        f"Vui lòng kiểm tra và thử lại.",
    )

    await message.answer(f"✅ Đã từ chối yêu cầu rút tiền của user {target_user_id} với lý do: {reason}")
    await state.clear()
