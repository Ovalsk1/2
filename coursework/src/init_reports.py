import pandas as pd

from src.reports import spending_by_workday

# Загружаем xlsx-файл в датафрейм Pandas
transactions = pd.read_excel("../data/operations.xlsx")

# Выбор подходящей даты для фильтрации
spending_stat = spending_by_workday(transactions, "15.09.2021")

print(spending_stat)
