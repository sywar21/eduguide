import { NavLink } from 'react-router-dom';

import { useAuth } from '../context/AuthContext';

const Navbar = () => {
  const { isAuthenticated, user, logout } = useAuth();

  return (
    <header className="navbar">
      <div className="container navbar-inner">
        <NavLink to="/" className="brand">
          <span className="brand-badge">EG</span>
          <div>
            <strong>EduGuide</strong>
            <small>Orientation universitaire intelligente</small>
          </div>
        </NavLink>

        <nav className="nav-links">
          <NavLink to="/programs">Filières</NavLink>
          <NavLink to="/compare">Comparer</NavLink>
          <NavLink to="/score-calculator">Calcul de score</NavLink>
          <NavLink to="/chatbot">Chatbot IA</NavLink>
          {isAuthenticated && <NavLink to="/history">Historique</NavLink>}
        </nav>

        <div className="nav-actions">
          {isAuthenticated ? (
            <>
              <div className="user-chip">{user?.full_name}</div>
              <button className="button button-secondary" onClick={logout}>
                Déconnexion
              </button>
            </>
          ) : (
            <>
              <NavLink className="button button-secondary" to="/login">
                Connexion
              </NavLink>
              <NavLink className="button" to="/register">
                Inscription
              </NavLink>
            </>
          )}
        </div>
      </div>
    </header>
  );
};

export default Navbar;
