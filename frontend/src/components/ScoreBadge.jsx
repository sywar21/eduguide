const ScoreBadge = ({ score }) => {
  let className = 'score-badge score-low';

  if (score >= 80) className = 'score-badge score-high';
  else if (score >= 60) className = 'score-badge score-medium';

  return <span className={className}>{score}%</span>;
};

export default ScoreBadge;
