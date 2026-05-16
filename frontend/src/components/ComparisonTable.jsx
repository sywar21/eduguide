const ComparisonTable = ({ programs }) => {
  const rows = [
    { label: 'Code', key: 'code' },
    { label: 'Intitulé', key: 'degree_name' },
    { label: 'Institution', key: 'institution' },
    { label: 'Université', key: 'university' },
    { label: 'Ville', key: 'city' },
    { label: 'Catégorie', key: 'category' },
    { label: 'Durée', render: (program) => `${program.duration_years} ans` },
    { label: 'Langue', key: 'study_language' },
    { label: 'Formule', key: 'formula' },
    { label: 'Score minimum', render: (program) => program.score_min ?? '—' },
    { label: 'Score moyen', render: (program) => program.score_moyen ?? '—' },
    { label: 'Capacité totale', render: (program) => program.total_capacity ?? '—' },
    { label: 'Bacs acceptés', render: (program) => program.bac_types.join(', ') },
    { label: 'Intérêts liés', render: (program) => program.interest_tags.join(', ') },
  ];

  return (
    <div className="comparison-wrapper card">
      <h3>Comparaison des filières</h3>
      <div className="table-responsive">
        <table className="comparison-table">
          <thead>
            <tr>
              <th>Critère</th>
              {programs.map((program) => (
                <th key={program.id}>{program.degree_name}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => (
              <tr key={row.label}>
                <td>{row.label}</td>
                {programs.map((program) => (
                  <td key={`${row.label}-${program.id}`}>
                    {row.render ? row.render(program) : program[row.key] || '—'}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default ComparisonTable;
