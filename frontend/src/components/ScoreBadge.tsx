type ScoreBadgeProps = {
  score: number;
};

export function ScoreBadge({ score }: ScoreBadgeProps) {
  const tone = score >= 80 ? "hot" : score >= 68 ? "warm" : score >= 50 ? "neutral" : "cold";
  return (
    <span className={`score-badge ${tone}`}>
      <strong>{score}</strong>
      <small>/100</small>
    </span>
  );
}
