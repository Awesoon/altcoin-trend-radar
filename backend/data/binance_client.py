from __future__ import annotations

from typing import Any

import httpx

from models import Kline


BINANCE_BASE_URL = "https://api.binance.com"


def _parse_kline(row: list[Any]) -> Kline:
    return Kline(
        open_time=int(row[0]),
        open=float(row[1]),
        high=float(row[2]),
        low=float(row[3]),
        close=float(row[4]),
        volume=float(row[5]),
        close_time=int(row[6]),
    )


class BinanceClient:
    def __init__(self, base_url: str = BINANCE_BASE_URL, timeout: float = 12.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    async def get_klines(self, symbol: str, interval: str = "1d", limit: int = 240) -> list[Kline]:
        params = {"symbol": symbol.upper(), "interval": interval, "limit": limit}
        async with httpx.AsyncClient(base_url=self.base_url, timeout=self.timeout) as client:
            response = await client.get("/api/v3/klines", params=params)
            response.raise_for_status()
            return [_parse_kline(row) for row in response.json()]

    async def get_24h_ticker(self, symbols: list[str]) -> dict[str, dict[str, float]]:
        async with httpx.AsyncClient(base_url=self.base_url, timeout=self.timeout) as client:
            response = await client.get("/api/v3/ticker/24hr")
            response.raise_for_status()
            wanted = {symbol.upper() for symbol in symbols}
            tickers: dict[str, dict[str, float]] = {}
            for row in response.json():
                symbol = row.get("symbol", "").upper()
                if symbol in wanted:
                    tickers[symbol] = {
                        "price": float(row["lastPrice"]),
                        "change_24h": float(row["priceChangePercent"]),
                        "quote_volume": float(row["quoteVolume"]),
                    }
            return tickers
