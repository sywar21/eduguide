import { useEffect, useMemo, useState } from 'react';

import { api } from '../api/client';
import EmptyState from '../components/EmptyState';
import Loader from '../components/Loader';
import ProgramCard from '../components/ProgramCard';

const ProgramsPage = () => {
  const [programs, setPrograms] = useState([]);
  const [meta, setMeta] = useState({ categories: [], cities: [], bac_types: [] });
  const [filters, setFilters] = useState({ search: '', category: '', city: '', bac_type: '' });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true);
      setError('');
      try {
        const [programList, metaOptions] = await Promise.all([
          api.get('/programs'),
          api.get('/meta/options'),
        ]);
        setPrograms(programList);
        setMeta(metaOptions);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  const filteredPrograms = useMemo(() => {
    return programs.filter((program) => {
      const matchesSearch = filters.search
        ? `${program.degree_name} ${program.title} ${program.institution} ${program.university} ${program.code}`
            .toLowerCase()
            .includes(filters.search.toLowerCase())
        : true;
      const matchesCategory = filters.category ? program.category === filters.category : true;
      const matchesCity = filters.city ? program.city === filters.city : true;
      const matchesBac = filters.bac_type ? program.bac_types.includes(filters.bac_type) : true;
      return matchesSearch && matchesCategory && matchesCity && matchesBac;
    });
  }, [filters, programs]);

  const handleChange = (event) => {
    setFilters((prev) => ({ ...prev, [event.target.name]: event.target.value }));
  };

  const resetFilters = () => {
    setFilters({ search: '', category: '', city: '', bac_type: '' });
  };

  if (loading) return <Loader label="Chargement des filières..." />;

  return (
    <div className="page-stack programs-page-redesign">
      <section className="card programs-hero-card">
        <div className="programs-hero-copy">
          <span className="tag tag-highlight chatbot-highlight">Base universitaire 2025</span>
          <h1>Explorez les filières avec une recherche plus visuelle, plus utile et plus inspirante.</h1>
          <p>
            Recherchez par domaine, ville, code, institution ou type de bac. Utilisez cette page
            comme une vraie carte interactive des opportunités universitaires.
          </p>
        </div>
        <div className="programs-hero-side">
          <div className="programs-hero-badge-card">
            <strong>{filteredPrograms.length}</strong>
            <span>résultat(s)</span>
          </div>
          <div className="programs-hero-badge-card">
            <strong>{meta.categories.length}</strong>
            <span>domaines</span>
          </div>
          <div className="programs-hero-badge-card">
            <strong>{meta.cities.length}</strong>
            <span>villes</span>
          </div>
        </div>
      </section>

      <section className="card programs-filter-card">
        <div className="section-heading-row compact-heading-row">
          <div>
            <span className="eyebrow">Filtres intelligents</span>
            <h2>Affinez votre exploration</h2>
          </div>
          <button type="button" className="button button-secondary" onClick={resetFilters}>
            Réinitialiser
          </button>
        </div>

        <div className="filters-grid filters-grid-programs programs-filter-grid-v2">
          <label>
            Recherche globale
            <input
              type="text"
              name="search"
              placeholder="Filière, code, institution, ville..."
              value={filters.search}
              onChange={handleChange}
            />
          </label>

          <label>
            Domaine
            <select name="category" value={filters.category} onChange={handleChange}>
              <option value="">Toutes les catégories</option>
              {meta.categories.map((category) => (
                <option key={category} value={category}>{category}</option>
              ))}
            </select>
          </label>

          <label>
            Ville
            <select name="city" value={filters.city} onChange={handleChange}>
              <option value="">Toutes les villes</option>
              {meta.cities.map((city) => (
                <option key={city} value={city}>{city}</option>
              ))}
            </select>
          </label>

          <label>
            Type de bac
            <select name="bac_type" value={filters.bac_type} onChange={handleChange}>
              <option value="">Tous les bacs</option>
              {meta.bac_types.map((bacType) => (
                <option key={bacType} value={bacType}>{bacType}</option>
              ))}
            </select>
          </label>
        </div>

        <div className="programs-filter-summary">
          <span className="summary-pill">{filteredPrograms.length} filière(s) affichée(s)</span>
          <span className="muted">Conseil : combinez la ville + le domaine pour des résultats plus ciblés.</span>
        </div>
      </section>

      {error && <div className="alert alert-error">{error}</div>}

      {filteredPrograms.length === 0 ? (
        <EmptyState
          title="Aucune filière trouvée"
          message="Essayez de modifier vos filtres ou de changer le mot-clé de recherche."
        />
      ) : (
        <section className="cards-grid programs-grid-premium">
          {filteredPrograms.map((program) => (
            <ProgramCard key={program.id} program={program} />
          ))}
        </section>
      )}
    </div>
  );
};

export default ProgramsPage;
