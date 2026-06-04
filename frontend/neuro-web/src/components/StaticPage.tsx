interface StaticPageProps {
  title: string;
  summary: string;
  bullets: string[];
}

export function StaticPage({ title, summary, bullets }: StaticPageProps) {
  return (
    <main className="content">
      <header className="hero">
        <div>
          <p className="eyebrow">Platform page</p>
          <h2>{title}</h2>
          <p className="hero-copy">{summary}</p>
        </div>
      </header>

      <section className="tab-card">
        <h3>Current scope</h3>
        <ul className="detail-list">
          {bullets.map((bullet) => (
            <li key={bullet}>{bullet}</li>
          ))}
        </ul>
      </section>
    </main>
  );
}
