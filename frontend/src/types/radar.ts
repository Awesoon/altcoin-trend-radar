export type TimeframeSignal = {
  timeframe: string;
  ema_state: string;
  macd_state: string;
  rsi_state: string;
  volume_state: string;
  structure_state: string;
};

export type RadarItem = {
  symbol: string;
  price: number;
  change_24h: number;
  stage: string;
  trend_score: number;
  volume_score: number;
  momentum_score: number;
  accumulation_score: number;
  heat_score: number;
  risk_penalty: number;
  breakout_potential: number;
  risk_level: string;
  support: number;
  resistance: number;
  invalid_price: number;
  rsi: number;
  volume_ratio: number;
  ema20: number;
  ema50: number;
  ema200: number;
  reasons: string[];
  summary: string;
  timeframes: TimeframeSignal[];
};

export type Kline = {
  time: number;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
};
