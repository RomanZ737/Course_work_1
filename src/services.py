import json
import logging
import os
import re
from typing import Any, Optional

from src.utils import get_data

# Путь к папке с лог-файлами
LOG_FILE_PATH = os.path.join(os.path.dirname(__file__), "../logs/")

logger = logging.getLogger("services")
logger.setLevel(logging.DEBUG)
file_handler = logging.FileHandler(filename=LOG_FILE_PATH + "services.log", mode="w")
file_formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s: - %(message)s")
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)


def simple_text_search(search_line: str, data: Optional[list[dict[str, Any]]] = None) -> str:
    """
    Принимает строку для поиска, возвращается JSON-ответ со всеми транзакциями,
    содержащими запрос в описании или категории.
    Если данные не переданы функции,
    по умолчанию берутся данные из фала: /data/operations.xlsx
    """

    if data is None:
        data = get_data()
    results = []
    for transaction in data:
        try:
            pattern = re.compile(search_line, flags=re.IGNORECASE)
            if pattern.search(transaction["Категория"]) or pattern.search(transaction["Описание"]):
                results.append(transaction)
        except KeyError as e:
            logger.error(f"Ошибка данных {e}")
            pass
        except TypeError as e:
            logger.error(f"Ошибка данных {e}\n" f"Строка: {transaction}")
            pass
    return json.dumps(results, ensure_ascii=False)
