import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from config import BOT_TOKEN
from db import init_db
from handlers import user, admin
from logs.logger import setup_logger

async def main():
    """Главная функция для запуска бота"""
    # Настраиваем логирование
    setup_logger()
    logger = logging.getLogger(__name__)

    logger.info("🚀 Запуск бота...")

    # Инициализируем базу данных
    await init_db()

    # Создаем объекты бота и диспетчера
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    dp = Dispatcher()

    # Подключаем роутеры
    dp.include_router(user.router)
    dp.include_router(admin.router)

    try:
        logger.info("✅ Бот запущен и готов к работе!")
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"❌ Ошибка при запуске бота: {e}")
    finally:
        await bot.session.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("🛑 Бот остановлен пользователем")