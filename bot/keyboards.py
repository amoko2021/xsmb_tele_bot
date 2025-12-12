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
    button = InlineKeyboardBuilder()

    button2 = InlineKeyboardBuilder(
        [
            [InlineKeyboardButton(
                text="DB",
                callback_data=" ",  # Empty callback to make button display-only
            ), InlineKeyboardButton(
                text="12345",
                callback_data=" ",  # Empty callback to make button display-only
            )
            ],
            [InlineKeyboardButton(
                text="G1",
                callback_data=" ",  # Empty callback to make button display-only
            ), InlineKeyboardButton(
                text="12345",
                callback_data=" ",  # Empty callback to make button display-only
            )
            ],
            [InlineKeyboardButton(
                text="G2",
                callback_data=" ",  # Empty callback to make button display-only
            ), InlineKeyboardButton(
                text="12345",
                callback_data=" ",  # Empty callback to make button display-only
            ),InlineKeyboardButton(
                text="12345",
                callback_data=" ",  # Empty callback to make button display-only
            )
            ],
            [InlineKeyboardButton(
                text="G3",
                callback_data=" ",  # Empty callback to make button display-only
            ), InlineKeyboardButton(
                text="12345",
                callback_data=" ",  # Empty callback to make button display-only
            ),InlineKeyboardButton(
                text="12345",
                callback_data=" ",  # Empty callback to make button display-only
            ),InlineKeyboardButton(
                text="G3",
                callback_data=" ",  # Empty callback to make button display-only
            ), InlineKeyboardButton(
                text="12345",
                callback_data=" ",  # Empty callback to make button display-only
            ),InlineKeyboardButton(
                text="12345",
                callback_data=" ",  # Empty callback to make button display-only
            )
            ],
        ]
    )
    
    for prize, numbers in results.items():
        # Add prize name button
        button.add(
            InlineKeyboardButton(
                text=prize,
                callback_data=" ",  # Empty callback to make button display-only
            )
        )
        
        # Add each number button
        for number in numbers:
            button.add(
                InlineKeyboardButton(
                    text=number,
                    callback_data=" ",  # Empty callback to make button display-only
                )
            )
        
        # Adjust layout: prize + all numbers on same row
        button.adjust(1 + len(numbers))
    
    return button2.as_markup()
