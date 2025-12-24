# Example: How to integrate localization into handlers
# This shows how to modify existing handlers to use the localization system

from bot.localization import _, locales

# Example modification for handle_callback.py

# OLD CODE:
# await callback.message.answer(
#     "Chào mừng bạn đến với bot.", reply_markup=get_reply_keyboard
# )

# NEW CODE with localization:
# await callback.message.answer(
#     _("messages.welcome"), reply_markup=get_reply_keyboard
# )

# For messages with parameters:
# OLD:
# await callback.message.edit_text(
#     f"🎉 Bạn đã dự đoán số **{number}** thành công!\n"
#     "💰 Bạn sẽ nhận được 50.000 VNĐ nếu trùng kết quả XSMB hôm nay."
# )

# NEW:
# await callback.message.edit_text(
#     _("messages.guess_success", number=number)
# )

# For admin messages:
# OLD:
# await message.answer(
#     "👮‍♂️ <b>Quản lý Admin:</b>\n\n"
#     "Vui lòng chọn một trong các tùy chọn dưới đây:",
#     parse_mode="HTML",
#     reply_markup=get_admin_manager_keyboard()
# )

# NEW:
# await message.answer(
#     _("messages.admin_manager"),
#     parse_mode="HTML",
#     reply_markup=get_admin_manager_keyboard()
# )

# To change language (if you want to support per-user language):
# locales.set_default_language("en")  # or get from user preferences/database

# For keyboards, you would need to modify keyboards.py to use localization:
# OLD in keyboards.py:
# text="Tham gia channel để sử dụng bot"

# NEW:
# text=_("buttons.join_channel")