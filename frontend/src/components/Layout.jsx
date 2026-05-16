import Navbar from './Navbar';

const Layout = ({ children }) => (
  <div className="app-shell">
    <Navbar />
    <main className="container app-content">{children}</main>
    <footer className="app-footer">
      <div className="container footer-inner">
        <div>
          <strong>EduGuide TN</strong>
          <p>Plateforme intelligente d’orientation universitaire basée sur les données officielles 2025.</p>
        </div>
        <div className="footer-links">
          <span>React · Flask · MySQL · scikit-learn</span>
        </div>
      </div>
    </footer>
  </div>
);

export default Layout;
