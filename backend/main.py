from __future__ import annotations

import asyncio
from typing import Literal, Optional

import httpx
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from data.binance_client import BinanceClient
from models import Kline
from scoring.breakout_score import score_symbol


DEFAULT_SYMBOLS = [
    "BTCUSDT",
    "ETHUSDT",
    "DOGEUSDT",
    "PEPEUSDT",
    "OPUSDT",
    "PEOPLEUSDT",
    "SOLUSDT",
    "WIFUSDT",
    "ORDIUSDT",
    "ARBUSDT",
    "SUIUSDT",
    "TONUSDT",
    "AVAXUSDT",
    "LINKUSDT",
    "NEARUSDT",
]


app = FastAPI(title="Altcoin Trend Radar", version="0.1.0")
client = BinanceClient()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _serialize_klines(klines: list[Kline]) -> list[dict]:
    return [
        {
            "time": int(k.open_time / 1000),
            "open": k.open,
            "high": k.high,
            "low": k.low,
            "close": k.close,
            "volume": k.volume,
        }
        for k in klines
    ]


async def _score_one(symbol: str, tickers: dict[str, dict[str, float]]) -> dict:
    daily, four_hour = await asyncio.gather(
        client.get_klines(symbol, "1d", 240),
        client.get_klines(symbol, "4h", 240),
    )
    return score_symbol(symbol, daily, four_hour, tickers.get(symbol))


@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/radar")
async def radar(symbols: Optional[str] = Query(default=None, description="Comma separated symbols")) -> dict:
    selected = [s.strip().upper() for s in symbols.split(",")] if symbols else DEFAULT_SYMBOLS
    selected = [s for s in selected if s]
    try:
        tickers = await client.get_24h_ticker(selected)
        results = await asyncio.gather(*[_score_one(symbol, tickers) for symbol in selected])
    except httpx.HTTPStatusError as exc:
        raise HTTPException(status_code=502, detail=f"Binance API error: {exc.response.text}") from exc
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"Unable to reach Binance API: {exc}") from exc

    ranked = sorted(results, key=lambda item: item["breakout_potential"], reverse=True)
    return {"items": ranked, "symbols": selected}


@app.get("/api/symbols/{symbol}")
async def symbol_detail(symbol: str) -> dict:
    symbol = symbol.upper()
    try:
        tickers = await client.get_24h_ticker([symbol])
        return await _score_one(symbol, tickers)
    except httpx.HTTPStatusError as exc:
        raise HTTPException(status_code=502, detail=f"Binance API error: {exc.response.text}") from exc
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"Unable to reach Binance API: {exc}") from exc


@app.get("/api/symbols/{symbol}/klines")
async def klines(symbol: str, interval: Literal["15m", "1h", "4h", "1d", "1w"] = "4h") -> dict:
    try:
        rows = await client.get_klines(symbol.upper(), interval, 240)
    except httpx.HTTPStatusError as exc:
        raise HTTPException(status_code=502, detail=f"Binance API error: {exc.response.text}") from exc
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"Unable to reach Binance API: {exc}") from exc
    return {"symbol": symbol.upper(), "interval": interval, "items": _serialize_klines(rows)}
