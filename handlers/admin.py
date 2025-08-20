from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, FSInputFile, Document
from aiogram.fsm.context import FSMContext
from pathlib import Path
from config import ADMINS, GIFT_PATH, ALLOWED_FILE_TYPES, MAX_FILE_SIZE_MB
from states import GiftStates
from keyboards.admin import admin_main_kb, admin_stats_kb
from db.users import get_all_users, get_users_count, log_action
import csv
import os
import logging
from datetime import datetime, timedelta

router = Router()
logger = logging.getLogger(__name__)

def is_admin(user_id: int) -> bool:
    """Проверка на администратора"""
    return user_id in ADMINS

@router.message(F.text == "/admin")
async def admin_menu(message: Message):
    """Админ-панель"""
    if not is_admin(message.from_user.id):
        await message.answer("❌ У вас нет прав доступа к админ-панели")
        return

    users_count = await get_users_count()
    gift_exists = "✅" if Path(GIFT_PATH).exists() else "❌"

    await message.answer(
        f"🛠 <b>Панель администратора</b>\n\n"
        f"👥 Пользователей в базе: <b>{users_count}</b>\n"
        f"🎁 Файл подарка: {gift_exists}\n"
        f"📁 Путь к файлу: <code>{GIFT_PATH}</code>\n\n"
        "Выберите действие:",
        reply_markup=admin_main_kb()
    )

@router.callback_query(F.data == "admin_stats")
async def admin_statistics(callback: CallbackQuery):
    """Статистика"""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Нет доступа", show_alert=True)
        return

    # Получаем статистику
    users_count = await get_users_count()
    users = await get_all_users()

    # Статистика за последние 7 дней
    week_ago = datetime.now() - timedelta(days=7)
    recent_users = [
        u for u in users
        if datetime.fromisoformat(u['created_at']) > week_ago
    ]

    # Статистика за сегодня
    today = datetime.now().date()
    today_users = [
        u for u in users
        if datetime.fromisoformat(u['created_at']).date() == today
    ]

    await callback.message.edit_text(
        f"📊 <b>Статистика бота</b>\n\n"
        f"👥 <b>Всего пользователей:</b> {users_count}\n"
        f"📅 <b>За сегодня:</b> {len(today_users)}\n"
        f"📈 <b>За последние 7 дней:</b> {len(recent_users)}\n\n"
        f"🎁 <b>Файл подарка:</b> {'✅ Доступен' if Path(GIFT_PATH).exists() else '❌ Отсутствует'}\n"
        f"💾 <b>Размер файла:</b> {get_file_size(GIFT_PATH)}\n\n"
        "Выберите действие:",
        reply_markup=admin_stats_kb()
    )

@router.callback_query(F.data == "export_users")
async def export_users(callback: CallbackQuery):
    """Экспорт пользователей в CSV"""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Нет доступа", show_alert=True)
        return

    await callback.answer("📤 Экспортирую данные...", show_alert=False)

    try:
        users = await get_all_users()
        if not users:
            await callback.answer("❌ Нет пользователей для экспорта", show_alert=True)
            return

        # Создаем CSV файл
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"users_export_{timestamp}.csv"

        with open(filename, "w", newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                "user_id", "username", "first_name", "last_name",
                "created_at", "gift_received_at"
            ])

            for user in users:
                writer.writerow([
                    user["user_id"],
                    user["username"] or "",
                    user["first_name"] or "",
                    user["last_name"] or "",
                    user["created_at"],
                    user["gift_received_at"]
                ])

        # Отправляем файл
        await callback.message.answer_document(
            FSInputFile(filename),
            caption=f"📊 Экспорт пользователей\n"
                   f"👥 Всего записей: <b>{len(users)}</b>\n"
                   f"📅 Дата экспорта: <b>{datetime.now().strftime('%d.%m.%Y %H:%M')}</b>"
        )

        # Удаляем временный файл
        os.remove(filename)

        await log_action("users_export", callback.from_user.id, f"Exported {len(users)} users")
        logger.info(f"Админ {callback.from_user.id} экспортировал {len(users)} пользователей")

    except Exception as e:
        logger.error(f"Ошибка при экспорте пользователей: {e}")
        await callback.answer("❌ Ошибка при экспорте", show_alert=True)

@router.callback_query(F.data == "replace_gift")
async def prompt_upload_gift(callback: CallbackQuery, state: FSMContext):
    """Запрос на замену файла подарка"""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Нет доступа", show_alert=True)
        return

    await state.set_state(GiftStates.waiting_for_new_file)

    current_size = get_file_size(GIFT_PATH) if Path(GIFT_PATH).exists() else "Файл отсутствует"
    allowed_types = ", ".join(ALLOWED_FILE_TYPES)

    await callback.message.edit_text(
        f"📎 <b>Замена файла подарка</b>\n\n"
        f"📄 <b>Текущий файл:</b> {current_size}\n\n"
        f"📋 <b>Требования к новому файлу:</b>\n"
        f"• Форматы: {allowed_types}\n"
        f"• Максимальный размер: {MAX_FILE_SIZE_MB} МБ\n\n"
        "📤 Отправьте новый файл:",
        reply_markup=admin_main_kb()
    )

@router.message(GiftStates.waiting_for_new_file, F.document)
async def handle_uploaded_gift(message: Message, state: FSMContext):
    """Обработка загруженного файла подарка"""
    if not is_admin(message.from_user.id):
        return

    document = message.document

    # Проверяем расширение файла
    file_ext = Path(document.file_name).suffix.lower()
    if file_ext not in ALLOWED_FILE_TYPES:
        await message.reply(
            f"❌ Неподдерживаемый формат файла!\n\n"
            f"Разрешены: {', '.join(ALLOWED_FILE_TYPES)}"
        )
        return

    # Проверяем размер файла
    file_size_mb = document.file_size / (1024 * 1024)
    if file_size_mb > MAX_FILE_SIZE_MB:
        await message.reply(
            f"❌ Файл слишком большой!\n\n"
            f"Размер: {file_size_mb:.1f} МБ\n"
            f"Максимум: {MAX_FILE_SIZE_MB} МБ"
        )
        return

    try:
        # Скачиваем файл
        file = await message.bot.get_file(document.file_id)
        file_data = await message.bot.download_file(file.file_path)

        # Создаем резервную копию старого файла
        if Path(GIFT_PATH).exists():
            backup_path = f"{GIFT_PATH}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            Path(GIFT_PATH).rename(backup_path)
            logger.info(f"Создана резервная копия: {backup_path}")

        # Сохраняем новый файл
        with open(GIFT_PATH, "wb") as f:
            f.write(file_data.read())

        await message.reply(
            f"✅ <b>Файл подарка успешно обновлён!</b>\n\n"
            f"📄 Имя файла: <code>{document.file_name}</code>\n"
            f"📊 Размер: <b>{file_size_mb:.1f} МБ</b>\n"
            f"📅 Обновлено: <b>{datetime.now().strftime('%d.%m.%Y %H:%M')}</b>",
            reply_markup=admin_main_kb()
        )

        await log_action("gift_replaced", message.from_user.id,
                        f"New file: {document.file_name} ({file_size_mb:.1f}MB)")
        logger.info(f"Админ {message.from_user.id} заменил файл подарка на {document.file_name}")

    except Exception as e:
        logger.error(f"Ошибка при замене файла подарка: {e}")
        await message.reply("❌ Ошибка при сохранении файла!")

    finally:
        await state.clear()

@router.callback_query(F.data == "back_to_admin")
async def back_to_admin_menu(callback: CallbackQuery):
    """Возврат в главное меню админки"""
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Нет доступа", show_alert=True)
        return

    users_count = await get_users_count()
    gift_exists = "✅" if Path(GIFT_PATH).exists() else "❌"

    await callback.message.edit_text(
        f"🛠 <b>Панель администратора</b>\n\n"
        f"👥 Пользователей в базе: <b>{users_count}</b>\n"
        f"🎁 Файл подарка: {gift_exists}\n"
        f"📁 Путь к файлу: <code>{GIFT_PATH}</code>\n\n"
        "Выберите действие:",
        reply_markup=admin_main_kb()
    )

def get_file_size(file_path: str) -> str:
    """Получает размер файла в читаемом формате"""
    try:
        if not Path(file_path).exists():
            return "❌ Файл отсутствует"

        size_bytes = Path(file_path).stat().st_size

        if size_bytes < 1024:
            return f"{size_bytes} Б"
        elif size_bytes < 1024**2:
            return f"{size_bytes/1024:.1f} КБ"
        elif size_bytes < 1024**3:
            return f"{size_bytes/(1024**2):.1f} МБ"
        else:
            return f"{size_bytes/(1024**3):.1f} ГБ"

    except Exception:
        return "❓ Неизвестно"