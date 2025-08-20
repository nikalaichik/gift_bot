from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def admin_main_kb():
    """Главная клавиатура админ-панели"""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="📊 Статистика", callback_data="admin_stats"),
                InlineKeyboardButton(text="📤 Экспорт пользователей", callback_data="export_users")
            ],
            [
                InlineKeyboardButton(text="📎 Заменить подарок", callback_data="replace_gift")
            ]
        ]
    )

def admin_stats_kb():
    """Клавиатура для раздела статистики"""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="📤 Экспорт пользователей", callback_data="export_users"),
                InlineKeyboardButton(text="🔄 Обновить", callback_data="admin_stats")
            ],
            [
                InlineKeyboardButton(text="⬅️ Назад", callback_data="back_to_admin")
            ]
        ]
    )