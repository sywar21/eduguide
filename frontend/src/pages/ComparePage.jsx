import { useEffect, useMemo, useState } from 'react';

import { api } from '../api/client';
import ComparisonTable from '../components/ComparisonTable';
import Loader from '../components/Loader';

const ComparePage = () => {
  const [programs, setPrograms] = useState([]);
  const [selectedIds, setSelectedIds] = useState(['', '', '']);
  const [comparison, setComparison] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchPrograms = async () => {
      setLoading(true);
      try {
        const result = await api.get('/programs');
        setPrograms(result);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    fetchPrograms();
  }, []);

  const options = useMemo(() => programs.map((program) => ({
    value: program.id,
    label: `${program.degree_name} — ${program.institution}`,
  })), [programs]);

  const handleChange = (index, value) => {
    setSelectedIds((prev) => prev.map((item, i) => (i === index ? value : item)));
  };

  const handleCompare = async () => {
    setError('');
    const ids = selectedIds.filter(Boolean).map(Number);
    if (ids.length < 2) {
      setError('Sélectionnez au moins deux filières.');
      return;
    }

    try {
      const result = await api.post('/programs/compare', { program_ids: ids });
      setComparison(result);
    } catch (err) {
      setError(err.message);
    }
  };

  if (loading) return <Loader label="Chargement des filières à comparer..." />;

  return (
    <div className="page-stack">
      <section className="card">
        <h1>Comparer les filières</h1>
        <p className="muted">
          Sélectionnez deux ou trois filières et comparez leurs caractéristiques essentielles.
        </p>

        <div className="compare-grid">
          {selectedIds.map((value, index) => (
            <select key={index} value={value} onChange={(event) => handleChange(index, event.target.value)}>
              <option value="">Choisir une filière</option>
              {options.map((option) => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
          ))}
        </div>

        {error && <div className="alert alert-error">{error}</div>}

        <div className="form-actions">
          <button className="button" type="button" onClick={handleCompare}>
            Comparer maintenant
          </button>
        </div>
      </section>

      {comparison.length > 1 && <ComparisonTable programs={comparison} />}
    </div>
  );
};

export default ComparePage;
