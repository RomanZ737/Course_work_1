from datetime import datetime
import logging
import os
import pandas as pd
from typing import Any
import requests
from dotenv import load_dotenv
import json


LOG_FILE_PATH = os.path.join(os.path.dirname(__file__), "../logs/")
DATA_FILE_PATH = os.path.join(os.path.dirname(__file__), "../data/")
USER_SETTINGS_PATH = os.path.join(os.path.dirname(__file__), "../")

#TODO: добавить в логеры для функций названия функций
logger = logging.getLogger("utils")
logger.setLevel(logging.DEBUG)
file_handler = logging.FileHandler(filename=LOG_FILE_PATH + "utils.log", mode="w")
file_formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s: - %(message)s")
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)

# Загрузка переменных из .env-файла
load_dotenv()

def get_human_date(date: str) -> str:
    """Принимает дату в формате DD.MM.YYYY HH:MM:SS,
        возвращает дату в стандартном формате: ДД.ММ.ГГГГ"""
    try:
        dt = datetime.strptime(date, "%d.%m.%Y %H:%M:%S")
        return dt.strftime("%d.%m.%Y")
    except ValueError as e:
        logger.error(f"Ошибка при преобразовании даты: {e}")
        return "Неверный формат даты"


def get_date_period(date: str) -> tuple[datetime, datetime]|str:
    """
    Принимает дату в формате YYYY-MM-DD HH:MM:SS,
    возвращает два объекта datetime в диапазоне:
    start - первая дата месяца
    end - заданная дата "date"
    """
    try:
        date_end = datetime.strptime(date, "%Y-%m-%d %H:%M:%S")
        date_start = date_end.replace(day=1)
        return date_start, date_end
    except ValueError as e:
        logger.error(f"Ошибка: {e}")
        return 'Неверный формат даты'


#TODO: дописать через re поиск разного формата дат
def get_particular_date(date: str) -> datetime|str:
    """
    Принимает строку с датой YYYY-MM-DD HH:MM:SS,
    возвращает объект datetime
    """
    try:
        date = datetime.strptime(date, "%d.%m.%Y %H:%M:%S")
        return date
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
    """
    filepath = DATA_FILE_PATH + 'operations.xlsx'
    data_source = 'xlsx'

    return data_loader(filepath, data_source)


def data_loader(file_path: str ='', data_source: str = 'xlsx') -> list:
    """
    Функция принимает путь к файлу (если данные будут загружаться из файла)
    и источник данных, возвращает список словарей с транзакциями
    """
    if data_source == 'xlsx':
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


def filter_data_by_date_period(list_for_sort: list, date_start: datetime, date_end: datetime) -> list[dict]:
    """
    Принимает список словарей с транзакциями,
    два объекта datetime - начало и конец периода выборки.
    Возвращает список словарей с отфильтрованными данными
    """
    result = []
    try:
        for transaction in list_for_sort:
            if  date_end >= get_particular_date(transaction['Дата операции']) >= date_start:
                result.append(transaction)
        return result
    except KeyError:
        pass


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
    aggregated_dict = {'cards':[], 'top_transactions':[]}
    df = pd.DataFrame(data)
    card_num_aggregated = df.groupby(['Номер карты']).sum()['Сумма платежа'].to_dict()
    for key, value in card_num_aggregated.items():
        aggregated_dict['cards'].append({'last_digits': key[1:],
                                    'total_spent': value,
                                    'cashback': round(value/100, 2)
                                }
                               )

    top_five_aggregated = df.sort_values(by='Сумма платежа', ascending=False,
                                         ignore_index=True).loc[:5, ['Дата операции',
                                                                     'Сумма операции',
                                                                     'Категория',
                                                                     'Описание']]
    for item_num in range(len(top_five_aggregated)):
        date = get_human_date(top_five_aggregated.loc[item_num].to_dict()['Дата операции'])
        amount = top_five_aggregated.loc[item_num].to_dict()['Сумма операции']
        category = top_five_aggregated.loc[item_num].to_dict()['Категория']
        description = top_five_aggregated.loc[item_num].to_dict()['Описание']
        aggregated_dict['top_transactions'].append({"date":date,
                                                    "amount":amount,
                                                    "category":category,
                                                    "description":description})

    return  aggregated_dict

def json_loader(file_path: str) -> Any:
    """
    Функция принимает на вход путь до JSON-файла и возвращает список
    словарей с данными о финансовых транзакциях. Если файл пустой,
    содержит не список или не найден, функция возвращает пустой список.
    """
    logger.info(f"Открываем файл с настройками пользователя {file_path}")
    try:
        with open(file_path, encoding="utf-8") as json_file:
            data = json.load(json_file)
            logger.info(f"Файл {file_path} успешно открыт")
            return data
    except FileNotFoundError as e:
        logger.error(f"Ошибка: {e}")
        print("Ошибка: ", e)
        return []
    except json.JSONDecodeError as e:
        logger.error(f"Ошибка: {e}")
        print("Ошибка: ", e)
        return []
    except TypeError as e:
        logger.error(f"Ошибка: {e}")
        print("Ошибка: ", e)
        return []
    except KeyError as e:
        logger.error(f"Ошибка: {e}")
        print("Ошибка: ", e)
        return []



def exchange_request(user_settings) -> Any:
    """
    Функция выполняет запрос к внешнему API для обмена валют.
    Принимает типы валют из настроек пользователя, запрашивает курсы валют.
    Возвращает словарь с данными курсов валют.
    """
    result_dict = {'user_currencies':[]}
    data = json_loader(USER_SETTINGS_PATH + user_settings)
    user_currencies = data['user_currencies']
    api_token = os.getenv("EXCHANGE_RATES_API_KEY")
    api_reply = []
    for currency in user_currencies:
        url = f"https://api.apilayer.com/exchangerates_data/latest?symbols=RUB&base={currency}"
        headers = {"apikey": api_token}
        response = requests.request("GET", url, headers=headers)
        print(response.json())
        api_reply.append(response.json())
    for reply in api_reply:
        currency = reply['base']
        rate = round(reply['rates']['RUB'], 2)
        result_dict['user_currencies'].append({'currency': currency,
                                               'rate': rate})
    return result_dict

#TODO: удалить перед выгрузкой
if __name__ == "__main__":

    print(exchange_request('user_settings.json'))