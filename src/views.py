import json
from idlelib.autocomplete import TRY_A

from src.utils import (get_date_period,
                       filter_data_by_date_period,
                       get_data,
                       sort_data,
                       get_part_of_the_day,
                       exchange_request)


#TODO: при возврате данных функцией необходимо преобразовать данные в json, прописать
def main(date: str) -> dict:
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
    result_json = {}
    date_start, date_end = get_date_period(date)
    data_filtered_by_date = filter_data_by_date_period(get_data(), date_start, date_end)
    sorted_data = sort_data(data_filtered_by_date)
    result_json["greeting"] = get_part_of_the_day()
    result_json["cards"] = sorted_data["cards"]
    result_json["top_transactions"] = sorted_data["top_transactions"]
    exchange_rates = exchange_request('user_settings.json')
    result_json["currency_rates"] = exchange_rates['user_currencies']

    return json.dumps(result_json, ensure_ascii=False)

if __name__ == "__main__":
    print(main('2021-11-29 12:45:44'))