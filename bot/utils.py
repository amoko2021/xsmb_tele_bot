import os
import requests
from datetime import datetime, time
from zoneinfo import ZoneInfo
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

async def get_results_json():
    results_url = os.getenv("RESULT_URL_V2")

    if not results_url:
        return {}

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(results_url, timeout=10) as resp:
                if resp.status != 200:
                    return {}
                data = await resp.json()
                return data.get("results", {})
    except Exception as e:
        return {}


async def get_date():
    results_url = os.getenv("RESULT_URL_V2")

    if not results_url:
        return ""

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(results_url, timeout=10) as resp:
                if resp.status != 200:
                    return ""
                data = await resp.json()
                return data.get("time", "")
    except Exception:
        return ""


def is_guess_time_over() -> bool:
    now_vn = datetime.now(VN_TZ)
    return now_vn.hour >= 18
