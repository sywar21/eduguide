import { useEffect, useState } from 'react';

import { api } from '../api/client';
import EmptyState from '../components/EmptyState';
import Loader from '../components/Loader';
import RecommendationCard from '../components/RecommendationCard';

const HistoryPage = () => {
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadHistory = async () => {
    setLoading(true);
    setError('');
    try {
      const result = await api.get('/history');
      setHistory(result);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadHistory();
  }, []);

  const handleDelete = async (assessmentId) => {
    try {
      await api.del(`/history/${assessmentId}`);
      loadHistory();
    } catch (err) {
      setError(err.message);
    }
  };

  if (loading) return <Loader label="Chargement de l’historique..." />;

  return (
    <div className="page-stack">
      <section className="card">
        <h1>Historique des calculs</h1>
        <p className="muted">Retrouvez vos calculs de score précédents et les filières les plus proches de votre profil.</p>
      </section>

      {error && <div className="alert alert-error">{error}</div>}

      {history.length === 0 ? (
        <EmptyState
          title="Aucun calcul enregistré"
          message="Réalisez votre premier calcul de score pour enregistrer un historique."
        />
      ) : (
        history.map((item) => (
          <section className="card history-card" key={item.id}>
            <div className="history-header">
              <div>
                <h2>{item.summary?.section || item.bac_section}</h2>
                <p className="muted">
                  {new Date(item.created_at).toLocaleString('fr-FR')} · moyenne {item.overall_average}/20 · FG {item.estimated_admission_score}
                </p>
              </div>
              <button className="button button-secondary" onClick={() => handleDelete(item.id)}>
                Supprimer
              </button>
            </div>

            <div className="cards-grid recommendations-grid">
              {item.recommendations.map((recommendation) => (
                <RecommendationCard key={`${item.id}-${recommendation.program.id}`} recommendation={recommendation} />
              ))}
            </div>
          </section>
        ))
      )}
    </div>
  );
};

export default HistoryPage;
