type MetricBarProps = {
  label: string;
  value: number;
  max: number;
};

export function MetricBar({ label, value, max }: MetricBarProps) {
  const width = Math.max(0, Math.min(100, (value / max) * 100));
  return (
    <div className="metric-bar">
      <div className="metric-bar__head">
        <span>{label}</span>
        <strong>{value}</strong>
      </div>
      <div className="metric-bar__track">
        <div className="metric-bar__fill" style={{ width: `${width}%` }} />
      </div>
    </div>
  );
}
