import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';

import { useAuth } from '../context/AuthContext';

const RegisterPage = () => {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({ full_name: '', email: '', password: '' });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleChange = (event) => {
    setForm((prev) => ({ ...prev, [event.target.name]: event.target.value }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError('');
    setLoading(true);

    try {
      await register(form.full_name, form.email, form.password);
      navigate('/score-calculator');
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="auth-wrapper auth-wrapper-premium">
      <div className="auth-split-card auth-split-card-register">
        <aside className="auth-visual-side auth-visual-register">
          <span className="tag tag-highlight chatbot-highlight">Créer votre espace</span>
          <h1>Démarrez une expérience d’orientation plus moderne et plus guidée.</h1>
          <p>
            En créant votre compte, vous pourrez enregistrer vos scores, retrouver vos résultats et construire
            une vraie stratégie d’orientation avec EduGuide.
          </p>
          <div className="auth-visual-robot">🪄🎓</div>
          <ul className="bullet-list auth-visual-list">
            <li>Historique personnel de vos calculs</li>
            <li>Accès au chatbot d’orientation</li>
            <li>Comparaison des filières plus simple</li>
          </ul>
        </aside>

        <form className="card auth-card auth-form-panel" onSubmit={handleSubmit}>
          <div className="auth-form-head">
            <span className="eyebrow">Inscription</span>
            <h2>Créer mon compte EduGuide</h2>
            <p className="muted">Quelques secondes suffisent pour activer votre espace personnel.</p>
          </div>

          <label>
            Nom complet
            <input type="text" name="full_name" value={form.full_name} onChange={handleChange} required />
          </label>

          <label>
            Email
            <input type="email" name="email" value={form.email} onChange={handleChange} required />
          </label>

          <label>
            Mot de passe
            <input
              type="password"
              name="password"
              value={form.password}
              onChange={handleChange}
              required
              minLength={6}
            />
          </label>

          {error && <div className="alert alert-error">{error}</div>}

          <button className="button" type="submit" disabled={loading}>
            {loading ? 'Création...' : 'Créer mon compte'}
          </button>

          <p className="muted centered-text">
            Déjà inscrit ? <Link to="/login">Se connecter</Link>
          </p>
        </form>
      </div>
    </section>
  );
};

export default RegisterPage;
