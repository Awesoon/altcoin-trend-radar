import { ArrowLeft, RefreshCw } from "lucide-react";
import { useEffect, useState } from "react";
import { fetchKlines, fetchSymbol } from "../api/client";
import { CandlestickChart } from "../charts/CandlestickChart";
import { MetricBar } from "../components/MetricBar";
import { ScoreBadge } from "../components/ScoreBadge";
import type { Kline, RadarItem } from "../types/radar";

type SymbolPageProps = {
  symbol: string;
  onBack: () => void;
};

export function SymbolPage({ symbol, onBack }: SymbolPageProps) {
  const [detail, setDetail] = useState<RadarItem | null>(null);
  const [klines, setKlines] = useState<Kline[]>([]);
  const [interval, setInterval] = useState("4h");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = async () => {
    setLoading(true);
    setError(null);
    try {
      const [symbolDetail, candles] = await Promise.all([fetchSymbol(symbol), fetchKlines(symbol, interval)]);
      setDetail(symbolDetail);
      setKlines(candles);
    } catch (err) {
      setError(err instanceof Error ? err.message : "加载失败");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void load();
  }, [symbol, interval]);

  return (
    <main className="page detail-page">
      <section className="detail-header">
        <button className="ghost-button" onClick={onBack} type="button">
          <ArrowLeft size={18} />
          返回榜单
        </button>
        <button className="icon-button" onClick={load} title="刷新详情" type="button">
          <RefreshCw size={18} className={loading ? "spin" : ""} />
        </button>
      </section>

      {error ? <div className="error-box">{error}</div> : null}

      {detail ? (
        <>
          <section className="symbol-summary">
            <div>
              <p className="eyebrow">{detail.stage}</p>
              <h1>{detail.symbol.replace("USDT", "")}</h1>
              <p>{detail.summary}</p>
            </div>
            <ScoreBadge score={detail.breakout_potential} />
          </section>

          <section className="detail-grid">
            <div className="panel chart-panel">
              <div className="panel-head">
                <h2>K 线结构</h2>
                <div className="segmented">
                  {["1h", "4h", "1d", "1w"].map((value) => (
                    <button
                      key={value}
                      className={interval === value ? "active" : ""}
                      onClick={() => setInterval(value)}
                      type="button"
                    >
                      {value.toUpperCase()}
                    </button>
                  ))}
                </div>
              </div>
              {klines.length ? <CandlestickChart data={klines} /> : <div className="empty-chart">等待 K 线数据</div>}
            </div>

            <div className="panel">
              <h2>评分拆解</h2>
              <MetricBar label="趋势结构" value={detail.trend_score} max={25} />
              <MetricBar label="成交量" value={detail.volume_score} max={20} />
              <MetricBar label="动量指标" value={detail.momentum_score} max={15} />
              <MetricBar label="吸筹结构" value={detail.accumulation_score} max={15} />
              <MetricBar label="市场热度" value={detail.heat_score} max={15} />
              <MetricBar label="风险扣分" value={detail.risk_penalty} max={20} />
            </div>
          </section>

          <section className="detail-grid">
            <div className="panel">
              <h2>多周期共振</h2>
              <table className="compact-table">
                <thead>
                  <tr>
                    <th>周期</th>
                    <th>EMA</th>
                    <th>MACD</th>
                    <th>RSI</th>
                    <th>成交量</th>
                    <th>结构</th>
                  </tr>
                </thead>
                <tbody>
                  {detail.timeframes.map((timeframe) => (
                    <tr key={timeframe.timeframe}>
                      <td>{timeframe.timeframe}</td>
                      <td>{timeframe.ema_state}</td>
                      <td>{timeframe.macd_state}</td>
                      <td>{timeframe.rsi_state}</td>
                      <td>{timeframe.volume_state}</td>
                      <td>{timeframe.structure_state}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div className="panel levels">
              <h2>观察条件</h2>
              <div>
                <span>关键压力</span>
                <strong>{detail.resistance.toPrecision(8)}</strong>
              </div>
              <div>
                <span>关键支撑</span>
                <strong>{detail.support.toPrecision(8)}</strong>
              </div>
              <div>
                <span>结构失效</span>
                <strong>{detail.invalid_price.toPrecision(8)}</strong>
              </div>
              <div>
                <span>量能倍率</span>
                <strong>{detail.volume_ratio.toFixed(2)}x</strong>
              </div>
            </div>
          </section>
        </>
      ) : (
        <div className="loading-block">正在生成 {symbol} 的结构分析</div>
      )}
    </main>
  );
}
