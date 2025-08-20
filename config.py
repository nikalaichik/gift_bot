import os
from dotenv import load_dotenv

load_dotenv()

# Основные настройки
BOT_TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_USERNAME = os.getenv("CHANNEL_USERNAME")  # Например: @mychannel
ADMINS = [int(x.strip()) for x in os.getenv("ADMINS", "").split(",") if x.strip()]

# Настройки файлов
GIFT_PATH = "gift.pdf"
DB_PATH = "bot.db"
LOGS_DIR = "logs"

# Ограничения
MAX_FILE_SIZE_MB = 50
ALLOWED_FILE_TYPES = [".pdf", ".doc", ".docx", ".zip", ".rar"]

# Проверяем обязательные переменные
if not BOT_TOKEN:
    raise ValueError("❌ BOT_TOKEN не задан в .env файле!")
if not CHANNEL_USERNAME:
    raise ValueError("❌ CHANNEL_USERNAME не задан в .env файле!")
if not ADMINS:
    raise ValueError("❌ ADMINS не заданы в .env файле!")

print(f"✅ Конфигурация загружена. Канал: {CHANNEL_USERNAME}, Админов: {len(ADMINS)}")