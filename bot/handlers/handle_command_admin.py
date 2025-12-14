from aiogram.types import Message
from bot.database import db
from bot.config import ADMIN_ID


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
