import json

from src.utils import (exchange_request, filter_data_by_date_period, get_data, get_date_period, get_part_of_the_day,
                       get_user_settings, market_rates_request, sort_data)

# Файл с настройками пользователя
USER_SETTINGS = "user_settings.json"


def main(date: str) -> str:
    """
    Принимает на вход строку с датой и временем в формате YYYY-MM-DD HH:MM:SS
    и возвращающую JSON-ответ со следующими данными:
    - Приветствие в формате "???", где ??? — «Доброе утро» /
    «Добрый день» / «Добрый вечер» / «Доброй ночи»
    в зависимости от текущего времени.
    По каждой карте:
    последние 4 цифры карты;
    общая сумма расходов;
    кешбэк (1 рубль на каждые 100 рублей).
    Топ-5 транзакций по сумме платежа.
    Курс валют.
    Стоимость акций из S&P500.
    """
    result_json = {}  # Словарь с конечными данными ответа

    # Формируем диапазон дат
    date_start, date_end = get_date_period(date)

    # Фильтруем данные по дате
    data_filtered_by_date = filter_data_by_date_period(get_data(), date_start, date_end)

    # Получаем приветствие в зависимости от части дня
    result_json["greeting"] = get_part_of_the_day()

    # Сортируем данные по заданным в условиям
    sorted_data = sort_data(data_filtered_by_date)
    result_json["cards"] = sorted_data["cards"]
    result_json["top_transactions"] = sorted_data["top_transactions"]
    user_settings = get_user_settings(USER_SETTINGS)
    # Получаем данные по курсам валют
    exchange_rates = exchange_request(user_settings["user_settings"])
    result_json["currency_rates"] = exchange_rates["user_currencies"]

    # Получаем данные по стоимости акций
    market_rates = market_rates_request(user_settings["user_stocks"])
    result_json["stock_prices"] = market_rates["stock_prices"]

    return json.dumps(result_json, ensure_ascii=False)
