const foundationTracks = [
  {
    title: "Semantic Normalization First",
    summary: "Adopt a semantic layer before analytics so source fields mean the same thing across providers, labs, claims feeds, devices, imaging systems, and research repositories.",
    bullets: [
      "Bind local codes and free text to canonical vocabularies such as SNOMED CT, ICD-10, LOINC, RxNorm, CPT, CDT, and MedDRA.",
      "Normalize site-specific identifiers, units, timestamps, and encounter boundaries before model features are created.",
      "Emit provenance and confidence for every harmonization decision so downstream users can trace and challenge it.",
    ],
  },
  {
    title: "Evidence-Preserving Labeling",
    summary: "Treat labeling as governed evidence assembly rather than spreadsheet annotation.",
    bullets: [
      "Create weak labels from structured codes, note spans, orders, medications, labs, and outcome windows.",
      "Route uncertain records into reviewer queues with source evidence, confidence, and ontology candidates attached.",
      "Version labels, adjudication rules, and reviewer decisions so academic studies and production models can be reproduced.",
    ],
  },
  {
    title: "Insight Preparation Layer",
    summary: "Build reusable patient, cohort, site, device, and population views before dashboarding, forecasting, or research extraction.",
    bullets: [
      "Prepare longitudinal timelines, condition states, biomarker summaries, utilization episodes, and quality gaps.",
      "Separate raw observations, harmonized facts, inferred states, and business insights into different layers.",
      "Publish FHIR-aligned canonical resources plus analytics-ready tables for research, operations, and care programs.",
    ],
  },
  {
    title: "Ontology And Entity Optimization",
    summary: "Create reusable healthcare entity models and optimize them continuously as new feeds, specialties, and research programs are added.",
    bullets: [
      "Build entity libraries for patient, encounter, diagnosis, medication, device, lab, imaging, claim, provider, coverage, biomarker, and trial objects.",
      "Support ontology expansion, synonym discovery, alias resolution, and specialty-specific concept packs.",
      "Track classification drift and optimize entity resolution using review feedback and benchmark packs.",
    ],
  },
];

const rolloutSteps = [
  "Ingest source metadata and sample payloads from EHR, claims, pharmacy, labs, imaging, pathology, genomics, devices, patient access, referrals, and research repositories.",
  "Profile every field for null patterns, code drift, unit drift, cardinality changes, and cross-site identifier instability.",
  "Create canonical healthcare profiles for patient, provider, encounter, diagnosis, procedure, medication, lab, imaging, coverage, authorization, and outcome entities.",
  "Implement ontology binding and semantic classification with reviewer fallback for low-confidence mappings.",
  "Build record linkage and many-source harmonization for longitudinal patient and encounter assembly.",
  "Generate evidence graphs, audit events, and quality scores for each canonical record.",
  "Publish analytics marts for data cleaning status, download readiness, labeling coverage, cohort definitions, entity analysis, and insight-ready population views.",
  "Add research and operations dashboards for missingness, semantic drift, site comparability, intervention opportunity detection, and ontology optimization feedback.",
];

const supportDomains = [
  "Clinical care support: diagnosis, procedure, referral, order, and longitudinal outcome preparation.",
  "Population health: risk cohorts, gap detection, adherence, utilization, and outreach targeting.",
  "Revenue and payer workflows: claims, authorizations, coding consistency, denial prevention, and audit support.",
  "Research and academics: literature-linked cohorts, trial eligibility, biomarker labeling, and reproducible study datasets.",
  "Patient and access workflows: scheduling, eligibility, navigation, prior authorization, and patient-access record assembly.",
  "Medical-dental interoperability: cross-domain referrals, claims, patient access, and TEFCA/QHIN-aligned exchange preparation.",
];

const deploymentModes = [
  "Managed SaaS: NeuroEngine operates connectors, semantic services, model versioning, monitoring, and governance end to end for organizations without hard residency constraints.",
  "Customer-hosted: the semantic preparation stack runs inside the customer VPC, Kubernetes cluster, Snowflake, Databricks, or warehouse footprint for strict sovereignty requirements.",
  "Hybrid federated: raw data stays local while governed artifacts, model updates, evidence graphs, and aggregate signals synchronize through a control plane.",
];

const datasetSources = [
  "PhysioNet MIMIC-IV and MIMIC-CXR for critical care, longitudinal EHR, and imaging research.",
  "CMS research and limited data products for claims, utilization, and payer-oriented studies.",
  "NCBI GEO and related NIH repositories for genomics and translational data.",
  "NLM Dataset Catalog and NIAID Discovery Portal for cross-repository biomedical dataset discovery.",
  "Visible Human Project and TCIA-style imaging repositories for anatomy and imaging pipelines.",
];

const pipelineActivities = [
  "Dataset registration and access validation",
  "Secure download or connector ingest",
  "Schema profiling and metadata extraction",
  "Data quality checks and quarantine",
  "De-identification or masking when required",
  "Terminology binding and semantic classification",
  "Entity extraction and entity resolution",
  "Record linkage and longitudinal harmonization",
  "Cleaning, normalization, and unit conversion",
  "Customer-specific customization rules",
  "Weak labeling and reviewer adjudication",
  "Feature engineering and cohort assembly",
  "Insight preparation, summarization, and publish",
];

const pipelineControls = [
  "Each dataset run should expose checkboxes or policy flags so one or more activities can be skipped intentionally.",
  "Skip decisions must be recorded with actor, reason, timestamp, and downstream impact warnings.",
  "Mandatory dependencies should block unsafe skips, such as bypassing de-identification for research exports or bypassing terminology binding for cross-site analytics.",
];

const aiTooling = [
  "Use OpenAI Responses API as the primary agent interface for tool-using preparation workflows, with file search, web search, function calling, remote MCP, and Code Interpreter-style analysis steps.",
  "Use reasoning-capable LLMs only after raw data has been profiled and staged, not as a substitute for deterministic validation.",
  "Use domain and open model stacks such as Hugging Face Transformers for classification, extraction, weak labeling, and specialty-specific fine-tuning where appropriate.",
  "Keep every LLM activity structured: fixed schemas for outputs, confidence capture, evidence links, and human review before promotion.",
];

const hitlGates = [
  "Human reviewers approve activity inputs before execution when the step changes ontology mappings, de-identification rules, or label definitions.",
  "Human reviewers approve outputs before the next activity when confidence is below threshold, drift is detected, or the activity materially changes patient, claim, or research meaning.",
  "Reviewer actions should support approve, reject, request re-run, edit mapping, and escalate to governance.",
  "Every activity should emit an input verification record and an output verification record.",
];

export function DataPreparationInsightsPage() {
  return (
    <section className="page">
      <header className="page-header">
        <p className="eyebrow">Data Foundation</p>
        <h2>Healthcare Data Preparation And Insights Plan</h2>
        <p>
          This plan captures the strongest recurring patterns from enterprise data preparation,
          lakehouse, MDM, healthcare interoperability, catalog, and stewardship platforms, and
          translates them into a generic implementation path for healthcare-wide data download,
          cleaning, customization, classification, entity analysis, and insight preparation inside
          NeuroEngine.
        </p>
      </header>

      <div className="capability-grid">
        {foundationTracks.map((track) => (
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
        <h3>Implementation Sequence</h3>
        <ol className="bullet-list">
          {rolloutSteps.map((step) => (
            <li key={step}>{step}</li>
          ))}
        </ol>
      </div>

      <div className="panel">
        <h3>Deployment Patterns</h3>
        <ul className="bullet-list">
          {deploymentModes.map((mode) => (
            <li key={mode}>{mode}</li>
          ))}
        </ul>
      </div>

      <div className="panel">
        <h3>Enterprise Dataset Sources</h3>
        <ul className="bullet-list">
          {datasetSources.map((source) => (
            <li key={source}>{source}</li>
          ))}
        </ul>
      </div>

      <div className="panel">
        <h3>Configurable Preparation Pipeline</h3>
        <ol className="bullet-list">
          {pipelineActivities.map((activity) => (
            <li key={activity}>{activity}</li>
          ))}
        </ol>
      </div>

      <div className="panel">
        <h3>Per-Dataset Activity Controls</h3>
        <ul className="bullet-list">
          {pipelineControls.map((control) => (
            <li key={control}>{control}</li>
          ))}
        </ul>
      </div>

      <div className="panel">
        <h3>Latest AI Tooling Pattern</h3>
        <ul className="bullet-list">
          {aiTooling.map((tool) => (
            <li key={tool}>{tool}</li>
          ))}
        </ul>
      </div>

      <div className="panel">
        <h3>Human-In-The-Loop Verification</h3>
        <ul className="bullet-list">
          {hitlGates.map((gate) => (
            <li key={gate}>{gate}</li>
          ))}
        </ul>
      </div>

      <div className="panel">
        <h3>Healthcare Support Coverage</h3>
        <ul className="bullet-list">
          {supportDomains.map((domain) => (
            <li key={domain}>{domain}</li>
          ))}
        </ul>
      </div>
    </section>
  );
}
