import { Activity, AlertTriangle, RefreshCw, Search } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { fetchRadar } from "../api/client";
import { ScoreBadge } from "../components/ScoreBadge";
import type { RadarItem } from "../types/radar";

type RadarPageProps = {
  onSelect: (symbol: string) => void;
};

export function RadarPage({ onSelect }: RadarPageProps) {
  const [items, setItems] = useState<RadarItem[]>([]);
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = async () => {
    setLoading(true);
    setError(null);
    try {
      setItems(await fetchRadar());
    } catch (err) {
      setError(err instanceof Error ? err.message : "加载失败");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void load();
  }, []);

  const filtered = useMemo(() => {
    const keyword = query.trim().toUpperCase();
    if (!keyword) return items;
    return items.filter((item) => item.symbol.includes(keyword) || item.stage.includes(query));
  }, [items, query]);

  const groups = [
    { label: "今日潜力榜", value: items.filter((item) => item.breakout_potential >= 75).length },
    { label: "放量突破", value: items.filter((item) => item.stage === "放量突破").length },
    { label: "底部吸筹", value: items.filter((item) => item.stage === "底部吸筹").length },
    { label: "过热风险", value: items.filter((item) => item.risk_level === "高").length },
  ];

  return (
    <main className="page">
      <section className="hero-band">
        <div>
          <p className="eyebrow">Altcoin Radar</p>
          <h1>山寨币趋势雷达</h1>
          <p className="hero-copy">
            扫描多周期 K 线、成交量与动量结构，找出正在接近启动区的观察对象。
          </p>
        </div>
        <div className="hero-notice">
          <AlertTriangle size={18} />
          <span>仅用于结构观察与风险提示，不构成投资建议。</span>
        </div>
      </section>

      <section className="market-strip">
        {groups.map((group) => (
          <div className="market-card" key={group.label}>
            <span>{group.label}</span>
            <strong>{group.value}</strong>
          </div>
        ))}
      </section>

      <section className="toolbar">
        <label className="search-box">
          <Search size={18} />
          <input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="搜索币种或阶段" />
        </label>
        <button className="icon-button" onClick={load} title="刷新榜单" type="button">
          <RefreshCw size={18} className={loading ? "spin" : ""} />
        </button>
      </section>

      {error ? <div className="error-box">{error}</div> : null}

      <section className="table-shell">
        <table>
          <thead>
            <tr>
              <th>币种</th>
              <th>当前阶段</th>
              <th>爆发潜力</th>
              <th>风险</th>
              <th>24H</th>
              <th>关键原因</th>
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr>
                <td colSpan={6} className="muted-cell">
                  <Activity size={16} className="spin" /> 正在拉取 Binance K 线并计算评分
                </td>
              </tr>
            ) : (
              filtered.map((item) => (
                <tr key={item.symbol} onClick={() => onSelect(item.symbol)}>
                  <td>
                    <strong>{item.symbol.replace("USDT", "")}</strong>
                    <small>{item.price.toPrecision(8)}</small>
                  </td>
                  <td>
                    <span className="stage-pill">{item.stage}</span>
                  </td>
                  <td>
                    <ScoreBadge score={item.breakout_potential} />
                  </td>
                  <td>
                    <span className={`risk risk-${item.risk_level}`}>{item.risk_level}</span>
                  </td>
                  <td className={item.change_24h >= 0 ? "up" : "down"}>{item.change_24h.toFixed(2)}%</td>
                  <td>{item.reasons.slice(0, 2).join(" / ")}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </section>
    </main>
  );
}
