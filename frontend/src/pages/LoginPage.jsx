import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';

import { useAuth } from '../context/AuthContext';

const LoginPage = () => {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({ email: '', password: '' });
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
      await login(form.email, form.password);
      navigate('/score-calculator');
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="auth-wrapper auth-wrapper-premium">
      <div className="auth-split-card">
        <aside className="auth-visual-side auth-visual-login">
          <span className="tag tag-highlight chatbot-highlight">Espace élève</span>
          <h1>Reconnectez-vous à votre parcours d’orientation.</h1>
          <p>
            Retrouvez vos calculs, vos comparaisons, vos résultats enregistrés et vos échanges avec EduBot.
          </p>
          <div className="auth-visual-badges">
            <div className="auth-mini-panel">
              <span>📊</span>
              <strong>Scores sauvegardés</strong>
            </div>
            <div className="auth-mini-panel">
              <span>🤖</span>
              <strong>Chatbot accessible</strong>
            </div>
            <div className="auth-mini-panel">
              <span>🎯</span>
              <strong>Filières ciblées</strong>
            </div>
          </div>
        </aside>

        <form className="card auth-card auth-form-panel" onSubmit={handleSubmit}>
          <div className="auth-form-head">
            <span className="eyebrow">Connexion</span>
            <h2>Bon retour sur EduGuide</h2>
            <p className="muted">Accédez à votre espace personnel pour reprendre votre réflexion universitaire.</p>
          </div>

          <label>
            Email
            <input type="email" name="email" value={form.email} onChange={handleChange} required />
          </label>

          <label>
            Mot de passe
            <input type="password" name="password" value={form.password} onChange={handleChange} required />
          </label>

          {error && <div className="alert alert-error">{error}</div>}

          <button className="button" type="submit" disabled={loading}>
            {loading ? 'Connexion...' : 'Se connecter'}
          </button>

          <p className="muted centered-text">
            Pas encore de compte ? <Link to="/register">Créer un compte</Link>
          </p>
        </form>
      </div>
    </section>
  );
};

export default LoginPage;
