import logging

from pathlib import Path
from datetime import datetime
from config import LOGS_DIR

def setup_logger():
    """Настройка системы логирования"""

    # Создаем папку для логов
    Path(LOGS_DIR).mkdir(exist_ok=True)

    # Файлы для логов
    today = datetime.now().strftime("%Y-%m-%d")
    log_file = Path(LOGS_DIR) / f"bot_{today}.log"
    error_file = Path(LOGS_DIR) / f"errors_{today}.log"

    # Настройка корневого логгера
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            # Консольный вывод
            logging.StreamHandler(),
            # Файл с общими логами
            logging.FileHandler(log_file, encoding='utf-8'),
        ]
    )

    # Отдельный обработчик для ошибок
    error_handler = logging.FileHandler(error_file, encoding='utf-8')
    error_handler.setLevel(logging.ERROR)
    error_formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s:%(lineno)d: %(message)s"
    )
    error_handler.setFormatter(error_formatter)

    # Добавляем обработчик ошибок к корневому логгеру
    logging.getLogger().addHandler(error_handler)

    # Настройка логгеров aiogram (уменьшаем детализацию)
    logging.getLogger("aiogram").setLevel(logging.WARNING)
    logging.getLogger("aiogram.dispatcher").setLevel(logging.INFO)

    logger = logging.getLogger(__name__)
    logger.info(f"🔧 Логирование настроено. Файлы: {log_file}, {error_file}")