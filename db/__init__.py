import aiosqlite
import logging
from pathlib import Path
from config import DB_PATH

logger = logging.getLogger(__name__)

async def init_db():
    """Инициализация базы данных"""
    try:
        # Создаем директорию для БД если не существует
        Path(DB_PATH).parent.mkdir(exist_ok=True)

        async with aiosqlite.connect(DB_PATH) as db:
            # Создаем таблицу пользователей
            await db.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    first_name TEXT,
                    last_name TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    gift_received_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Создаем таблицу для статистики
            await db.execute("""
                CREATE TABLE IF NOT EXISTS stats (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    action TEXT NOT NULL,
                    user_id INTEGER,
                    details TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Создаем индексы для оптимизации
            await db.execute("CREATE INDEX IF NOT EXISTS idx_users_user_id ON users(user_id)")
            await db.execute("CREATE INDEX IF NOT EXISTS idx_stats_action ON stats(action)")
            await db.execute("CREATE INDEX IF NOT EXISTS idx_stats_user_id ON stats(user_id)")

            await db.commit()

        logger.info("✅ База данных успешно инициализирована")

    except Exception as e:
        logger.error(f"❌ Ошибка при инициализации БД: {e}")
        raise