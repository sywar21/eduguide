import { useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';

import { api } from '../api/client';
import Loader from '../components/Loader';

const ScoreCalculatorPage = () => {
  const [sections, setSections] = useState([]);
  const [selectedSection, setSelectedSection] = useState('Mathématiques');
  const [grades, setGrades] = useState({});
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);

  useEffect(() => {
    const loadConfig = async () => {
      setLoading(true);
      try {
        const payload = await api.get('/calculator/config');
        setSections(payload.sections || []);
        setSelectedSection(payload.sections?.[0]?.label || 'Mathématiques');
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };
    loadConfig();
  }, []);

  const sectionConfig = useMemo(() => sections.find((section) => section.label === selectedSection), [sections, selectedSection]);

  useEffect(() => {
    if (!sectionConfig) return;
    const next = {};
    sectionConfig.all_subjects.forEach((subject) => {
      next[subject.key] = grades[subject.key] ?? '';
    });
    setGrades(next);
  }, [sectionConfig]);

  const handleGradeChange = (key, value) => {
    setGrades((prev) => ({ ...prev, [key]: value }));
  };

  const renderInputs = (subjects, tone = 'default') => (
    <div className="questionnaire-grid questionnaire-grid-two calculator-subject-grid">
      {subjects.map((subject) => (
        <label key={subject.key} className={`subject-input-card subject-input-card-${tone}`}>
          <span className="subject-label-line">
            <span className="subject-dot" />
            {subject.label}
          </span>
          <input
            type="number"
            min="0"
            max="20"
            step="0.25"
            value={grades[subject.key] ?? ''}
            placeholder="/20"
            onChange={(event) => handleGradeChange(subject.key, event.target.value)}
          />
        </label>
      ))}
    </div>
  );

  const handleSubmit = async (event) => {
    event.preventDefault();
    setSubmitting(true);
    setError('');
    try {
      const payload = await api.post('/calculator/compute', {
        bac_section: selectedSection,
        grades: Object.fromEntries(
          Object.entries(grades).map(([key, value]) => [key, value === '' ? 0 : Number(value)]),
        ),
      });
      setResult(payload);
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) return <Loader label="Chargement du calculateur de score..." />;

  return (
    <div className="page-stack score-page">
      <section className="card score-hero">
        <div>
          <span className="tag tag-highlight chatbot-highlight">Calcul de score officiel</span>
          <h1>Calculez votre score d’orientation avec une interface plus claire et plus guidée.</h1>
          <p>
            Sélectionnez votre section du baccalauréat, entrez vos notes matière par matière,
            puis obtenez immédiatement votre moyenne, votre FG et les filières les plus cohérentes
            avec votre profil.
          </p>
        </div>
        <div className="score-hero-panel">
          <div className="score-hero-ring">
            <span>FG</span>
          </div>
          <ul className="bullet-list">
            <li>Matières spécifiques affichées selon la section choisie</li>
            <li>Vue organisée entre matières principales et communes</li>
            <li>Résultats comparés aux seuils observés des filières</li>
          </ul>
        </div>
      </section>

      <section className="calculator-shell">
        <form className="card calculator-main-card" onSubmit={handleSubmit}>
          <div className="section-heading-row compact-heading-row">
            <div>
              <span className="eyebrow">Étape 1</span>
              <h2>Choisissez votre section</h2>
            </div>
            <div className="summary-pill">Section active : {selectedSection}</div>
          </div>

          <div className="calculator-section-picker">
            {sections.map((section) => (
              <button
                key={section.label}
                type="button"
                className={`chip-button chip-button-large ${selectedSection === section.label ? 'chip-button-active' : ''}`}
                onClick={() => setSelectedSection(section.label)}
              >
                {section.label}
              </button>
            ))}
          </div>

          {sectionConfig?.specific?.length > 0 && (
            <div className="calculator-block">
              <div className="calculator-block-heading">
                <h3>Matières principales de la section</h3>
                <p className="muted">Ces matières pilotent le cœur du calcul selon votre profil bac.</p>
              </div>
              {renderInputs(sectionConfig.specific, 'primary')}
            </div>
          )}

          {sectionConfig?.common?.length > 0 && (
            <div className="calculator-block">
              <div className="calculator-block-heading">
                <h3>Matières communes</h3>
                <p className="muted">Ces matières sont partagées entre plusieurs sections.</p>
              </div>
              {renderInputs(sectionConfig.common, 'soft')}
            </div>
          )}

          {sectionConfig?.optional && (
            <div className="calculator-block calculator-optional-block">
              <div className="calculator-block-heading">
                <h3>Matière optionnelle</h3>
                <p className="muted">Seuls les points au-dessus de 10 sont comptés comme bonus.</p>
              </div>
              {renderInputs([sectionConfig.optional], 'bonus')}
            </div>
          )}

          {error && <div className="alert alert-error">{error}</div>}

          <div className="form-actions calculator-actions-row">
            <button className="button" type="submit" disabled={submitting}>
              {submitting ? 'Calcul en cours...' : 'Calculer mon score'}
            </button>
            <Link className="button button-secondary" to="/programs">
              Voir toutes les filières
            </Link>
          </div>
        </form>

        <aside className="card calculator-side-card">
          <span className="eyebrow">Étape 2</span>
          <h2>Conseils avant de calculer</h2>
          <ul className="bullet-list">
            <li>Renseignez vos notes réelles ou une estimation crédible.</li>
            <li>Vérifiez bien votre section avant de lancer le calcul.</li>
            <li>Utilisez ensuite le chatbot pour transformer votre score en stratégie d’orientation.</li>
          </ul>
          <div className="calculator-mini-stats">
            <div>
              <strong>{sectionConfig?.specific?.length || 0}</strong>
              <span>matières spécifiques</span>
            </div>
            <div>
              <strong>{sectionConfig?.common?.length || 0}</strong>
              <span>matières communes</span>
            </div>
            <div>
              <strong>{sectionConfig?.optional ? 1 : 0}</strong>
              <span>bonus optionnel</span>
            </div>
          </div>
        </aside>
      </section>

      {result && (
        <>
          <section className="card result-summary-card result-summary-card-v2">
            <div className="result-summary-top">
              <div>
                <div className="summary-pill">Résultat calculé</div>
                <h2>{result.section}</h2>
                <p className="muted">Votre estimation est prête : moyenne générale, FG et programmes à portée.</p>
              </div>
              <div className="result-score-pill-grid">
                <div className="result-score-pill">
                  <span>Moyenne</span>
                  <strong>{result.average}/20</strong>
                </div>
                <div className="result-score-pill result-score-pill-primary">
                  <span>Score global FG</span>
                  <strong>{result.fg}</strong>
                </div>
              </div>
            </div>
          </section>

          <section className="cards-grid recommendations-grid">
            {result.results.map((item) => (
              <article className="card recommendation-card recommendation-card-v2" key={item.program.id}>
                <div className="card-header-row">
                  <span className="tag tag-soft">{item.program.category}</span>
                  <span className="summary-pill">{item.status_label}</span>
                </div>
                <h3>{item.program.degree_name}</h3>
                <p className="program-title">{item.program.institution} · {item.program.city}</p>
                <div className="program-stat-row result-program-stats">
                  <div>
                    <small className="muted">Votre score</small>
                    <strong>{item.estimated_score}</strong>
                  </div>
                  <div>
                    <small className="muted">Seuil</small>
                    <strong>{item.required_score}</strong>
                  </div>
                  <div>
                    <small className="muted">Écart</small>
                    <strong>{item.delta >= 0 ? '+' : ''}{item.delta}</strong>
                  </div>
                </div>
                <ul className="bullet-list compact-bullets">
                  <li>Formule utilisée : {item.formula_used || 'FG'}</li>
                  <li>Capacité : {item.program.total_capacity ?? '—'} places</li>
                </ul>
                <div className="card-actions">
                  <Link className="button button-secondary" to={`/programs/${item.program.id}`}>
                    Voir la fiche
                  </Link>
                </div>
              </article>
            ))}
          </section>
        </>
      )}
    </div>
  );
};

export default ScoreCalculatorPage;
