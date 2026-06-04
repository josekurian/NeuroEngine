interface SimpleInfoPageProps {
  title: string;
  summary: string;
  bullets: string[];
}

export function SimpleInfoPage({ title, summary, bullets }: SimpleInfoPageProps) {
  return (
    <section className="page">
      <header className="page-header">
        <p className="eyebrow">Platform Workspace</p>
        <h2>{title}</h2>
        <p>{summary}</p>
      </header>
      <div className="panel">
        <ul className="bullet-list">
          {bullets.map((bullet) => (
            <li key={bullet}>{bullet}</li>
          ))}
        </ul>
      </div>
    </section>
  );
}
