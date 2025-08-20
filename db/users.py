import aiosqlite
import logging
from typing import Optional, List, Dict, Any
from datetime import datetime
from config import DB_PATH

logger = logging.getLogger(__name__)

async def has_received_gift(user_id: int) -> bool:
    """Проверяет, получал ли пользователь подарок"""
    try:
        async with aiosqlite.connect(DB_PATH) as db:
            async with db.execute(
                "SELECT 1 FROM users WHERE user_id = ? LIMIT 1",
                (user_id,)
            ) as cursor:
                result = await cursor.fetchone()
                return result is not None
    except Exception as e:
        logger.error(f"Ошибка при проверке пользователя {user_id}: {e}")
        return False

async def save_user(user_id: int, username: Optional[str] = None,
                   first_name: Optional[str] = None, last_name: Optional[str] = None):
    """Сохраняет пользователя в базу данных"""
    try:
        async with aiosqlite.connect(DB_PATH) as db:
            await db.execute("""
                INSERT OR IGNORE INTO users
                (user_id, username, first_name, last_name, created_at, gift_received_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (user_id, username, first_name, last_name, datetime.now(), datetime.now()))

            await db.commit()
            logger.info(f"Пользователь {user_id} ({username}) сохранен в БД")

    except Exception as e:
        logger.error(f"Ошибка при сохранении пользователя {user_id}: {e}")
        raise

async def get_all_users() -> List[Dict[str, Any]]:
    """Получает всех пользователей из базы данных"""
    try:
        async with aiosqlite.connect(DB_PATH) as db:
            async with db.execute("""
                SELECT user_id, username, first_name, last_name,
                       created_at, gift_received_at
                FROM users ORDER BY created_at DESC
            """) as cursor:
                rows = await cursor.fetchall()
                return [
                    {
                        "user_id": row[0],
                        "username": row[1],
                        "first_name": row[2],
                        "last_name": row[3],
                        "created_at": row[4],
                        "gift_received_at": row[5]
                    }
                    for row in rows
                ]
    except Exception as e:
        logger.error(f"Ошибка при получении списка пользователей: {e}")
        return []

async def get_users_count() -> int:
    """Получает количество пользователей"""
    try:
        async with aiosqlite.connect(DB_PATH) as db:
            async with db.execute("SELECT COUNT(*) FROM users") as cursor:
                result = await cursor.fetchone()
                return result[0] if result else 0
    except Exception as e:
        logger.error(f"Ошибка при подсчете пользователей: {e}")
        return 0

async def log_action(action: str, user_id: Optional[int] = None, details: Optional[str] = None):
    """Логирует действие в базу данных"""
    try:
        async with aiosqlite.connect(DB_PATH) as db:
            await db.execute("""
                INSERT INTO stats (action, user_id, details, created_at)
                VALUES (?, ?, ?, ?)
            """, (action, user_id, details, datetime.now()))
            await db.commit()
    except Exception as e:
        logger.error(f"Ошибка при логировании действия {action}: {e}")