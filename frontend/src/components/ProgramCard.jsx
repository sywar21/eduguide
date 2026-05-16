import { Link } from 'react-router-dom';

const categoryIcons = {
  Informatique: '💻',
  Santé: '🩺',
  'Sciences et technologies': '🧪',
  'Arts et design': '🎨',
  'Économie et gestion': '📈',
  'Langues et communication': '🗣️',
  'Droit et sciences politiques': '⚖️',
};

const ProgramCard = ({ program, compact = false }) => {
  const icon = categoryIcons[program.category] || '🎓';

  return (
    <article className="card program-card program-card-v2 program-card-premium">
      <div className="program-card-topline">
        <div className="program-icon-badge">{icon}</div>
        <div>
          <span className="tag tag-soft">{program.category}</span>
          <div className="muted program-code-line">Code {program.code}</div>
        </div>
      </div>

      <h3>{program.degree_name}</h3>
      <p className="program-title">{program.title}</p>
      <p className="muted program-meta-line">{program.institution} · {program.city}</p>

      <div className="program-stat-row">
        <div>
          <small className="muted">Seuil minimal</small>
          <strong>{program.score_min ?? '—'}</strong>
        </div>
        <div>
          <small className="muted">Capacité</small>
          <strong>{program.total_capacity ?? '—'}</strong>
        </div>
        <div>
          <small className="muted">Durée</small>
          <strong>{program.duration_years} ans</strong>
        </div>
      </div>

      {!compact && (
        <div className="chip-row">
          {program.bac_types?.slice(0, 4).map((bac) => (
            <span key={bac} className="tag">{bac}</span>
          ))}
        </div>
      )}

      <div className="card-actions">
        <Link className="button button-secondary" to={`/programs/${program.id}`}>
          Voir la fiche
        </Link>
      </div>
    </article>
  );
};

export default ProgramCard;
