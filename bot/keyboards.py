from aiogram.types import InlineKeyboardButton, KeyboardButton, WebAppInfo
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder
import os
from dotenv import load_dotenv
from bot.localization import _user

load_dotenv()

PAGE_SIZE = 20
MAX_NUMBER = 100


def get_start_keyboard(id: str):
    button = InlineKeyboardBuilder()
    button.add(
        InlineKeyboardButton(
            text="Tham gia channel để sử dụng bot",
            url="https://t.me/lamgiau_online",
        )
    )
    button.add(
        InlineKeyboardButton(
            text="Check",
            callback_data=f"check_channel:{id}",
        )
    )
    button.adjust(1)
    return button.as_markup()


def get_channel_join_bonus_keyboard():
    button = InlineKeyboardBuilder()
    button.add(
        InlineKeyboardButton(
            text="Tham gia channel",
            url="https://t.me/lamgiau_online",
        )
    )
    button.add(
        InlineKeyboardButton(
            text="Kiểm tra đã tham gia",
            callback_data="check_join_bonus",
        )
    )
    button.adjust(1)
    return button.as_markup()


def get_results_keyboard(results: dict):
    """Create inline keyboard from lottery results

    Each row contains: prize name + all numbers for that prize as buttons
    e.g., Row 1: [ĐB] [52668]
          Row 2: [G1] [63189]
          Row 3: [G2] [48437] [50331]

    Args:
        results: dict with prize names as keys and list of numbers as values
                e.g., {"ĐB": ["52668"], "G1": ["63189"], "G2": ["48437", "50331"], ...}

    Returns:
        Inline keyboard markup with buttons for each prize and its numbers
    """

    markup = []

    for prize, numbers in results.items():
        row_list = []
        # # Add prize name button
        # row_list.append(
        #     InlineKeyboardButton(
        #         text=prize,
        #         callback_data=" ",  # Empty callback to make button display-only
        #     )
        # )

        # Add each number button
        if len(numbers) == 6:
            for i in range(3):
                number = numbers[i]
                row_list.append(
                    InlineKeyboardButton(
                        text=number,
                        callback_data=" ",
                    )
                )
            markup.append(row_list)
            row_list = []
            for i in range(3, 6):
                number = numbers[i]
                row_list.append(
                    InlineKeyboardButton(
                        text=number,
                        callback_data=" ",
                    )
                )
        else:
            for number in numbers:
                if prize == "ĐB":
                    row_list.append(
                        InlineKeyboardButton(
                            text=f"🎉{number}🎉",
                            callback_data=" ",
                        )
                    )
                else:
                    row_list.append(
                        InlineKeyboardButton(
                            text=number,
                            callback_data=" ",
                        )
                    )
        markup.append(row_list)

    button = InlineKeyboardBuilder(markup=markup)

    return button.as_markup()


def get_capcha_keyboard(link: str):
    button = InlineKeyboardBuilder()
    button.add(
        InlineKeyboardButton(
            text="✅Xác thực ngay",
            url=link,
        ),
        # InlineKeyboardButton(
        #     text="Tham gia channel để nhận thông báo",
        #     url="https://t.me/lamgiau_online",
        # ),
        # InlineKeyboardButton(
        #     text="Kênh trả thưởng",
        #     url="https://t.me/trathuongonline",
        # ),
        # InlineKeyboardButton(
        #     text="🎁Nhận thưởng",
        #     web_app=WebAppInfo(url="https://tele-web-app-production-81db.up.railway.app"),
        # ),
    )
    button.adjust(1)
    return button.as_markup()


def get_reply_keyboard():
    layout = []

    layout.append([KeyboardButton(text="Tài khoản")])
    layout.append(
        [KeyboardButton(text="🎯 Xổ số hôm nay"), KeyboardButton(text="🎁Dự đoán XSMB")]
    )
    layout.append([KeyboardButton(text="Mời bạn bè nhận thưởng"), KeyboardButton(text="⚙️ Cài đặt")])
    button = ReplyKeyboardBuilder(markup=layout)

    return button.as_markup(
        resize_keyboard=True,
    )


def get_change_wallet_keyboard():
    button = InlineKeyboardBuilder()
    button.add(
        InlineKeyboardButton(
            text="Thay đổi ví nhận thưởng",
            callback_data="change_wallet",
        ),
        InlineKeyboardButton(
            text="Rút tiền",
            callback_data="withdraw",
        ),
    )
    button.adjust(1)
    return button.as_markup()


def get_settings_keyboard(user_id: int):
    button = InlineKeyboardBuilder()
    button.add(
        InlineKeyboardButton(
            text="Language",
            callback_data="settings_language",
        ),
    )
    button.adjust(1)
    return button.as_markup()


def get_language_keyboard(user_id: int):
    button = InlineKeyboardBuilder()
    button.add(
        InlineKeyboardButton(
            text="vi",
            callback_data="lang_vi",
        )
    )
    button.add(
        InlineKeyboardButton(
            text="en",
            callback_data="lang_en",
        )
    )
    return button.as_markup()


def get_guess_number_keyboard(page: int = 0, selected: str | None = None):
    kb = InlineKeyboardBuilder()

    start = page * PAGE_SIZE
    end = min(start + PAGE_SIZE, MAX_NUMBER)

    # Nút số
    for i in range(start, end):
        num = f"{i:02d}"
        text = f"✅ {num}" if selected == num else num

        kb.button(text=text, callback_data=f"guess_pick_{num}")

    kb.adjust(4)

    # Navigation + Confirm
    nav_row = []

    if page > 0:
        nav_row.append(
            InlineKeyboardButton(text="◀ Trước", callback_data=f"guess_page_{page - 1}")
        )

    nav_row.append(
        InlineKeyboardButton(text="✅ Xác nhận", callback_data="guess_confirm")
    )

    if end < MAX_NUMBER:
        nav_row.append(
            InlineKeyboardButton(text="Sau ▶", callback_data=f"guess_page_{page + 1}")
        )

    kb.row(*nav_row)

    return kb.as_markup()


def get_amount_withdraw_keyboard(selected: int | None = None):
    kb = InlineKeyboardBuilder()

    for amt in [10, 20, 50, 100]:
        kb.button(
            text=f"✅ {amt}.000 VNĐ" if amt == selected else f"{amt}.000 VNĐ",
            callback_data=f"withdraw_pick_{amt}",
        )

    kb.button(text="Xác nhận", callback_data="withdraw_confirm")
    kb.adjust(2, 2, 1)

    return kb.as_markup()


def get_admin_confirm_pay_keyboard(user_id: int, withdraw_id: int):
    kb = InlineKeyboardBuilder()

    kb.button(
        text="Xác nhận đã trả tiền",
        callback_data=f"admin_withdraw_confirm_to_{user_id}_{withdraw_id}",
    )
    kb.button(
        text="Từ chối",
        callback_data=f"admin_withdraw_decline_{user_id}_{withdraw_id}",
    )
    kb.button(
        text="Từ chối với lý do bảo mật",
        callback_data=f"admin_withdraw_decline_privacy_{user_id}_{withdraw_id}",
    )
    kb.adjust(1)

    return kb.as_markup()

def get_admin_manager_keyboard():
    kb = InlineKeyboardBuilder()

    kb.button(
        text="Gửi tin nhắn đến người dùng",
        callback_data="admin_send_message_to_user",
    )
    kb.button(
        text="Thống kê người dùng",
        callback_data="admin_user_statistics",
    )
    kb.button(
        text="Gửi broadcast",
        callback_data="admin_broadcast_message",
    )
    kb.button(
        text="Kiểm tra thông tin user",
        callback_data="admin_check_user_info",
    )
    kb.button(
        text="Cộng tiền",
        callback_data="admin_add_balance_to_user",
    )
    kb.button(
        text="Paid content",
        callback_data="admin_send_paid_content_to_user",
    )
    kb.button(
        text="Paid content to all",
        callback_data="admin_send_paid_content_to_all",
    )
    kb.button(
        text="Gửi tin nhắn tham gia channel",
        callback_data="admin_send_channel_join_message",
    )
    kb.button(
        text="Admin Web Dashboard",
        url=os.getenv("ADMIN_DASHBOARD_URL", "https://server-capcha-production.up.railway.app/admin?token=ahihi123")
    )
    kb.adjust(2)

    return kb.as_markup()


def get_webapp_keyboard(url: str, text: str = "Open WebApp"):
    kb = InlineKeyboardBuilder()
    kb.add(
        InlineKeyboardButton(
            text=text,
            web_app=WebAppInfo(url=url),
        ),
        InlineKeyboardButton(
            text="Tham gia channel",
            url="https://t.me/lamgiau_online",
        ),
        InlineKeyboardButton(
            text="Kênh trả thưởng",
            url="https://t.me/trathuongonline",
        ),
    )
    kb.adjust(1)
    return kb.as_markup()
