# Altcoin Trend Radar

山寨币趋势雷达 MVP：从 Binance 拉取指定币种的 4H 和 1D K 线，计算 EMA、MACD、RSI、成交量结构，并生成爆发潜力分、风险等级和观察理由。

定位：机会雷达与趋势打分系统，不是自动交易工具，也不提供买卖承诺。

## 目录

```text
altcoin-trend-radar/
├── backend/
│   ├── main.py
│   ├── data/binance_client.py
│   ├── indicators/
│   └── scoring/breakout_score.py
└── frontend/
    └── src/
```

## 后端运行

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

## 前端运行

```bash
cd frontend
npm install
npm run dev
```

前端默认请求 `http://localhost:8000`。如果需要改后端地址：

```bash
VITE_API_BASE=http://localhost:8000 npm run dev
```

## 直接打开版

如果不想安装 Node/npm，也不想启动后端，可以直接用单文件版：

```text
standalone.html
```

双击打开即可。这个版本会在浏览器里直接请求 Binance 公共 API，并在本地计算指标和评分。

## MVP 支持的接口

- `GET /api/radar`：多币种趋势榜单
- `GET /api/symbols/{symbol}`：单币种详情
- `GET /api/symbols/{symbol}/klines?interval=4h`：K 线数据

## 免责声明

本项目只做市场结构观察与指标扫描，不构成投资建议。加密资产价格波动剧烈，请自行判断风险。
