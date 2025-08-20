from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from config import CHANNEL_USERNAME

def check_sub_kb():
    """Клавиатура для проверки подписки"""
    kb = InlineKeyboardBuilder()
    kb.button(text="✅ Проверить подписку", callback_data="check_sub")
    kb.button(text="📢 Перейти в канал", url=get_channel_url())
    kb.adjust(1)
    return kb.as_markup()

def channel_kb():
    """Клавиатура с кнопкой перехода в канал"""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(
                text="📢 Перейти в канал",
                url=get_channel_url()
            )]
        ]
    )

def get_channel_url() -> str:
    """Получает URL канала"""
    channel = CHANNEL_USERNAME.replace('@', '')
    return f"https://t.me/{channel}"