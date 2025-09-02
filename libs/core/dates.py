from datetime import date, timedelta


def get_working_days(start: date, end: date) -> int:
    """
    # 1 день, понедельник
    >>> assert get_working_days(date(2025, 2, 3), date(2025, 2, 3)) == 1

    # 1 день, суббота
    >>> assert get_working_days(date(2025, 2, 1), date(2025, 2, 1)) == 0

    # Неделя (пн–вс)
    >>> assert get_working_days(date(2025, 2, 3), date(2025, 2, 9)) == 5  # только будни

    # Диапазон внутри выходных (сб–вс)
    >>> assert get_working_days(date(2025, 2, 1), date(2025, 2, 2)) == 0

    # Две недели подряд
    >>> assert get_working_days(date(2025, 2, 3), date(2025, 2, 16)) == 10
    """
    days = 0

    while start <= end:
        if start.weekday() < 5:
            days += 1

        start += timedelta(days=1)

    return days


def get_overlap_days(start_left: date, end_left: date, start_right: date, end_right: date) -> int:
    """
    # Полное пересечение (одинаковые интервалы)
    >>> assert get_overlap_days(
    ...     date(2025, 2, 3), date(2025, 2, 7),
    ...     date(2025, 2, 3), date(2025, 2, 7)
    ... ) == 5

    # Частичное пересечение (слева заходит в спринт)
    >>> assert get_overlap_days(
    ...     date(2025, 2, 1), date(2025, 2, 5),
    ...     date(2025, 2, 3), date(2025, 2, 7)
    ... ) == 3  # 3, 4, 5

    # Частичное пересечение (справа заходит в спринт)
    >>> assert get_overlap_days(
    ...     date(2025, 2, 5), date(2025, 2, 10),
    ...     date(2025, 2, 3), date(2025, 2, 7)
    ... ) == 3  # 5, 6, 7

    # Полное вхождение (маленький интервал внутри большого)
    >>> assert get_overlap_days(
    ...     date(2025, 2, 4), date(2025, 2, 5),
    ...     date(2025, 2, 3), date(2025, 2, 7)
    ... ) == 2

    # Нет пересечения (левый раньше)
    >>> assert get_overlap_days(
    ...     date(2025, 1, 20), date(2025, 1, 25),
    ...     date(2025, 2, 3), date(2025, 2, 7)
    ... ) == 0

    # Нет пересечения (правый позже)
    >>> assert get_overlap_days(
    ...     date(2025, 2, 10), date(2025, 2, 15),
    ...     date(2025, 2, 3), date(2025, 2, 7)
    ... ) == 0
    """
    start, end = max(start_left, start_right), min(end_left, end_right)
    if start > end:
        return 0

    return get_working_days(start, end)
