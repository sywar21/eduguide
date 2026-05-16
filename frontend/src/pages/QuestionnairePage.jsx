import { useEffect, useMemo, useState } from 'react';

import { api } from '../api/client';
import Loader from '../components/Loader';
import RecommendationCard from '../components/RecommendationCard';

const initialForm = {
  bac_type: '',
  overall_average: 12,
  math_grade: 12,
  science_grade: 12,
  computer_science_grade: 12,
  economics_grade: 12,
  languages_grade: 12,
  writing_grade: 12,
  philosophy_grade: 12,
  social_sciences_grade: 12,
  arts_grade: 12,
  biology_grade: 12,
  sport_grade: 12,
  preferred_subjects: [],
  interests: [],
};

const QuestionnairePage = () => {
  const [meta, setMeta] = useState({ bac_types: [], interests: [], preferred_subjects: [] });
  const [form, setForm] = useState(initialForm);
  const [result, setResult] = useState(null);
  const [loadingMeta, setLoadingMeta] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchMeta = async () => {
      setLoadingMeta(true);
      try {
        const options = await api.get('/meta/options');
        setMeta(options);
        setForm((prev) => ({ ...prev, bac_type: options.bac_types[0] || '' }));
      } catch (err) {
        setError(err.message);
      } finally {
        setLoadingMeta(false);
      }
    };

    fetchMeta();
  }, []);

  const numericFields = useMemo(
    () => [
      ['overall_average', 'Moyenne générale'],
      ['math_grade', 'Mathématiques'],
      ['science_grade', 'Sciences'],
      ['computer_science_grade', 'Informatique'],
      ['economics_grade', 'Économie'],
      ['languages_grade', 'Langues'],
      ['writing_grade', 'Expression écrite'],
      ['philosophy_grade', 'Philosophie'],
      ['social_sciences_grade', 'Sciences sociales'],
      ['arts_grade', 'Arts'],
      ['biology_grade', 'Biologie'],
      ['sport_grade', 'Sport'],
    ],
    []
  );

  const handleFieldChange = (event) => {
    const { name, value } = event.target;
    setForm((prev) => ({ ...prev, [name]: value }));
  };

  const toggleArrayValue = (field, value) => {
    setForm((prev) => {
      const currentValues = prev[field] || [];
      const nextValues = currentValues.includes(value)
        ? currentValues.filter((item) => item !== value)
        : [...currentValues, value];
      return { ...prev, [field]: nextValues };
    });
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setSubmitting(true);
    setError('');

    try {
      const payload = Object.fromEntries(
        Object.entries(form).map(([key, value]) => [key, numericFields.some(([field]) => field === key) ? Number(value) : value])
      );
      const response = await api.post('/recommendations/analyze', payload);
      setResult(response);
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  if (loadingMeta) return <Loader label="Chargement du questionnaire..." />;

  return (
    <div className="page-stack">
      <section className="card questionnaire-intro">
        <h1>Questionnaire d’orientation</h1>
        <p className="muted">
          Complétez votre profil académique pour obtenir des recommandations alignées avec la base
          réelle des filières 2025.
        </p>
      </section>

      <form className="card questionnaire-form" onSubmit={handleSubmit}>
        <div className="filters-grid filters-grid-2">
          <label>
            Section du baccalauréat
            <select name="bac_type" value={form.bac_type} onChange={handleFieldChange}>
              {meta.bac_types.map((bacType) => (
                <option key={bacType} value={bacType}>
                  {bacType}
                </option>
              ))}
            </select>
          </label>
        </div>

        <div className="questionnaire-grid">
          {numericFields.map(([field, label]) => (
            <label key={field}>
              {label}
              <input
                type="number"
                name={field}
                min="0"
                max="20"
                step="0.5"
                value={form[field]}
                onChange={handleFieldChange}
              />
            </label>
          ))}
        </div>

        <div className="questionnaire-grid questionnaire-grid-two">
          <div>
            <h3>Matières préférées</h3>
            <div className="chip-selector-grid">
              {meta.preferred_subjects.map((subject) => (
                <button
                  key={subject}
                  type="button"
                  className={`chip-button ${form.preferred_subjects.includes(subject) ? 'chip-button-active' : ''}`}
                  onClick={() => toggleArrayValue('preferred_subjects', subject)}
                >
                  {subject}
                </button>
              ))}
            </div>
          </div>

          <div>
            <h3>Centres d’intérêt</h3>
            <div className="chip-selector-grid">
              {meta.interests.map((interest) => (
                <button
                  key={interest}
                  type="button"
                  className={`chip-button ${form.interests.includes(interest) ? 'chip-button-active' : ''}`}
                  onClick={() => toggleArrayValue('interests', interest)}
                >
                  {interest}
                </button>
              ))}
            </div>
          </div>
        </div>

        {error && <div className="alert alert-error">{error}</div>}

        <div className="form-actions">
          <button className="button" type="submit" disabled={submitting}>
            {submitting ? 'Analyse en cours...' : 'Obtenir mes recommandations'}
          </button>
        </div>
      </form>

      {result && (
        <>
          <section className="card result-summary-card">
            <div className="summary-pill">Profil dominant</div>
            <h2>{result.summary.dominant_profile}</h2>
            <p className="muted">
              Bac : {result.summary.selected_bac} · moyenne générale : {result.assessment.overall_average}/20 · score estimé d’admission : {result.summary.estimated_admission_score}
            </p>
            <p>
              Forces principales : {result.summary.top_strengths?.join(', ') || 'Profil polyvalent'}
            </p>
          </section>

          <section className="cards-grid recommendations-grid">
            {result.recommendations.map((recommendation) => (
              <RecommendationCard
                key={recommendation.program.id}
                recommendation={recommendation}
              />
            ))}
          </section>
        </>
      )}
    </div>
  );
};

export default QuestionnairePage;
