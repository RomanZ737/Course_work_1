from src.services import simple_text_search


def test_simple_text_search(input_data_with_transactions: list, output_data_for_simple_text_search: str) -> None:
    """
    Тестируем функцию simple_text_search
    """
    assert simple_text_search("аст", input_data_with_transactions) == output_data_for_simple_text_search.replace(
        "\n", ""
    ).replace("  ", " ").replace("  ", " ")
