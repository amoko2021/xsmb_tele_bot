from aiogram.types import Message
from bot.config import ADMIN_ID
from bot.keyboards import get_admin_manager_keyboard

BATCH_SIZE = 30
SLEEP_BETWEEN = 1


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