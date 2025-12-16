from aiogram.types import Message
from bot.database import db
from bot.config import ADMIN_ID
from bot.states.send_message_state import SendMessageState
from aiogram.fsm.context import FSMContext
from aiogram.exceptions import TelegramForbiddenError, TelegramBadRequest
import asyncio

BATCH_SIZE = 20
SLEEP_BETWEEN = 0.5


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

    await message.answer(response, parse_mode="HTML")

async def handle_admin_broadcast(message: Message, state: FSMContext):
    user_id = message.from_user.id

    if user_id != ADMIN_ID:
        await message.answer("❌ Bạn không có quyền truy cập lệnh này.")
        return

    await message.answer("📢 Vui lòng gửi tin nhắn bạn muốn phát sóng đến tất cả người dùng.")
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
