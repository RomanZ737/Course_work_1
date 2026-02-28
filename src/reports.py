import logging
import os
from typing import Optional
import pandas as pd
from utils import get_data, log_decorator
from datetime import datetime, timedelta

# Путь к папке с лог-файлами
LOG_FILE_PATH = os.path.join(os.path.dirname(__file__), "../logs/")

logger = logging.getLogger("reports")
logger.setLevel(logging.DEBUG)
file_handler = logging.FileHandler(filename=LOG_FILE_PATH + "reports.log", mode="w")
file_formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s: - %(message)s")
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)


@log_decorator('test___.txt')
def spending_by_category(transactions: pd.DataFrame,
                         category: str, date: Optional[str] = None) -> pd.DataFrame:
    """
    Функция принимает на вход:
        - датафрейм с транзакциями,
        - название категории,
        - опциональную дату (%d.%m.%YYYY)
    Возвращает траты по заданной категории за последние три месяца (от переданной даты)
    """
    transactions['Дата операции'] = pd.to_datetime(transactions['Дата операции'], dayfirst=True)
    if date is not None:
        date_end = datetime.strptime(date, "%d.%m.%Y")
    else:
        date_end = datetime.now()
    three_months_ago = date_end - pd.DateOffset(months=3)
    filtered_by_date_range = transactions[(transactions['Дата операции'] >= three_months_ago)
                               & (transactions['Дата операции'] <= date_end)]
    filtered_by_category = filtered_by_date_range[filtered_by_date_range['Категория'] == category]

    return filtered_by_category

if __name__ == "__main__":
    transactions = pd.DataFrame(get_data())
    spending_by_category(transactions,
                    'Каршеринг', '28.02.2022')