from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple
from unittest.mock import patch

import pandas as pd
import pytest

from src.reports import spending_by_workday


@pytest.fixture(scope="module")
def sample_transactions() -> pd.DataFrame:
    """
    Fixture для создания примера датафрейма с транзакциями.

    :returns: Pandas DataFrame с примерами транзакций.
    """
    data = {
        "Дата операции": ["01.01.2023 12:00:00", "02.01.2023 12:00:00", "03.01.2023 12:00:00", "04.01.2023 12:00:00"],
        "Сумма операции с округлением": [100.0, 200.0, 300.0, 400.0],
    }
    df = pd.DataFrame(data)
    df["Дата операции"] = pd.to_datetime(df["Дата операции"], format="%d.%m.%Y %H:%M:%S")
    return df


@pytest.mark.parametrize(
    "input_date,expected_result",
    [
        (
            None,
            {"Рабочий день": 250.0, "Выходной день": 150.0},
        ),
        (
            "01.01.2023",
            {"Рабочий день": 250.0, "Выходной день": 150.0},
        ),
    ],
)
@patch("src.reports.spending_by_workday.is_workday")
def test_spending_by_workday(
    mock_is_workday: object,
    input_date: Optional[str],
    expected_result: Dict[str, float],
    sample_transactions: pd.DataFrame,
) -> None:
    """
    Тестирование функции расчета среднего расхода на рабочие и выходные дни.
    :param mock_is_workday: Мок-функция для имитации оригинальной функции is_workday.
    :param input_date: Входная дата (может быть None или строка формата "%d.%m.%Y").
    :param expected_result: Ожидаемые средние расходы по рабочим и выходным дням.
    :param sample_transactions: Датасет с транзакциями (фикстура).
    """
    mock_is_workday.side_effect = lambda x: x.weekday() < 5  # Эмуляция оригинальной функции is_workday

    with patch("datetime.datetime") as mock_datetime:
        mock_datetime.now.return_value = datetime(2023, 1, 4)  # Установка фиксированной текущей даты для тестирования

        result_df = spending_by_workday(sample_transactions, input_date)

        assert len(result_df) == 2  # Должны быть две строки: рабочая и выходная
        actual_result = {row["Тип дня"]: row["Средняя сумма"] for _, row in result_df.iterrows()}
        assert actual_result == expected_result


@pytest.mark.parametrize(
    "empty_data",
    [
        ([], []),
        ([{"Дата операции": [], "Сумма операции с округлением": []}], []),
    ],
)
def test_empty_data(empty_data: List[List]) -> None:
    """
    Тестирование случая с пустыми входными данными.
    :param empty_data: Список с пустыми значениями для формирования пустого датафрейма.
    """
    empty_df = pd.DataFrame(empty_data[0])
    result = spending_by_workday(empty_df)
    assert result.empty


@pytest.mark.parametrize(
    "invalid_input",
    [
        ({None}, ValueError),
        ([], TypeError),
        ({"a": "b"}, KeyError),
    ],
)
def test_invalid_input(invalid_input: Tuple[Any, Exception]) -> None:
    """
    Тестирование поведения функции при передаче некорректных данных.
    :param invalid_input: Кортеж, состоящий из некорректных данных и ожидаемого исключения.
    """
    invalid_df = pd.DataFrame(invalid_input[0])
    with pytest.raises(invalid_input[1]):
        spending_by_workday(invalid_df)
