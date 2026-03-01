import os
import unittest
from datetime import datetime
from unittest.mock import mock_open, patch

import pandas as pd
import pytest
from freezegun import freeze_time

from src.utils import (USER_SETTINGS_PATH, data_loader, exchange_request, filter_data_by_date_period, get_date_period,
                       get_human_date, get_part_of_the_day, get_particular_date, get_user_settings,
                       market_rates_request, normalize_date, sort_data)


def test_filter_data_by_date_period(
    input_data_with_transactions: list, output_data_for_filter_data_by_date_period: str
) -> None:
    """
    Тестируем функцию filter_data_by_date_period
    и подачу на вход пустого списка
    """
    date_start, date_end = get_date_period("2019-07-09 17:29:40")
    assert (
        filter_data_by_date_period(input_data_with_transactions, date_start, date_end)
        == output_data_for_filter_data_by_date_period
    )


@pytest.mark.parametrize(
    "date, expected_result",
    [
        ("11.03.2024 02:26:18", "11.03.2024"),
        ("11.04.2025 02:26:55", "11.04.2025"),
        ("", "Неверный формат даты"),
        ("2025-04-1102:26:18.671407", "25.04.1102"),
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


@pytest.mark.parametrize(
    "date, expected_result",
    [
        (
            "2024-03-21 02:26:18",
            (datetime(2024, 3, 1, 0, 0), datetime(2024, 3, 21, 0, 0)),
        ),
        ("2025-04-11 02:26:55", (datetime(2025, 4, 1, 0, 0), (datetime(2025, 4, 11, 0, 0)))),
        ("", "Неверный формат даты"),
        ("2025-04-11 26:18:32", (datetime(2025, 4, 1, 0, 0), (datetime(2025, 4, 11, 0, 0)))),
    ],
)
def test_get_date_period(date: str, expected_result: str) -> None:
    """Функция тестирует get_date_period
    со стандартными и не верными форматами данных"""
    assert get_date_period(date) == expected_result


def test_get_particular_date() -> None:
    """
    Тестируем функцию get_particular_date, возвращает объект datetime
    """
    assert get_particular_date("21.02.2024 12:00:00") == datetime(2024, 2, 21, 0, 0)


@freeze_time("2025-04-01 12:00:00")
def test_get_part_of_the_day() -> None:
    """
    Тестируем функцию get_part_of_the_day, возвращает приветствие с временем дня
    """
    assert get_part_of_the_day() == "Добрый день"


def test_sort_data(input_data_with_transactions: list, output_data_for_sort_data: str) -> None:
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


def test_get_user_settings(data_for_json_file_open: str) -> None:
    """
    Тестируем функцию json_loader. Функция принимает на вход
    путь до JSON-файла и возвращает список словарей с данными
    о финансовых транзакциях. Если файл пустой, содержит не
    список или не найден, функция возвращает пустой список
    """
    mock_open_file = mock_open(read_data=data_for_json_file_open)
    with patch("src.utils.open", mock_open_file):
        result = get_user_settings("user_settings.json")
        assert str(result) == data_for_json_file_open.replace('"', "'")
        mock_open_file.assert_called_once_with(USER_SETTINGS_PATH + "user_settings.json", encoding="utf-8")


@patch("src.utils.requests.request")
def test_exchange_request(mock_requests_get: unittest.mock.Mock) -> None:
    """
    Тестируем функцию запроса курса валют из внешнего API.
    """
    mock_requests_get.return_value.json.return_value = {
        "success": True,
        "timestamp": 1772266087,
        "base": "USD",
        "date": "2026-02-28",
        "rates": {"RUB": 77.186006},
    }
    assert exchange_request(["USD"]) == {"user_currencies": [{"currency": "USD", "rate": 77.19}]}

    api_token = os.getenv("EXCHANGE_RATES_API_KEY")
    url = "https://api.apilayer.com/exchangerates_data/latest?symbols=RUB&base=USD"
    headers = {"apikey": api_token}
    mock_requests_get.assert_called_with("GET", url, headers=headers)


@patch("src.utils.requests.request")
def test_market_rates_request(mock_requests_get: unittest.mock.Mock) -> None:
    """
    Тестируем функцию запроса стоимости акций из внешнего API.
    """
    mock_requests_get.return_value.json.return_value = {
        "ticker": "AAPL",
        "name": "This field is for premium subscribers only.",
        "price": 264.2,
        "exchange": "This field is for premium subscribers only.",
        "updated": 1772225940,
        "currency": "This field is for premium subscribers only.",
        "volume": 107619,
    }
    assert market_rates_request(["AAPL"]) == {"stock_prices": [{"stock": "AAPL", "price": 264.2}]}

    api_token = os.getenv("MARKET_RATES_API_KEY")
    url = "https://api.api-ninjas.com/v1/stockprice?ticker=AAPL"
    headers = {"X-Api-Key": api_token}
    mock_requests_get.assert_called_with("GET", url, headers=headers)


@pytest.mark.parametrize(
    "date, expected_result",
    [
        ("2024-03-21 02:26:18", "21.03.2024"),
        ("2025/04/11 02:26:55", "11.04.2025"),
        ("", "Формат даты неизвестен"),
        ("2025.05.11T02:26:18", "11.05.2025"),
        ("23/05/2025", "23.05.2025"),
        ("20-05-2024", "20.05.2024"),
    ],
)
def test_normalize_date(date: str, expected_result: str) -> None:
    """Функция тестирует get_date_period
    со стандартными и не верными форматами данных"""
    assert normalize_date(date) == expected_result
