import pandas as pd

from src.reports import spending_by_category
from src.services import simple_text_search
from src.utils import get_data
from src.views import main

if __name__ == "__main__":
    # Веб станицы: Страница «Главная»
    print(main("2021-11-29 12:45:44"))

    # Сервисы: Простой поиск
    print(simple_text_search("Колхоз"))

    # Отчеты: Траты по категории
    transactions = pd.DataFrame(get_data())
    print(spending_by_category(transactions, "Супермаркеты", "28.08.2019"))
