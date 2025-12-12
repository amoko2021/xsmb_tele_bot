from aiogram.types import InlineKeyboardButton, KeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder
import os
from dotenv import load_dotenv

load_dotenv()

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
