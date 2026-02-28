import pytest
import unittest
import pandas as pd
import os

from unittest.mock import mock_open, patch

from src.utils import (get_human_date,
                       filter_data_by_date_period,
                       get_date_period,
                       data_loader,
                       sort_data,
                       exchange_request,
                       json_loader)


def test_filter_data_by_date_period(input_data_with_transactions,
                                    output_data_for_filter_data_by_date_period) -> None:
    """
    Тестируем функцию filter_data_by_date_period
    и подачу на вход пустого списка
    """
    date_start, date_end = get_date_period("2019-07-09 17:29:40")
    assert (filter_data_by_date_period(input_data_with_transactions, date_start, date_end)
            == output_data_for_filter_data_by_date_period)


@pytest.mark.parametrize(
    "date, expected_result",
    [
        ("11.03.2024 02:26:18", "11.03.2024"),
        ("11.04.2025 02:26:55", "11.04.2025"),
        ("", "Неверный формат даты"),
        ("2025-04-1102:26:18.671407", "Неверный формат даты"),
    ],
)
def test_get_human_date(date: str, expected_result: str) -> None:
    """Функция тестирует get_human_date функцию
    со стандартными и не верными форматами данных"""
    assert get_human_date(date) == expected_result


@patch("src.utils.pd.read_excel")
def test_xlsx_loader(mock_read_excel: unittest.mock.Mock) -> None:
    """
    Тестируем функцию json_loader. Функция принимает на вход
    путь до XLSX-файла и возвращает список словарей с данными
    о финансовых транзакциях. Если файл пустой, содержит не
    список или не найден, функция возвращает пустой список
    """
    mock_df = pd.DataFrame({"existing_col": [1, 2, 3]})
    mock_read_excel.return_value = mock_df
    result_df = pd.DataFrame(data_loader("transactions_excel.xlsx"))
    mock_read_excel.assert_called_once_with("transactions_excel.xlsx")
    expected_df = pd.DataFrame({"existing_col": [1, 2, 3]})
    pd.testing.assert_frame_equal(result_df, expected_df)

#TODO: Дописать Mock
# @pytest.mark.parametrize(
#     "date, expected_result",
#     [
#         ("2024-03-11 02:26:18", "11.03.2024"),
#         ("2025-04-11 02:26:55", "11.04.2025"),
#         ("", 'Неверный формат даты'),
#         ("2025-04-1102:26:18.671407", 'Неверный формат даты'),
#     ],
# )
# def get_date_period(date: str, expected_result: str) -> None:
#     """Функция тестирует get_human_date функцию
#     со стандартными и не верными форматами данных"""
#     assert get_date_period(date) == expected_result

#TODO: Дописать тест функции, которая возвращает объект datetime - get_particular_date

#TODO: дописать тест для функции приветствия "День, утро, вечер...."

def test_sort_data(input_data_with_transactions, output_data_for_sort_data) -> None:
    """
    Тестируем функцию sort_data. Функция сортирует
    данные по следующи признакам:
    По каждой карте:
            - последние 4 цифры карты;
            - общая сумма расходов;
            - кешбэк (1 рубль на каждые 100 рублей).
    Топ-5 транзакций по сумме платежа.
    """
    assert sort_data(input_data_with_transactions) == output_data_for_sort_data


def test_json_loader(data_for_json_file_open: str) -> None:
    """
    Тестируем функцию json_loader. Функция принимает на вход
    путь до JSON-файла и возвращает список словарей с данными
    о финансовых транзакциях. Если файл пустой, содержит не
    список или не найден, функция возвращает пустой список
    """
    mock_open_file = mock_open(read_data=data_for_json_file_open)
    with patch("src.utils.open", mock_open_file):
        result = json_loader("operations.json")
        assert str(result) == data_for_json_file_open.replace('"', "'")
        mock_open_file.assert_called_once_with("operations.json", encoding="utf-8")


# TODO: попробовать использовать два словаря (тот который закаменчен)
@patch("src.utils.requests.request")
def test_exchange_request(mock_requests_get: unittest.mock.Mock) -> None:
    """
    Тестируем функцию обработки суммы транзакции и работу с внешним API
    """
    mock_requests_get.return_value.json.return_value = {
        'success': True, 'timestamp': 1772266087,
        'base': 'USD', 'date': '2026-02-28',
        'rates': {'RUB': 77.186006}},
     # {'success': True, 'timestamp': 1772266087, 'base': 'EUR', 'date': '2026-02-28', 'rates': {'RUB': 91.214408}}
    assert exchange_request('user_settings.json') == {
        'user_currencies': [{'currency': 'USD', 'rate': 77.19},
                            {'currency': 'USD', 'rate': 77.19}]
    }

    api_token = os.getenv("EXCHANGE_RATES_API_KEY")
    # api_reply = []
    # for currency in user_currencies:
    url = f"https://api.apilayer.com/exchangerates_data/latest?symbols=RUB&base=EUR"
    headers = {"apikey": api_token}
    mock_requests_get.assert_called_with("GET", url, headers=headers)
