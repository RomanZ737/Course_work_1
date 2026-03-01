import pandas as pd

from src.reports import spending_by_category


def test_spending_by_category(input_data_with_transactions: list, output_data_spending_by_category: str) -> None:
    """
    Тестируем функцию simple_text_search
    """
    transactions = pd.DataFrame(input_data_with_transactions)
    assert (
        spending_by_category(transactions, "Супермаркеты", "28.08.2019")
        == output_data_spending_by_category.replace(
            "\n", ""
            ).replace(",  ", ",").replace(",  ", ",")
    )
