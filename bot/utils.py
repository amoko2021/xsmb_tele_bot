import os
import requests
from datetime import datetime, time
from zoneinfo import ZoneInfo
from aiogram.exceptions import TelegramForbiddenError, TelegramBadRequest
import aiohttp

VN_TZ = ZoneInfo("Asia/Ho_Chi_Minh")


async def get_results_v2():
    results_url = os.getenv("RESULT_URL_V2")

    try:
        response = requests.get(results_url)

        if response.status_code == 200:
            data = response.json()
            results = data["results"]
            date = data["time"]

            message = f"📅 <b>Kết quả xổ số ngày {date}</b>\n\n"
            message += "<pre>\n"
            message += "┌──────┬───────────────────────────┐\n"
            message += "│ Giải │ Số trúng                  │\n"
            message += "├──────┼───────────────────────────┤\n"

            for prize, numbers in results.items():
                formatted_numbers = ", ".join(number[-2:] for number in numbers)
                message += f"│ {prize:<4} │ {formatted_numbers:<25} │\n"

            message += "└──────┴───────────────────────────┘\n"
            message += "</pre>"
            return message

        else:
            return "Không thể lấy dữ liệu, vui lòng thử lại sau."

    except Exception as e:
        return f"Lỗi khi lấy dữ liệu: {e}"

async def get_xsmb_data():
    results_url = os.getenv("RESULT_URL_V2")

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(results_url, timeout=10) as resp:
                if resp.status != 200:
                    return {}, ""
                data = await resp.json()
                return data.get("results", {}), data.get("time", "")
    except Exception:
        return {}, ""


def is_guess_time_over() -> bool:
    now_vn = datetime.now(VN_TZ)
    return now_vn.hour >= 18

async def validate_wallet_input(text: str) -> bool:
    parts = [p.strip() for p in text.split("-")]

    # Phải có đúng 3 phần
    if len(parts) != 3:
        return False

    name, account_number, bank = parts

    # Tên chủ tài khoản: chỉ chữ + khoảng trắng
    if not name or not name.replace(" ", "").isalpha():
        return False

    # Số tài khoản: chỉ số
    if not account_number.isdigit():
        return False

    # Ngân hàng: chỉ chữ + khoảng trắng
    if not bank or not bank.replace(" ", "").isalpha():
        return False

    return True

def parse_withdraw_callback(data: str) -> tuple[int, int]:
    try:
        parts = data.split("_")
        return int(parts[-2]), int(parts[-1])
    except (ValueError, IndexError):
        raise ValueError("Invalid withdraw callback data")

async def _send_message(bot, uid, text):
    try:
        await bot.send_message(chat_id=uid, text=text)
        return True
    except (TelegramForbiddenError, TelegramBadRequest):
        # user block bot / chat không tồn tại
        return False
    except Exception:
        return False

async def _send_channel_join_message(bot, uid, text, keyboard):
    try:
        await bot.send_message(chat_id=uid, text=text, reply_markup=keyboard, parse_mode="HTML")
        return True
    except (TelegramForbiddenError, TelegramBadRequest):
        # user block bot / chat không tồn tại
        return False
    except Exception:
        return False
