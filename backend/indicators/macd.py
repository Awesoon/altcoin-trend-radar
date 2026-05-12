from __future__ import annotations

from indicators.ema import ema


def macd(values: list[float], fast: int = 12, slow: int = 26, signal: int = 9) -> dict[str, list[float | None]]:
    fast_ema = ema(values, fast)
    slow_ema = ema(values, slow)
    line: list[float | None] = []

    for fast_value, slow_value in zip(fast_ema, slow_ema):
        if fast_value is None or slow_value is None:
            line.append(None)
        else:
            line.append(fast_value - slow_value)

    compact_line = [value for value in line if value is not None]
    signal_compact = ema(compact_line, signal)
    signal_line: list[float | None] = [None] * (len(line) - len(signal_compact)) + signal_compact
    histogram: list[float | None] = []

    for macd_value, signal_value in zip(line, signal_line):
        if macd_value is None or signal_value is None:
            histogram.append(None)
        else:
            histogram.append(macd_value - signal_value)

    return {"macd": line, "signal": signal_line, "histogram": histogram}
