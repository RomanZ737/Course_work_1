import json
import logging
import os
import re
import time
from datetime import datetime
from functools import wraps
from typing import Any, Callable, Optional

import pandas as pd
import requests
from dotenv import load_dotenv

# Путь к папке с лог-файлами
LOG_FILE_PATH = os.path.join(os.path.dirname(__file__), "../logs/")

# Путь к папке с файлами данных
DATA_FILE_PATH = os.path.join(os.path.dirname(__file__), "../data/")

# Путь к папке с файлом пользовательских настроек
USER_SETTINGS_PATH = os.path.join(os.path.dirname(__file__), "../")

# Название файла с данными
data_file_name = "operations.xlsx"

DEFAULT_REPORT_FILENAME = "report.txt"

#  Вид источника данных
data_source = "xlsx"

logger = logging.getLogger("utils")
logger.setLevel(logging.DEBUG)
file_handler = logging.FileHandler(filename=LOG_FILE_PATH + "utils.log", mode="w")
file_formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s: - %(message)s")
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)

# Загрузка переменных из .env-файла
load_dotenv()

# регулярные выражения для различных форматов дат
patterns = [
    re.compile(r"(\d{2})/(\d{2})/(\d{4}) "),  # Формат DD/MM/YYYY
    re.compile(r"(\d{2})-(\d{2})-(\d{4})"),  # Формат DD-MM-YYYY
    re.compile(r"(\d{2}).(\d{2}).(\d{4})"),  # Формат DD.MM.YYYY
    re.compile(r"(\d{4}).(\d{2}).(\d{2})"),  # Формат YYYY.MM.DD
    re.compile(r"(\d{4})/(\d{2})/(\d{2})"),  # Формат YYYY/MM/DD
    re.compile(r"(\d{4})-(\d{2})-(\d{2})"),  # Формат YYYY-MM-DD
]

# 2025.05.11T02:26:18


def normalize_date(date_str: str) -> str:
    """
    Функция принимает сроку с датой,
    сравнивает с доступными потернами и возвращает преобразованную строку
    в формате DD.MM.YYYY
    """
    for pattern in patterns:
        match = pattern.search(date_str)
        if match:
            if pattern.pattern == r"(\d{2})/(\d{2})/(\d{4})":  # DD/MM/YYYY -> DD.MM.YYYY
                return f"{match.group(1)}.{match.group(2)}.{match.group(3)}"
            if pattern.pattern == r"(\d{2})-(\d{2})-(\d{4})":  # DD-MM-YYYY -> DD.MM.YYYY
                return f"{match.group(1)}.{match.group(2)}.{match.group(3)}"
            if pattern.pattern == r"(\d{2}).(\d{2}).(\d{4})":  # DD.MM.YYYY -> DD.MM.YYYY
                return f"{match.group(1)}.{match.group(2)}.{match.group(3)}"
            if pattern.pattern == r"(\d{4}).(\d{2}).(\d{2})":  # YYY.MM.DD -> DD.MM.YYYY
                return f"{match.group(3)}.{match.group(2)}.{match.group(1)}"
            if pattern.pattern == r"(\d{4})/(\d{2})/(\d{2})":  # YYY/MM/DD -> DD.MM.YYYY
                return f"{match.group(3)}.{match.group(2)}.{match.group(1)}"
            if pattern.pattern == r"(\d{4})-(\d{2})-(\d{2})":  # YYY-MM-DD -> DD.MM.YYYY
                return f"{match.group(3)}.{match.group(2)}.{match.group(1)}"

    return "Формат даты неизвестен"


def get_human_date(date: str) -> str:
    """Принимает дату в формате DD.MM.YYYY HH:MM:SS,
    возвращает дату в стандартном формате: ДД.ММ.ГГГГ"""
    date = normalize_date(date)
    try:
        dt = datetime.strptime(date, "%d.%m.%Y")
        return dt.strftime("%d.%m.%Y")
    except ValueError as e:
        logger.error(f"Ошибка при преобразовании даты: {e}")
        return "Неверный формат даты"


def get_date_period(date: str) -> tuple[datetime, datetime] | str:
    """
    Принимает дату в формате YYYY-MM-DD HH:MM:SS,
    возвращает два объекта datetime в диапазоне:
    start - первая дата месяца
    end - заданная дата "date"
    """
    date = normalize_date(date)
    try:
        date_end = datetime.strptime(date, "%d.%m.%Y")
        date_start = date_end.replace(day=1)
        return date_start, date_end
    except ValueError as e:
        logger.error(f"Ошибка get_date_period: {e}")
        return "Неверный формат даты"


def get_particular_date(date: str) -> Any:
    """
    Принимает строку с датой DD-MM-YYYY HH:MM:SS,
    возвращает объект datetime
    """
    try:
        parsed_date = datetime.strptime(normalize_date(date), "%d.%m.%Y")
        return parsed_date
    except ValueError as e:
        logger.error(f"Ошибка: {e}")
        return "Неверный формат даты"


def get_part_of_the_day() -> str:
    """
    Функция ничего не принимает,
    возвращает приветствие соответственно части дня
    """
    hour = datetime.now().hour
    if 6 <= hour < 12:
        return "Доброе утро"
    elif 12 <= hour < 18:
        return "Добрый день"
    elif 18 <= hour < 23:
        return "Добрый вечер"
    else:
        return "Доброй ночи"


def get_data() -> list[dict]:
    """
    На вход ничего не принимает,
    возвращает список словарей с данными транзакций
    Переменные пути файли и вида источника данных заданы в шапке модуля
    """
    return data_loader(DATA_FILE_PATH + data_file_name, data_source)


def data_loader(file_path: str = "", data_source: str = "xlsx") -> list:
    """
    Функция принимает путь к файлу (если данные будут загружаться из файла)
    и источник данных, возвращает список словарей с транзакциями
    """
    if data_source == "xlsx":
        logger.info(f"Открываем файл XLSX с транзакциями {file_path}")
        try:
            excel_data = pd.read_excel(file_path)
            logger.info(f"Файл XLSX {file_path} успешно открыт")
        except FileNotFoundError as e:
            logger.error(f"Ошибка: {e}")
            return []
        except TypeError as e:
            logger.error(f"Ошибка: {e}")
            return []
        except Exception as e:
            logger.error(f"Ошибка: {e}")
            return []
        return excel_data.to_dict("records")
    else:
        return []


def filter_data_by_date_period(list_for_sort: list, date_start: datetime, date_end: datetime) -> list[dict]:
    """
    Принимает список словарей с транзакциями,
    два объекта datetime - начало и конец периода выборки.
    Возвращает список словарей с отфильтрованными данными
    """
    result = []
    for transaction in list_for_sort:
        try:
            transaction_date = get_particular_date(transaction["Дата операции"])
            if date_end >= transaction_date >= date_start:
                result.append(transaction)
        except KeyError:
            continue
    return result


def sort_data(data: list[dict]) -> dict:
    """
    Функция принимает список словарей с транзакциями, преобразует данные в DataFrame
    Возвращает:
        По каждой карте:
            - последние 4 цифры карты;
            - общая сумма расходов;
            - кешбэк (1 рубль на каждые 100 рублей).
        Топ-5 транзакций по сумме платежа.
    """
    aggregated_dict: dict[str, list] = {"cards": [], "top_transactions": []}
    df = pd.DataFrame(data)
    card_num_aggregated = df.groupby(["Номер карты"]).sum()["Сумма платежа"].to_dict()
    for key, value in card_num_aggregated.items():
        key_str = str(key)
        aggregated_dict["cards"].append(
            {"last_digits": key_str[1:], "total_spent": round(value, 2), "cashback": round(value / 100, 2)}
        )

    top_five_aggregated = df.sort_values(by="Сумма платежа", ascending=False, ignore_index=True).loc[
        :5, ["Дата операции", "Сумма операции", "Категория", "Описание"]
    ]
    for item_num in range(len(top_five_aggregated)):
        date = get_human_date(top_five_aggregated.loc[item_num].to_dict()["Дата операции"])
        amount = top_five_aggregated.loc[item_num].to_dict()["Сумма операции"]
        category = top_five_aggregated.loc[item_num].to_dict()["Категория"]
        description = top_five_aggregated.loc[item_num].to_dict()["Описание"]
        aggregated_dict["top_transactions"].append(
            {"date": date, "amount": amount, "category": category, "description": description}
        )

    return aggregated_dict


def get_user_settings(file_name: str) -> dict[str, Any]:
    """
    Функция принимает на вход путь до JSON-файла и возвращает список
    словарей с данными о финансовых транзакциях. Если файл пустой,
    содержит не список или не найден, функция возвращает пустой список.
    """
    logger.info(f"Открываем файл с настройками пользователя {file_name}")
    try:
        with open(USER_SETTINGS_PATH + file_name, encoding="utf-8") as json_file:
            data: dict[str, Any] = json.load(json_file)
            logger.info(f"Файл {file_name} успешно открыт")
            return data
    except FileNotFoundError as e:
        logger.error(f"Ошибка: {e}")
        print("Ошибка: ", e)
        return {}
    except json.JSONDecodeError as e:
        logger.error(f"Ошибка: {e}")
        print("Ошибка: ", e)
        return {}
    except TypeError as e:
        logger.error(f"Ошибка: {e}")
        print("Ошибка: ", e)
        return {}
    except KeyError as e:
        logger.error(f"Ошибка: {e}")
        print("Ошибка: ", e)
        return {}


def exchange_request(currencies_list: list) -> dict[str, Any]:
    """
    Функция выполняет запрос к внешнему API для обмена валют.
    Принимает типы валют из настроек пользователя, запрашивает курсы валют.
    Возвращает словарь с данными курсов валют.
    """
    result_dict: dict[str, list[dict[str, Any]]] = {"user_currencies": []}
    try:
        api_token = os.getenv("EXCHANGE_RATES_API_KEY")
        api_reply = []
        for currency in currencies_list:
            url = f"https://api.apilayer.com/exchangerates_data/latest?symbols=RUB&base={currency}"
            headers = {"apikey": api_token}
            response = requests.request("GET", url, headers=headers)
            api_reply.append(response.json())
        for reply in api_reply:
            currency = reply["base"]
            rate = round(reply["rates"]["RUB"], 2)
            result_dict["user_currencies"].append({"currency": currency, "rate": rate})
        return result_dict
    except Exception as e:
        logger.error(f"Ошибка запроса данных API exchange_request {e}")
        return result_dict


def market_rates_request(user_stock_list: list) -> dict:
    """
    Функция выполняет запрос к внешнему API для определения стоимости акций.
    Принимает названия акций из настроек пользователя, запрашивает их стоимость.
    Возвращает словарь с данными стоимости акций.
    """
    result_dict: dict[str, list[dict[str, Any]]] = {"stock_prices": []}
    try:
        api_token = os.getenv("MARKET_RATES_API_KEY")
        api_reply = []
        for stock in user_stock_list:
            url = f"https://api.api-ninjas.com/v1/stockprice?ticker={stock}"
            headers = {"X-Api-Key": api_token}
            response = requests.request("GET", url, headers=headers)
            api_reply.append(response.json())
            time.sleep(2)
        for reply in api_reply:
            stock = reply["ticker"]
            price = round(reply["price"], 2)
            result_dict["stock_prices"].append({"stock": stock, "price": price})
        return result_dict
    except Exception as e:
        logger.error(f"Ошибка запроса данных API market_rates_request {e}")
        return result_dict


def log_decorator(filename: Optional[str] = None) -> Callable:
    """Декоратор, автоматически записывает результаты выполнения функции
    или возникшие ошибки"""

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def inner(*args: Any, **kwargs: Any) -> Any:
            try:
                result = func(*args, **kwargs)
                if filename:
                    with open(LOG_FILE_PATH + filename, "a") as file:
                        file.write(result.to_string())
                else:
                    with open(LOG_FILE_PATH + DEFAULT_REPORT_FILENAME, "a") as file:
                        file.write(result.to_string())
                return result
            except Exception as e:
                log_message = f"{func}  error: {e}. Inputs: {args}{kwargs}\n\n"
                if filename:
                    with open(LOG_FILE_PATH + filename, "a") as file:
                        file.write(log_message)
                else:
                    with open(LOG_FILE_PATH + DEFAULT_REPORT_FILENAME, "a") as file:
                        file.write(log_message)
                raise Exception(log_message)

        return inner

    return decorator
