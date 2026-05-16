const Loader = ({ label = 'Chargement...' }) => (
  <div className="loader-wrapper">
    <div className="loader" />
    <p>{label}</p>
  </div>
);

export default Loader;
