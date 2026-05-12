from __future__ import annotations

from dataclasses import dataclass

from indicators.ema import ema
from indicators.macd import macd
from indicators.rsi import rsi
from indicators.volume import latest_volume_ratio, sma
from models import Kline


STAGES = [
    "底部吸筹",
    "洗盘震荡",
    "突破前夜",
    "放量突破",
    "主升浪初期",
    "加速过热",
    "顶部风险",
]


@dataclass(frozen=True)
class TimeframeSignal:
    timeframe: str
    ema_state: str
    macd_state: str
    rsi_state: str
    volume_state: str
    structure_state: str


def _last(values: list[float | None], default: float = 0.0) -> float:
    for value in reversed(values):
        if value is not None:
            return float(value)
    return default


def _count_recent_pressure_tests(closes: list[float], lookback: int = 35) -> int:
    if len(closes) < lookback:
        return 0
    recent = closes[-lookback:]
    previous_high = max(recent[:-1])
    tolerance = previous_high * 0.025
    return sum(1 for close in recent if abs(close - previous_high) <= tolerance)


def _higher_low(lows: list[float]) -> bool:
    if len(lows) < 30:
        return False
    left = min(lows[-30:-15])
    right = min(lows[-15:])
    return right > left


def _risk_level(score: int, change_24h: float, rsi_value: float) -> str:
    if change_24h > 25 or rsi_value > 80 or score < 45:
        return "高"
    if change_24h > 12 or rsi_value > 72 or score < 65:
        return "中高"
    if score >= 78:
        return "中"
    return "中低"


def _stage(score: int, rsi_value: float, volume_ratio: float, trend_score: int, change_24h: float) -> str:
    if rsi_value > 82 or change_24h > 30:
        return "加速过热"
    if score < 40 and trend_score < 10:
        return "顶部风险"
    if score >= 82 and volume_ratio >= 1.6:
        return "放量突破"
    if score >= 76 and trend_score >= 18:
        return "主升浪初期"
    if score >= 68:
        return "突破前夜"
    if volume_ratio >= 1.15:
        return "底部吸筹"
    return "洗盘震荡"


def _support_resistance(klines: list[Kline]) -> tuple[float, float, float]:
    recent = klines[-40:] if len(klines) >= 40 else klines
    support = min(k.low for k in recent)
    resistance = max(k.high for k in recent)
    invalid_price = support * 0.98
    return support, resistance, invalid_price


def build_timeframe_signal(timeframe: str, klines: list[Kline]) -> TimeframeSignal:
    closes = [k.close for k in klines]
    volumes = [k.volume for k in klines]
    ema20 = _last(ema(closes, 20))
    ema50 = _last(ema(closes, 50))
    ema200 = _last(ema(closes, 200))
    current = closes[-1]
    rsi_value = _last(rsi(closes))
    macd_values = macd(closes)
    macd_line = _last(macd_values["macd"])
    signal_line = _last(macd_values["signal"])
    volume_ratio = latest_volume_ratio(volumes)

    if current > ema20 > ema50 and (ema200 == 0 or ema50 > ema200):
        ema_state = "多头"
    elif current > ema20:
        ema_state = "转强"
    else:
        ema_state = "偏弱"

    macd_state = "金叉" if macd_line > signal_line else "死叉/修复"
    if 50 <= rsi_value <= 70:
        rsi_state = "健康"
    elif rsi_value > 75:
        rsi_state = "偏热"
    else:
        rsi_state = "中性"
    volume_state = "放量" if volume_ratio >= 1.5 else "温和放量" if volume_ratio >= 1.15 else "一般"
    structure_state = "突破" if current >= max(closes[-30:-1]) else "回踩确认" if current > ema20 else "震荡"

    return TimeframeSignal(timeframe, ema_state, macd_state, rsi_state, volume_state, structure_state)


def score_symbol(symbol: str, daily: list[Kline], four_hour: list[Kline], ticker: dict[str, float] | None = None) -> dict:
    if len(daily) < 60 or len(four_hour) < 60:
        raise ValueError(f"{symbol} does not have enough kline history")

    closes = [k.close for k in daily]
    highs = [k.high for k in daily]
    lows = [k.low for k in daily]
    volumes = [k.volume for k in daily]
    current = closes[-1]
    change_24h = float(ticker.get("change_24h", 0.0)) if ticker else ((closes[-1] / closes[-2]) - 1) * 100

    ema20_values = ema(closes, 20)
    ema50_values = ema(closes, 50)
    ema200_values = ema(closes, 200)
    ema20 = _last(ema20_values)
    ema50 = _last(ema50_values)
    ema200 = _last(ema200_values)
    rsi_value = _last(rsi(closes))
    macd_values = macd(closes)
    macd_line = _last(macd_values["macd"])
    signal_line = _last(macd_values["signal"])
    histogram = [value for value in macd_values["histogram"] if value is not None]
    volume_ratio = latest_volume_ratio(volumes)

    trend_score = 0
    trend_score += 5 if current > ema20 else 0
    trend_score += 5 if ema20 > ema50 else 0
    trend_score += 5 if ema200 == 0 or ema50 > ema200 else 0
    trend_score += 5 if _higher_low(lows) else 0
    trend_score += 5 if current > max(highs[-30:-1]) else 0

    avg_volume = sma(volumes, 20)[-1] or 0
    recent_green = closes[-1] > closes[-2]
    prior_green = closes[-2] > closes[-3]
    pullback_volume_shrink = closes[-1] < closes[-2] and volumes[-1] < volumes[-2]
    volume_score = 0
    volume_score += 8 if volume_ratio >= 1.5 else 4 if volume_ratio >= 1.15 else 0
    volume_score += 6 if current > max(highs[-30:-1]) and volume_ratio >= 1.3 else 0
    volume_score += 4 if pullback_volume_shrink else 0
    volume_score += 2 if volumes[-1] > avg_volume and volumes[-2] > avg_volume and (recent_green or prior_green) else 0

    momentum_score = 0
    momentum_score += 5 if macd_line > signal_line else 0
    momentum_score += 5 if len(histogram) >= 3 and histogram[-1] > histogram[-2] > histogram[-3] else 0
    momentum_score += 5 if 50 <= rsi_value <= 70 else 2 if 45 <= rsi_value < 50 else 0

    accumulation_score = 0
    twenty_day_range = (max(highs[-20:]) - min(lows[-20:])) / current
    accumulation_score += 5 if twenty_day_range < 0.18 else 0
    accumulation_score += 5 if lows[-1] > min(lows[-45:-1]) else 0
    accumulation_score += 3 if _count_recent_pressure_tests(closes) >= 2 else 0
    accumulation_score += 2 if volume_ratio >= 1.1 and current <= max(highs[-60:]) * 0.9 else 0

    heat_score = 8 if change_24h > 5 else 5 if change_24h > 0 else 2

    risk_penalty = 0
    risk_penalty += 5 if change_24h > 25 else 0
    risk_penalty += 5 if rsi_value > 80 else 0
    risk_penalty += 5 if ema20 and current / ema20 > 1.22 else 0
    risk_penalty += 5 if volume_ratio > 3 and abs(change_24h) < 3 else 0
    risk_penalty += 3 if current > max(highs[-90:-1]) * 0.96 else 0

    breakout_potential = max(
        0,
        min(100, trend_score + volume_score + momentum_score + accumulation_score + heat_score - risk_penalty),
    )
    support, resistance, invalid_price = _support_resistance(daily)
    stage = _stage(breakout_potential, rsi_value, volume_ratio, trend_score, change_24h)
    risk = _risk_level(breakout_potential, change_24h, rsi_value)
    timeframe_signals = [
        build_timeframe_signal("4H", four_hour),
        build_timeframe_signal("1D", daily),
    ]

    reasons: list[str] = []
    if current > ema20:
        reasons.append("日线站上 EMA20")
    if volume_ratio >= 1.5:
        reasons.append(f"成交量约为20日均量 {volume_ratio:.1f} 倍")
    if macd_line > signal_line:
        reasons.append("MACD 处于金叉/偏多状态")
    if 50 <= rsi_value <= 70:
        reasons.append("RSI 位于相对健康区间")
    if risk_penalty:
        reasons.append("短线存在过热或压力位风险")
    if not reasons:
        reasons.append("结构仍在修复，等待更清晰信号")

    summary = (
        f"{symbol} 当前处于「{stage}」状态，爆发潜力 {breakout_potential}/100，风险等级为{risk}。"
        f"主要观察点：{'、'.join(reasons[:3])}。"
        f"若价格放量突破 {resistance:.8g} 并回踩不破 EMA20，结构可能继续转强；"
        f"若跌破 {invalid_price:.8g}，当前结构需要重新评估。"
    )

    return {
        "symbol": symbol,
        "price": float(ticker.get("price", current)) if ticker else current,
        "change_24h": change_24h,
        "stage": stage,
        "trend_score": trend_score,
        "volume_score": volume_score,
        "momentum_score": momentum_score,
        "accumulation_score": accumulation_score,
        "heat_score": heat_score,
        "risk_penalty": risk_penalty,
        "breakout_potential": breakout_potential,
        "risk_level": risk,
        "support": support,
        "resistance": resistance,
        "invalid_price": invalid_price,
        "rsi": rsi_value,
        "volume_ratio": volume_ratio,
        "ema20": ema20,
        "ema50": ema50,
        "ema200": ema200,
        "reasons": reasons,
        "summary": summary,
        "timeframes": [signal.__dict__ for signal in timeframe_signals],
    }
