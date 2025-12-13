from aiogram.types import CallbackQuery, Message, LabeledPrice
from bot.config import CHANNEL_ID
from bot.database import db
from bot.keyboards import get_reply_keyboard
from aiogram.fsm.context import FSMContext
from bot.states.wallet_state import ChangeWalletState
from aiogram import F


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
        else:
            await callback.answer("❌ Tham gia channel để sử dụng bot.")
    except Exception as e:
        await callback.message.answer(
            "⚠️ Không thể kiểm tra trạng thái của bạn. Vui lòng thử lại sau"
        )

    await callback.answer()  # bắt buộc để đóng "loading animation" trên nút


async def change_wallet(callback: CallbackQuery, state: FSMContext):
    await callback.answer()  # đóng loading

    await callback.message.answer("💳 Vui lòng nhập số tài khoản:")

    await state.set_state(ChangeWalletState.waiting_for_wallet)


async def receive_wallet(message: Message, state: FSMContext):
    wallet_number = message.text.strip()
    user_id = message.from_user.id

    # update database
    await db.update_wallet(user_id, wallet_number)

    await message.answer("✅ Cập nhật số tài khoản thành công!")

    await state.clear()
