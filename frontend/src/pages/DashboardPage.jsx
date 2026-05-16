import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';

import { api } from '../api/client';
import Loader from '../components/Loader';
import ProgramCard from '../components/ProgramCard';
import { useAuth } from '../context/AuthContext';

const steps = [
  {
    icon: '🧭',
    title: 'Créez votre profil',
    text: 'Inscrivez-vous pour sauvegarder vos calculs, comparer vos pistes et retrouver votre historique.',
  },
  {
    icon: '🧮',
    title: 'Calculez votre score',
    text: 'Choisissez votre section du bac, saisissez vos notes et obtenez une estimation immédiate de votre FG.',
  },
  {
    icon: '🤖',
    title: 'Discutez avec EduBot',
    text: 'Transformez votre score, votre section et vos intérêts en vraies pistes d’orientation personnalisées.',
  },
];

const featureCards = [
  {
    icon: '📘',
    title: 'Base officielle 2025',
    text: 'Des filières, seuils et établissements issus de la base réelle liée au guide officiel.',
  },
  {
    icon: '🏙️',
    title: 'Recherche par ville',
    text: 'Repérez rapidement les filières par institution, université et ville.',
  },
  {
    icon: '📊',
    title: 'Score lisible',
    text: 'Une expérience centrée sur le score réel de l’élève et sa capacité à se projeter.',
  },
  {
    icon: '💬',
    title: 'Assistant créatif',
    text: 'Le chatbot vous aide à formuler des choix plus stratégiques, pas seulement à afficher des listes.',
  },
];

const DashboardPage = () => {
  const { isAuthenticated, user } = useAuth();
  const [stats, setStats] = useState(null);
  const [featuredPrograms, setFeaturedPrograms] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadHome = async () => {
      setLoading(true);
      try {
        const [statsResult, featuredResult] = await Promise.all([
          api.get('/meta/stats'),
          api.get('/programs?limit=6'),
        ]);
        setStats(statsResult);
        setFeaturedPrograms(featuredResult);
      } catch (error) {
        setStats(null);
        setFeaturedPrograms([]);
      } finally {
        setLoading(false);
      }
    };

    loadHome();
  }, []);

  return (
    <div className="page-stack page-home home-page-redesign">
      <section className="card gradient-card hero-section home-hero-premium">
        <div className="hero-copy-block">
          <span className="tag tag-highlight">Plateforme intelligente d’orientation universitaire</span>
          <h1>Choisissez une filière avec plus de clarté, plus de méthode et un vrai assistant à vos côtés.</h1>
          <p>
            EduGuide combine base réelle 2025, calcul de score par section du bac, exploration des
            filières et assistant conversationnel pour accompagner l’élève dans une décision plus fiable.
          </p>
          <div className="hero-actions">
            {isAuthenticated ? (
              <>
                <Link className="button" to="/score-calculator">Calculer mon score</Link>
                <Link className="button button-secondary button-light" to="/chatbot">Parler à EduBot</Link>
              </>
            ) : (
              <>
                <Link className="button" to="/register">Créer un compte</Link>
                <Link className="button button-secondary button-light" to="/programs">Explorer les filières</Link>
              </>
            )}
          </div>
        </div>

        <div className="hero-visual-panel">
          <div className="hero-visual-card hero-visual-card-main">
            <div className="hero-visual-emoji">🎓</div>
            <div>
              <strong>{isAuthenticated ? `Bienvenue ${user?.full_name}` : 'Orientation plus intelligente'}</strong>
              <p>Une plateforme pensée pour relier notes, score, villes, filières et conseils d’orientation.</p>
            </div>
          </div>
          <div className="hero-visual-grid">
            <div className="hero-mini-stat-card">
              <span>🤖</span>
              <strong>EduBot</strong>
              <small>Assistant guidé</small>
            </div>
            <div className="hero-mini-stat-card">
              <span>📈</span>
              <strong>FG</strong>
              <small>Score calculé</small>
            </div>
            <div className="hero-mini-stat-card">
              <span>🏛️</span>
              <strong>{stats?.institutions ?? '282'}</strong>
              <small>institutions</small>
            </div>
            <div className="hero-mini-stat-card">
              <span>📚</span>
              <strong>{stats?.programs ?? '689'}</strong>
              <small>filières</small>
            </div>
          </div>
        </div>
      </section>

      {loading ? (
        <Loader label="Chargement du tableau d’accueil..." />
      ) : (
        <>
          <section className="stats-grid stats-grid-extended home-stats-premium">
            <article className="card stat-card stat-card-premium">
              <span className="stat-icon">🎯</span>
              <strong>{stats?.programs ?? '689'}</strong>
              <span>filières réelles</span>
            </article>
            <article className="card stat-card stat-card-premium">
              <span className="stat-icon">🏫</span>
              <strong>{stats?.institutions ?? '282'}</strong>
              <span>institutions</span>
            </article>
            <article className="card stat-card stat-card-premium">
              <span className="stat-icon">🧾</span>
              <strong>{stats?.bac_sections ?? '8'}</strong>
              <span>sections du bac</span>
            </article>
            <article className="card stat-card stat-card-premium">
              <span className="stat-icon">📌</span>
              <strong>{stats?.score_rows ?? '3176'}</strong>
              <span>scores de référence</span>
            </article>
          </section>

          <section className="feature-band-grid">
            {featureCards.map((item) => (
              <article key={item.title} className="card feature-band-card">
                <div className="feature-band-icon">{item.icon}</div>
                <h3>{item.title}</h3>
                <p>{item.text}</p>
              </article>
            ))}
          </section>

          <section className="card walkthrough-card">
            <div className="section-heading-row">
              <div>
                <span className="eyebrow">Parcours en 3 étapes</span>
                <h2>Une expérience pensée pour guider l’élève de manière structurée</h2>
              </div>
              <Link className="button button-secondary" to={isAuthenticated ? '/score-calculator' : '/register'}>
                Commencer maintenant
              </Link>
            </div>
            <div className="steps-grid steps-grid-premium">
              {steps.map((step, index) => (
                <div key={step.title} className="step-card step-card-premium">
                  <div className="step-icon-wrap">
                    <span>{step.icon}</span>
                    <small>Étape {index + 1}</small>
                  </div>
                  <h4>{step.title}</h4>
                  <p>{step.text}</p>
                </div>
              ))}
            </div>
          </section>

          <section className="card preview-strip-card">
            <div className="preview-strip-grid">
              <div className="preview-strip-copy">
                <span className="eyebrow">Deux modules clés</span>
                <h2>Calculez d’abord. Discutez ensuite.</h2>
                <p>
                  Le calculateur vous donne une base chiffrée. EduBot transforme ensuite ce score
                  en pistes, en priorités et en conseils plus humains.
                </p>
              </div>
              <div className="preview-strip-mini-cards">
                <div className="preview-mini-card">
                  <span>🧮</span>
                  <strong>Calcul de score</strong>
                  <p>Saisie guidée par section du bac.</p>
                </div>
                <div className="preview-mini-card">
                  <span>💬</span>
                  <strong>Chatbot IA</strong>
                  <p>Questions rapides, réponses contextualisées.</p>
                </div>
              </div>
            </div>
          </section>

          <section className="card">
            <div className="section-heading-row">
              <div>
                <span className="eyebrow">Sélection rapide</span>
                <h2>Quelques filières à découvrir</h2>
              </div>
              <Link className="button button-secondary" to="/programs">
                Voir toutes les filières
              </Link>
            </div>
            <div className="cards-grid">
              {featuredPrograms.map((program) => (
                <ProgramCard key={program.id} program={program} />
              ))}
            </div>
          </section>
        </>
      )}
    </div>
  );
};

export default DashboardPage;
