const toolTracks = [
  {
    title: "Agentic Research Workflows",
    summary: "Use current agent tooling for literature review, protocol drafting, cohort QA, and analysis automation.",
    bullets: [
      "OpenAI Responses API with web search, file search, code interpreter, and remote MCP support.",
      "Trace research runs so methods, prompts, and outputs can be reviewed later.",
      "Keep tool access bounded to approved scholarly and biomedical sources.",
    ],
  },
  {
    title: "Scholarly Retrieval",
    summary: "Treat paper search and citation graph traversal as first-class research infrastructure.",
    bullets: [
      "Semantic Scholar API for papers, citations, authors, recommendations, and bulk datasets.",
      "NCBI E-utilities and PubMed APIs for PubMed, citation matching, and Entrez-linked biomedical records.",
      "Store search provenance so review updates and replication remain possible.",
    ],
  },
  {
    title: "Biomedical Model Stacks",
    summary: "Expand beyond generic LLMs into domain packages for biology, multimodal medicine, and academic experimentation.",
    bullets: [
      "Hugging Face Transformers and Datasets for reproducible model, dataset, and benchmark workflows.",
      "NVIDIA BioNeMo for biomolecular and drug-discovery model adaptation on accelerated infrastructure.",
      "Keras 3 and PyTorch ecosystems for cross-backend experiments and training portability.",
    ],
  },
];

const implementationSteps = [
  "Add a research-only tool policy layer in the gateway so literature APIs and academic datasets are separated from clinical production paths.",
  "Create repeatable pipelines for paper ingestion, PDF parsing, embedding generation, and citation-network enrichment.",
  "Expand the multimodal and neuro-phenotyping services with academic benchmark packs, ablation runs, and experiment metadata capture.",
  "Add model-evaluation notebooks or code-interpreter-driven jobs for cohort statistics, figure generation, and reproducible tables.",
];

const governanceBullets = [
  "Bridge external tools through sandboxed research connectors before permitting direct project use.",
  "Require dataset cards, provenance metadata, and licensing checks for every imported academic corpus.",
  "Keep IRB, PHI, and de-identification rules explicit when research projects touch patient-originating data.",
  "Preserve exact source versions, dates, and API query parameters so papers and results can be re-run later.",
];

export function ResearchAcademicPage() {
  return (
    <section className="page">
      <header className="page-header">
        <p className="eyebrow">Research Workspace</p>
        <h2>Latest AI Tooling For Medical Research And Academic Projects</h2>
        <p>
          This update focuses on current research tooling that fits NeuroEngine’s academic and
          translational roadmap: agentic analysis, scholarly retrieval, biomedical model stacks,
          and reproducible evaluation workflows.
        </p>
      </header>

      <div className="capability-grid">
        {toolTracks.map((track) => (
          <article key={track.title}>
            <span>{track.title}</span>
            <p>{track.summary}</p>
            <ul className="bullet-list">
              {track.bullets.map((bullet) => (
                <li key={bullet}>{bullet}</li>
              ))}
            </ul>
          </article>
        ))}
      </div>

      <div className="panel">
        <h3>Recommended Expansion Steps</h3>
        <ul className="bullet-list">
          {implementationSteps.map((step) => (
            <li key={step}>{step}</li>
          ))}
        </ul>
      </div>

      <div className="panel">
        <h3>Research Governance Requirements</h3>
        <ul className="bullet-list">
          {governanceBullets.map((bullet) => (
            <li key={bullet}>{bullet}</li>
          ))}
        </ul>
      </div>
    </section>
  );
}
