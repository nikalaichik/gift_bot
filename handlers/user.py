from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, FSInputFile
from aiogram.enums.chat_member_status import ChatMemberStatus
from keyboards.default import check_sub_kb, channel_kb
from config import CHANNEL_USERNAME, GIFT_PATH
from db.users import has_received_gift, save_user, log_action
from pathlib import Path
import logging

router = Router()
logger = logging.getLogger(__name__)

@router.message(F.text == "/start")
async def cmd_start(message: Message):
    """Обработчик команды /start"""
    user_id = message.from_user.id
    username = message.from_user.username
    first_name = message.from_user.first_name
    last_name = message.from_user.last_name

    # Логируем действие
    await log_action("start_command", user_id, f"@{username}" if username else first_name)

    # Проверяем, получал ли уже подарок
    if await has_received_gift(user_id):
        await message.answer(
            f"👋 <b>Привет, {first_name}!</b>\n\n"
            "Ты уже получал подарок за подписку на наш канал! 🎁\n\n"
            "📢 Следи за обновлениями в канале - там много интересного!",
            reply_markup=channel_kb()
        )
        logger.info(f"Повторное обращение пользователя {user_id} (@{username})")
    else:
        await message.answer(
            f"👋 <b>Привет, {first_name}!</b>\n\n"
            f"🎁 Подпишись на канал <b>{CHANNEL_USERNAME}</b>, чтобы получить ценный подарок!\n\n"
            "📝 <b>Что нужно сделать:</b>\n"
            "1️⃣ Нажми на кнопку «Перейти в канал»\n"
            "2️⃣ Подпишись на канал\n"
            "3️⃣ Вернись сюда и нажми «Проверить подписку»\n\n"
            "⚡️ Подарок будет отправлен автоматически!",
            reply_markup=check_sub_kb()
        )
        logger.info(f"Новый пользователь {user_id} (@{username}) начал взаимодействие")

@router.callback_query(F.data == "check_sub")
async def check_subscription(callback: CallbackQuery):
    """Проверка подписки на канал"""
    user_id = callback.from_user.id
    username = callback.from_user.username
    first_name = callback.from_user.first_name
    last_name = callback.from_user.last_name

    # Показываем индикатор загрузки
    await callback.answer("🔄 Проверяю подписку...", show_alert=False)

    # Проверяем, получал ли уже подарок
    if await has_received_gift(user_id):
        await callback.message.edit_text(
            "✅ <b>Ты уже получал свой подарок!</b> 🎁\n\n"
            "📢 Не забывай следить за обновлениями в нашем канале!",
            reply_markup=channel_kb()
        )
        await log_action("duplicate_attempt", user_id, "Попытка повторного получения")
        return

    try:
        # Проверяем членство в канале
        member = await callback.bot.get_chat_member(CHANNEL_USERNAME, user_id)
        await log_action("subscription_check", user_id, f"Status: {member.status}")

    except Exception as e:
        logger.error(f"Ошибка при проверке подписки пользователя {user_id}: {e}")
        await callback.message.edit_text(
            "❌ <b>Произошла ошибка при проверке подписки</b>\n\n"
            "Попробуйте:\n"
            "• Убедиться, что канал публичный\n"
            "• Повторить попытку через несколько секунд\n"
            "• Обратиться к администратору, если проблема повторяется",
            reply_markup=check_sub_kb()
        )
        await log_action("check_error", user_id, str(e))
        return

    # Проверяем статус пользователя в канале
    if member.status in [ChatMemberStatus.MEMBER, ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.CREATOR]:
        try:
            # Проверяем существование файла подарка
            if not Path(GIFT_PATH).exists():
                await callback.answer("❌ Файл подарка временно недоступен", show_alert=True)
                await log_action("gift_file_missing", user_id, "Gift file not found")
                return

            # Отправляем подарок
            file = FSInputFile(GIFT_PATH)
            await callback.message.answer_document(
                document=file,
                caption=(
                    "🎉 <b>Поздравляем!</b>\n\n"
                    "Вот твой подарок за подписку на канал! 🎁\n\n"
                    "📢 Не забывай следить за новостями в нашем канале - "
                    "там регулярно появляется много полезного контента!"
                )
            )

            # Сохраняем пользователя в базу данных
            await save_user(user_id, username, first_name, last_name)

            # Обновляем сообщение
            await callback.message.edit_text(
                "✅ <b>Спасибо за подписку!</b>\n\n"
                "🎁 Подарок успешно отправлен!\n"
                "📢 Наслаждайся контентом и следи за обновлениями в канале!",
                reply_markup=channel_kb()
            )

            # Логируем успешную выдачу
            await log_action("gift_sent", user_id, f"Gift sent to @{username}")
            logger.info(f"🎁 Подарок выдан пользователю {user_id} (@{username})")

        except Exception as e:
            logger.error(f"Ошибка при отправке подарка пользователю {user_id}: {e}")
            await callback.answer("❌ Ошибка при отправке подарка", show_alert=True)
            await log_action("send_error", user_id, str(e))

    else:
        # Пользователь не подписан
        await callback.message.edit_text(
            f"❌ <b>Ты ещё не подписан на канал!</b>\n\n"
            f"📢 Подпишись на <b>{CHANNEL_USERNAME}</b> и нажми кнопку снова.\n\n"
            "🎁 Сразу после подписки ты получишь свой подарок!",
            reply_markup=check_sub_kb()
        )
        await log_action("not_subscribed", user_id, f"Status: {member.status}")