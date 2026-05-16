import { Link } from 'react-router-dom';

import ScoreBadge from './ScoreBadge';

const labelMap = {
  subject_similarity: 'Alignement matières',
  interest_match: 'Centres d’intérêt',
  preferred_subject_alignment: 'Matières préférées',
  bac_eligibility: 'Compatibilité bac',
  admission_fit: 'Positionnement admission',
  overall_average_component: 'Moyenne générale',
  estimated_score: 'Score estimé',
  required_score: 'Seuil observé',
  delta: 'Écart',
};

const RecommendationCard = ({ recommendation }) => {
  const { program, compatibility_score, explanation = [], breakdown = {} } = recommendation;
  const rows = Object.entries(breakdown);

  return (
    <article className="card recommendation-card">
      <div className="card-header-row">
        <div>
          <span className="tag tag-soft">#{recommendation.rank_position}</span>
          <h3>{program.degree_name}</h3>
        </div>
        <ScoreBadge score={Math.round(compatibility_score)} />
      </div>

      <p className="program-title">{program.title}</p>
      <p className="muted">
        {program.institution} · {program.city}
      </p>

      <div className="meter-list">
        {rows.map(([key, value]) => {
          const scoreRow = ['estimated_score', 'required_score', 'delta'].includes(key);
          return (
            <div key={key} className="meter-item">
              <div className="meter-label-row">
                <span>{labelMap[key] || key}</span>
                <strong>{scoreRow ? value : `${Math.round(value)}%`}</strong>
              </div>
              {!scoreRow && (
                <div className="progress-track">
                  <div className="progress-fill" style={{ width: `${Math.min(100, value)}%` }} />
                </div>
              )}
            </div>
          );
        })}
      </div>

      {explanation.length > 0 && (
        <ul className="bullet-list">
          {explanation.map((item) => (
            <li key={item}>{item}</li>
          ))}
        </ul>
      )}

      <div className="card-actions">
        <Link to={`/programs/${program.id}`} className="button button-secondary">
          Détails de la filière
        </Link>
      </div>
    </article>
  );
};

export default RecommendationCard;
