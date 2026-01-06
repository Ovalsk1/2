from datetime import datetime, timedelta
from typing import Optional
import pandas as pd
from datetime import date

def is_workday(date: date) -> bool:
    """Проверяет, является ли данная дата рабочим днём."""
    day_number = date.weekday()
    return day_number < 5  # Рабочими днями считаются дни с понедельника по пятницу (0-4)


def spending_by_workday(transactions: pd.DataFrame, date: Optional[str] = None) -> pd.DataFrame:
    """
    Возвращает средний размер трат в рабочие и выходные дни за последние три месяца.

    Parameters:
    transactions (pd.DataFrame): Датафрейм с транзакциями.
                                'Дата операции' должна содержать даты в формате 'DD.MM.YYYY',
                                'Сумма операции с округлением' — суммы операций.
    date (Optional[str], default=None): Строка с датой (формат 'DD.MM.YYYY')
                                        Начиная с которой считаем последние три месяца.
                                        Если не указан, используется текущая дата.

    Returns:
    pd.DataFrame: Итоговый датафрейм с двумя строками: средняя сумма трат в рабочие и выходные дни.
    """
    # Используем текущую дату, если дата не была передана
    if date is None:
        end_date = datetime.now().strftime("%d.%m.%Y")
    else:
        end_date = date

    # Преобразование конца интервала в объект datetime
    end_date_obj = pd.to_datetime(end_date, format="%d.%m.%Y")

    # Начало периода: отсчёт начинается ровно три месяца назад
    start_date = end_date_obj - timedelta(days=90)

    # Приведение столбца 'Дата операции' к типу datetime
    transactions["Дата операции"] = pd.to_datetime(transactions["Дата операции"], format="%d.%m.%Y %H:%M:%S")

    # Фильтрация транзакций за последние три месяца
    filtered_data = transactions.copy()[
        (transactions["Дата операции"] >= start_date) & (transactions["Дата операции"] <= end_date_obj)
    ]

    # Применение нашей функции is_workday для маркировки типов дней ('Рабочий день' или 'Выходной день')
    filtered_data["Тип дня"] = filtered_data["Дата операции"].apply(
        lambda x: "Рабочий день" if is_workday(x) else "Выходной день"
    )

    # Округление сумм до двух десятичных знаков
    filtered_data["Сумма операции с округлением"] = filtered_data["Сумма операции с округлением"].round(2)

    # Агрегация средних значений трат по каждому типу дня
    result = filtered_data.groupby("Тип дня")["Сумма операции с округлением"].mean().reset_index()

    # Переименовываем столбец для ясности
    result.rename(columns={"Сумма операции с округлением": "Средняя сумма"}, inplace=True)

    return result
