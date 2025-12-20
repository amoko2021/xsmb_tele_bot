from aiogram.types import CallbackQuery
from bot.config import ADMIN_ID
from bot.database import db
from aiogram.fsm.context import FSMContext
from bot.states.send_message_to_user_state import SendMessageToUserState
from bot.states.send_message_state import SendMessageState
from bot.utils import _send_message
import asyncio

BATCH_SIZE = 30
SLEEP_BETWEEN = 1

#Callback to show admin statistics
async def callback_admin_stats(callback: CallbackQuery):
    user_id = callback.from_user.id

    if user_id != ADMIN_ID:
        await callback.message.answer("❌ Bạn không có quyền truy cập lệnh này.")
        await callback.answer()
        return

    total_users = await db.get_total_users()
    today_active_users = await db.get_today_active_users()

    response = (
        f"📊 <b>Thống kê Admin:</b>\n\n"
        f"👥 <b>Tổng số người dùng:</b> {total_users}\n"
        f"🔥 <b>Người dùng hoạt động hôm nay:</b> {today_active_users}\n"
    )

    await callback.answer(response, parse_mode="HTML", show_alert=True)

#Callback to send message to specific user
async def callback_send_message_to_user(callback: CallbackQuery, state: FSMContext):
    user_id = callback.message.from_user.id

    if user_id != ADMIN_ID:
        await callback.answer("❌ Bạn không có quyền truy cập lệnh này.")
        return

    await callback.message.answer("🔍 Vui lòng nhập User ID của người dùng bạn muốn gửi tin nhắn.")
    await callback.answer()
    await state.set_state(SendMessageToUserState.user_id)

async def receive_user_id_for_message(callback: CallbackQuery, state: FSMContext):
    user_id = callback.message.from_user.id

    if user_id != ADMIN_ID:
        await callback.message.answer("❌ Bạn không có quyền truy cập lệnh này.")
        return

    try:
        target_user_id = int(callback.message.text.strip())
    except ValueError:
        await callback.message.answer("❌ User ID không hợp lệ. Vui lòng nhập lại.")
        return

    await state.update_data(user_id=target_user_id)
    await callback.message.answer("✉ Vui lòng nhập tin nhắn bạn muốn gửi đến người dùng này.")
    await state.set_state(SendMessageToUserState.message)

async def send_message_to_user(callback: CallbackQuery, state: FSMContext):
    user_id = callback.message.from_user.id

    if user_id != ADMIN_ID:
        await callback.message.answer("❌ Bạn không có quyền truy cập lệnh này.")
        return

    data = await state.get_data()
    target_user_id = data.get("user_id")

    if not target_user_id:
        await callback.message.answer("❌ Lỗi nội bộ: Không tìm thấy User ID mục tiêu.")
        return

    send_success = await _send_message(callback.message.bot, target_user_id, callback.message.text)

    if send_success:
        await callback.message.answer(f"✅ Tin nhắn đã được gửi đến User ID {target_user_id}.")
    else:
        await callback.message.answer(f"❌ Không thể gửi tin nhắn đến User ID {target_user_id}.")

    await state.clear()

#Callback to send broadcast message
async def callback_admin_send_broadcast(callback: CallbackQuery, state: FSMContext):
    user_id = callback.message.from_user.id

    if user_id != ADMIN_ID:
        await callback.message.answer("❌ Bạn không có quyền truy cập lệnh này.")
        return

    await callback.message.answer("📢 Vui lòng gửi tin nhắn bạn muốn gửi đến tất cả người dùng.")
    await callback.answer()
    await state.set_state(SendMessageState.message)

async def receive_broadcast_message(callback: CallbackQuery, state: FSMContext):
    user_id = callback.message.from_user.id

    if user_id != ADMIN_ID:
        await callback.message.answer("❌ Bạn không có quyền truy cập lệnh này.")
        return

    broadcast_text = callback.message.text
    user_ids = await db.get_all_user_ids()

    success_count = 0
    fail_count = 0

    # Chia batch
    for i in range(0, len(user_ids), BATCH_SIZE):
        batch = user_ids[i:i + BATCH_SIZE]

        results = await asyncio.gather(
            *[
                _send_message(callback.message.bot, uid, broadcast_text)
                for uid in batch
            ],
            return_exceptions=False
        )

        success_count += sum(results)
        fail_count += len(results) - sum(results)

        # nghỉ giữa các batch để tránh rate limit
        await asyncio.sleep(SLEEP_BETWEEN)

    await callback.message.answer(
        f"✅ Gửi hoàn tất!\n\n"
        f"📤 Thành công: {success_count}\n"
        f"❌ Thất bại: {fail_count}"
    )

    await state.clear()

