from __future__ import annotations


def sma(values: list[float], period: int) -> list[float | None]:
    if period <= 0:
        raise ValueError("period must be positive")

    result: list[float | None] = []
    rolling_sum = 0.0
    for index, value in enumerate(values):
        rolling_sum += value
        if index >= period:
            rolling_sum -= values[index - period]
        if index + 1 >= period:
            result.append(rolling_sum / period)
        else:
            result.append(None)
    return result


def latest_volume_ratio(values: list[float], period: int = 20) -> float:
    averages = sma(values, period)
    if not values or not averages or averages[-1] in (None, 0):
        return 0.0
    return values[-1] / float(averages[-1])
