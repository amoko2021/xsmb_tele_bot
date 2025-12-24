from aiogram.types import CallbackQuery, Message, InputPaidMediaPhoto, URLInputFile, InputPaidMediaUnion
from bot.config import ADMIN_ID
from bot.database import db
from aiogram.fsm.context import FSMContext
from aiogram.enums import InputMediaType
from aiogram.methods import GetChat
from bot.states.send_message_to_user_state import SendMessageToUserState
from bot.states.send_message_state import SendMessageState
from bot.states.send_user_id_to_check_info import SendIdToCheckInfo
from bot.states.send_amount_to_add import SendAmountToAdd
from bot.states.send_paid_content_to_all_state import SendPaidContentToAllState
from bot.states.send_paid_content_to_user import SendPaidContentToUserState
from bot.utils import _send_message, _send_channel_join_message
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
        f"📊 Thống kê Admin:\n\n"
        f"👥 Tổng số người dùng: {total_users}\n"
        f"🔥 Người dùng hoạt động hôm nay: {today_active_users}\n"
    )

    await callback.answer(response, show_alert=True)

#Callback to send message to specific user
async def callback_send_message_to_user(callback: CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id

    if user_id != ADMIN_ID:
        await callback.answer("❌ Bạn không có quyền truy cập lệnh này.")
        return

    await callback.message.answer("🔍 Vui lòng nhập User ID của người dùng bạn muốn gửi tin nhắn.")
    await callback.answer()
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

#Callback to send broadcast message
async def callback_admin_send_broadcast(callback: CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id

    if user_id != ADMIN_ID:
        await callback.message.answer("❌ Bạn không có quyền truy cập lệnh này.")
        return

    await callback.message.answer("📢 Vui lòng gửi tin nhắn bạn muốn gửi đến tất cả người dùng.")
    await callback.answer()
    await state.set_state(SendMessageState.message)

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

#Callback to send channel join bonus message to all users
async def callback_admin_send_channel_join_message(callback: CallbackQuery):
    user_id = callback.from_user.id

    if user_id != ADMIN_ID:
        await callback.message.answer("❌ Bạn không có quyền truy cập lệnh này.")
        await callback.answer()
        return

    message_text = (
        "🎉 <b>Tham gia channel của chúng tôi để nhận thưởng!</b>\n\n"
        "Tham gia channel và nhấn 'Kiểm tra đã tham gia' để nhận ngay 5000 VND vào tài khoản!"
    )

    user_ids = await db.get_all_user_ids()

    success_count = 0
    fail_count = 0

    from bot.keyboards import get_channel_join_bonus_keyboard

    # Chia batch
    for i in range(0, len(user_ids), BATCH_SIZE):
        batch = user_ids[i:i + BATCH_SIZE]

        results = await asyncio.gather(
            *[
                _send_channel_join_message(callback.bot, uid, message_text, get_channel_join_bonus_keyboard())
                for uid in batch
            ],
            return_exceptions=False
        )

        success_count += sum(results)
        fail_count += len(results) - sum(results)

        # nghỉ giữa các batch để tránh rate limit
        await asyncio.sleep(SLEEP_BETWEEN)

    await callback.message.answer(
        f"✅ Gửi tin nhắn tham gia channel hoàn tất!\n\n"
        f"📤 Thành công: {success_count}\n"
        f"❌ Thất bại: {fail_count}"
    )

    await callback.answer()

#Callback to check user info
async def callback_admin_check_user_info(callback: CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id

    if user_id != ADMIN_ID:
        await callback.message.answer("❌ Bạn không có quyền truy cập lệnh này.")
        await callback.answer()
        return

    await callback.message.answer("🔍 Vui lòng nhập User ID của người dùng bạn muốn kiểm tra.")
    await callback.answer()
    await state.set_state(SendIdToCheckInfo.user_id)

async def receive_user_id_to_check_info(message: Message, state: FSMContext):
    user_id = message.from_user.id

    if user_id != ADMIN_ID:
        await message.answer("❌ Bạn không có quyền truy cập lệnh này.")
        return

    try:
        target_user_id = int(message.text.strip())
    except ValueError:
        await message.answer("❌ User ID không hợp lệ. Vui lòng nhập lại.")
        return

    user_info = await db.get_user_data(target_user_id)

    bs = await message.bot.get_chat(chat_id=target_user_id)

    if not user_info:
        await message.answer(f"❌ Không tìm thấy thông tin cho User ID {target_user_id}.")
    else:
        response = (
            f"👤 Thông tin người dùng:\n\n"
            f"User ID: {user_info['user_id']}\n"
            f"Tên: {bs.first_name if bs.first_name else ''} {bs.last_name if bs.last_name else ''}\n"
            f"Username: @{bs.username if bs.username else 'Không có'}\n"
            f"Số dư: {user_info['balance']} VND\n"
            f"Ví: {user_info['wallet']}\n"
            f"Ngày tham gia: {user_info['join_date']}\n"
        )
        await message.answer(response)

    await state.clear()

#Callback to add balance to user
async def callback_admin_add_balance_to_user(callback: CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id

    if user_id != ADMIN_ID:
        await callback.message.answer("❌ Bạn không có quyền truy cập lệnh này.")
        await callback.answer()
        return

    await callback.message.answer("Nhập User ID của người dùng bạn muốn cộng tiền.")
    await callback.answer()
    await state.set_state(SendAmountToAdd.user_id)

async def receive_id_to_add_balance(message: Message, state: FSMContext):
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
    await message.answer("Nhập số tiền muốn cộng:")
    await state.set_state(SendAmountToAdd.amount)

async def receive_amount_to_add(message: Message, state: FSMContext):
    user_id = message.from_user.id

    if user_id != ADMIN_ID:
        await message.answer("❌ Bạn không có quyền truy cập lệnh này.")
        return

    data = await state.get_data()
    target_user_id = data.get("user_id")

    if not target_user_id:
        await message.answer("❌ Lỗi nội bộ: Không tìm thấy User ID mục tiêu.")
        return

    try:
        amount = int(message.text.strip())
        if amount <= 0:
            raise ValueError
    except ValueError:
        await message.answer("❌ Số tiền không hợp lệ. Vui lòng nhập lại.")
        return

    user_info = await db.get_user_data(target_user_id)
    if not user_info:
        await message.answer(f"❌ Không tìm thấy thông tin cho User ID {target_user_id}.")
        await state.clear()
        return

    await db.add_balance(target_user_id, amount)

    await message.answer(f"✅ Đã cộng {amount} VND vào User ID {target_user_id}. Số dư mới: {int(user_info['balance']) + amount} VND.")

    await state.clear()

#Callback to send paid content to user
async def callback_admin_send_paid_content_to_user(callback: CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id

    if user_id != ADMIN_ID:
        await callback.message.answer("❌ Bạn không có quyền truy cập lệnh này.")
        await callback.answer()
        return

    await callback.message.answer("🔍 Vui lòng nhập User ID của người dùng bạn muốn gửi nội dung trả phí.")
    await callback.answer()
    await state.set_state(SendPaidContentToUserState.user_id)

async def receive_user_id_for_paid_content(message: Message, state: FSMContext):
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
    await message.answer("✉ Vui lòng nhập nội dung trả phí bạn muốn gửi đến người dùng này.")
    await state.set_state(SendPaidContentToUserState.file_id)

async def receive_file_id_for_paid_content(message: Message, state: FSMContext):
    user_id = message.from_user.id

    if user_id != ADMIN_ID:
        await message.answer("❌ Bạn không có quyền truy cập lệnh này.")
        return

    try:
        file_id = message.photo[-1].file_id
    except ValueError:
        await message.answer("❌ File ID không hợp lệ. Vui lòng nhập lại.")
        return

    await state.update_data(file_id=file_id)
    await message.answer("✉ Vui lòng nhập tin nhắn kèm theo nội dung trả phí.")
    await state.set_state(SendPaidContentToUserState.caption)

async def receive_caption_for_paid_content(message: Message, state: FSMContext):
    user_id = message.from_user.id

    if user_id != ADMIN_ID:
        await message.answer("❌ Bạn không có quyền truy cập lệnh này.")
        return

    await state.update_data(caption=message.text)
    await message.answer("✉ Vui lòng nhập số tiền yêu cầu để truy cập nội dung trả phí.")
    await state.set_state(SendPaidContentToUserState.amount)

async def receive_amount_for_paid_content(message: Message, state: FSMContext):
    user_id = message.from_user.id

    if user_id != ADMIN_ID:
        await message.answer("❌ Bạn không có quyền truy cập lệnh này.")
        return

    amount = int(message.text.strip())

    data = await state.get_data()
    target_user_id = data.get("user_id")
    file_id = data.get("file_id")
    caption = data.get("caption")

    if not target_user_id:
        await message.answer("❌ Lỗi nội bộ: Không tìm thấy User ID mục tiêu.")
        return

    await message.bot.send_paid_media(
        chat_id=target_user_id,
        star_count=amount,
        media=[
            InputPaidMediaPhoto(
                type=InputMediaType.PHOTO,
                media=file_id,
                show_caption_above_media=True
            )
        ],
        caption = caption
    )

    await state.clear()

#Callback to send paid content to all users
async def callback_admin_send_paid_content_to_all(callback: CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id

    if user_id != ADMIN_ID:
        await callback.message.answer("❌ Bạn không có quyền truy cập lệnh này.")
        await callback.answer()
        return

    await callback.message.answer("📸 Vui lòng gửi ảnh cho nội dung trả phí.")
    await callback.answer()
    await state.set_state(SendPaidContentToAllState.file_id)

async def receive_file_id_for_paid_content_all(message: Message, state: FSMContext):
    user_id = message.from_user.id

    if user_id != ADMIN_ID:
        await message.answer("❌ Bạn không có quyền truy cập lệnh này.")
        return

    if not message.photo:
        await message.answer("❌ Vui lòng gửi một ảnh.")
        return

    file_id = message.photo[-1].file_id

    await state.update_data(file_id=file_id)
    await message.answer("✉ Vui lòng nhập tin nhắn kèm theo nội dung trả phí.")
    await state.set_state(SendPaidContentToAllState.caption)

async def receive_caption_for_paid_content_all(message: Message, state: FSMContext):
    user_id = message.from_user.id

    if user_id != ADMIN_ID:
        await message.answer("❌ Bạn không có quyền truy cập lệnh này.")
        return

    await state.update_data(caption=message.text)
    await message.answer("💰 Vui lòng nhập số tiền yêu cầu để truy cập nội dung trả phí.")
    await state.set_state(SendPaidContentToAllState.amount)

async def receive_amount_for_paid_content_all(message: Message, state: FSMContext):
    user_id = message.from_user.id

    if user_id != ADMIN_ID:
        await message.answer("❌ Bạn không có quyền truy cập lệnh này.")
        return

    try:
        amount = int(message.text.strip())
        if amount <= 0:
            raise ValueError
    except ValueError:
        await message.answer("❌ Số tiền không hợp lệ. Vui lòng nhập lại.")
        return

    data = await state.get_data()
    file_id = data.get("file_id")
    caption = data.get("caption")

    if not file_id:
        await message.answer("❌ Lỗi nội bộ: Không tìm thấy file ID.")
        return

    user_ids = await db.get_all_user_ids()

    success_count = 0
    fail_count = 0

    # Chia batch
    for i in range(0, len(user_ids), BATCH_SIZE):
        batch = user_ids[i:i + BATCH_SIZE]

        for uid in batch:
            try:
                await message.bot.send_paid_media(
                    chat_id=uid,
                    star_count=amount,
                    media=[
                        InputPaidMediaPhoto(
                            type=InputMediaType.PHOTO,
                            media=file_id,
                            show_caption_above_media=True
                        )
                    ],
                    caption=caption
                )
                success_count += 1
            except Exception as e:
                fail_count += 1
                print(f"Failed to send to {uid}: {e}")

        # nghỉ giữa các batch để tránh rate limit
        await asyncio.sleep(SLEEP_BETWEEN)

    await message.answer(
        f"✅ Gửi nội dung trả phí hoàn tất!\n\n"
        f"📤 Thành công: {success_count}\n"
        f"❌ Thất bại: {fail_count}"
    )

    await state.clear()
