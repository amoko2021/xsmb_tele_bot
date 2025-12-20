from aiogram.types import Message
from bot.database import db
from bot.config import ADMIN_ID
from bot.states.send_message_state import SendMessageState
from bot.states.send_message_to_user_state import SendMessageToUserState
from aiogram.fsm.context import FSMContext
from aiogram.exceptions import TelegramForbiddenError, TelegramBadRequest
from bot.keyboards import get_admin_manager_keyboard
import asyncio

BATCH_SIZE = 30
SLEEP_BETWEEN = 1


async def handle_admin_stats(message: Message):
    user_id = message.from_user.id

    if user_id != ADMIN_ID:
        await message.answer("❌ Bạn không có quyền truy cập lệnh này.")
        return

    total_users = await db.get_total_users()
    today_active_users = await db.get_today_active_users()

    response = (
        f"📊 <b>Thống kê Admin:</b>\n\n"
        f"👥 <b>Tổng số người dùng:</b> {total_users}\n"
        f"🔥 <b>Người dùng hoạt động hôm nay:</b> {today_active_users}\n"
    )

    await message.answer(response, parse_mode="HTML", show_alert=True)

async def handle_admin_broadcast(message: Message, state: FSMContext):
    user_id = message.from_user.id

    if user_id != ADMIN_ID:
        await message.answer("❌ Bạn không có quyền truy cập lệnh này.")
        return

    await message.answer("📢 Vui lòng gửi tin nhắn bạn muốn gửi đến tất cả người dùng.")
    await state.set_state(SendMessageState.message)


async def _send_message(bot, uid, text):
    try:
        await bot.send_message(chat_id=uid, text=text)
        return True
    except (TelegramForbiddenError, TelegramBadRequest):
        # user block bot / chat không tồn tại
        return False
    except Exception:
        return False


async def receive_broadcast_message(message: Message, state: FSMContext):
    user_id = message.from_user.id

    if user_id != ADMIN_ID:
        await message.answer("❌ Bạn không có quyền truy cập lệnh này.")
        return

    broadcast_text = message.text
    user_ids = await db.get_all_user_ids()

    success_count = 0
    fail_count = 0

    # Chia batch
    for i in range(0, len(user_ids), BATCH_SIZE):
        batch = user_ids[i:i + BATCH_SIZE]

        results = await asyncio.gather(
            *[
                _send_message(message.bot, uid, broadcast_text)
                for uid in batch
            ],
            return_exceptions=False
        )

        success_count += sum(results)
        fail_count += len(results) - sum(results)

        # nghỉ giữa các batch để tránh rate limit
        await asyncio.sleep(SLEEP_BETWEEN)

    await message.answer(
        f"✅ Gửi hoàn tất!\n\n"
        f"📤 Thành công: {success_count}\n"
        f"❌ Thất bại: {fail_count}"
    )

    await state.clear()

async def input_user_id_for_message(message: Message, state: FSMContext):
    user_id = message.from_user.id

    if user_id != ADMIN_ID:
        await message.answer("❌ Bạn không có quyền truy cập lệnh này.")
        return

    await message.answer("🔍 Vui lòng nhập User ID của người dùng bạn muốn gửi tin nhắn.")
    await state.set_state(SendMessageToUserState.user_id)

async def receive_user_id_for_message(message: Message, state: FSMContext):
    user_id = message.from_user.id

    if user_id != ADMIN_ID:
        await message.answer("❌ Bạn không có quyền truy cập lệnh này.")
        return

    try:
        target_user_id = int(message.text.strip())
    except ValueError:
        await message.answer("❌ User ID không hợp lệ. Vui lòng nhập lại.")
        return

    await state.update_data(user_id=target_user_id)
    await message.answer("✉ Vui lòng nhập tin nhắn bạn muốn gửi đến người dùng này.")
    await state.set_state(SendMessageToUserState.message)

async def send_message_to_user(message: Message, state: FSMContext):
    user_id = message.from_user.id

    if user_id != ADMIN_ID:
        await message.answer("❌ Bạn không có quyền truy cập lệnh này.")
        return

    data = await state.get_data()
    target_user_id = data.get("user_id")

    if not target_user_id:
        await message.answer("❌ Lỗi nội bộ: Không tìm thấy User ID mục tiêu.")
        return

    send_success = await _send_message(message.bot, target_user_id, message.text)

    if send_success:
        await message.answer(f"✅ Tin nhắn đã được gửi đến User ID {target_user_id}.")
    else:
        await message.answer(f"❌ Không thể gửi tin nhắn đến User ID {target_user_id}.")

    await state.clear()

async def handle_admin_manager(message: Message):
    user_id = message.from_user.id

    if user_id != ADMIN_ID:
        await message.answer("❌ Bạn không có quyền truy cập lệnh này.")
        return

    await message.answer(
        "👮‍♂️ <b>Quản lý Admin:</b>\n\n"
        "Vui lòng chọn một trong các tùy chọn dưới đây:",
        parse_mode="HTML",
        reply_markup=get_admin_manager_keyboard()
    )