# Healthcare Data Preparation And Insights Plan

## Purpose

This document defines a generic implementation plan for expanding `NeuroEngine` into a full healthcare data preparation and insight platform. The goal is to support enterprise dataset download, data cleaning, data customization, semantic classification, labeling, entity analysis, ontology creation and optimization, longitudinal harmonization, and insight preparation across all major healthcare support workflows.

## Market methodology patterns incorporated

This plan intentionally abstracts recurring patterns seen across current enterprise data platforms rather than anchoring on any one external vendor:

- semantic harmonization before analytics
- lakehouse layering from raw to validated to business-ready data
- master-data and identity-resolution controls
- data catalog, lineage, and stewardship workflows
- healthcare-native interoperability through FHIR-aligned canonical output
- de-identification and governed research access
- reviewer-assisted classification and labeling for low-confidence records

## Core conclusion

The most important `NeuroEngine` expansion is not additional downstream models on unresolved source feeds. It is an enterprise semantic preparation layer that makes healthcare data downloadable, inspectable, cleanable, classifiable, linkable, label-ready, and insight-ready before AI, analytics, or workflow automation consume it.

## New required feature: configurable preparation pipeline with human verification

Every dataset entering `NeuroEngine` should move through a configurable preparation pipeline composed of multiple activities. The pipeline must allow operators to skip one or more activities per dataset when justified, but every skip must be explicit, auditable, and policy-checked. In addition, every activity must support human-in-the-loop verification of both inputs and outputs before downstream promotion.

## External methodology references used for planning

- Databricks-style medallion layering: raw bronze, validated silver, and business-ready gold layers.
- Snowflake-style semantic classification and healthcare-sensitive tagging.
- Informatica-style master data management and single high-quality record assembly.
- Talend-style profiling, cleaning, masking, and stewardship-oriented preparation.
- Collibra-style catalog, lineage, profiling, and data class governance.
- dbt-style semantic and transformation layering for reusable analytics definitions.
- AWS HealthLake and Google Cloud Healthcare API patterns for FHIR-native storage, NLP extraction, and de-identification.
- OpenAI Responses API tool-using agent workflows for file search, web search, function calling, remote MCP, and code-driven analysis.
- Hugging Face Transformers-style model modularity for extraction, classification, and weak labeling.

## AI tooling strategy for the pipeline

- Use the OpenAI `Responses API` as the default orchestration interface for tool-using preparation agents. Current official guidance emphasizes Responses plus built-in tools and remote MCP as the forward path for agentic systems.
- Use built-in tools selectively:
  - file search for governed retrieval over uploaded schemas, dictionaries, and source documentation
  - web search for approved public dataset and standards lookup workflows
  - function calling and remote MCP for deterministic connectors, validators, ontology services, and catalog actions
  - Code Interpreter-style execution for controlled data profiling, summary statistics, small-table analysis, figure generation, and evidence packaging
- Use Hugging Face `Transformers` or other domain model stacks where task-specific extraction, classification, labeling, or specialty adaptation is more appropriate than a general LLM.
- Keep deterministic validation and rule enforcement ahead of generative reasoning whenever data meaning or compliance is at stake.

## Configurable pipeline activities

Each dataset should be able to run through the following activity list:

1. dataset registration and access validation
2. secure download or connector ingest
3. schema profiling and metadata extraction
4. data quality checks and quarantine
5. de-identification or masking when required
6. terminology binding and semantic classification
7. entity extraction and entity resolution
8. record linkage and longitudinal harmonization
9. cleaning, normalization, and unit conversion
10. customer-specific customization rules
11. weak labeling and reviewer adjudication
12. feature engineering and cohort assembly
13. insight preparation, summarization, and publish

## Per-dataset skip controls

- Every activity must expose a selectable run or skip option at dataset execution time.
- Skip decisions must record actor, reason, timestamp, affected dataset version, and downstream warnings.
- Certain activities may be policy-locked and not skippable for specific run types. For example:
  - de-identification cannot be skipped for regulated research exports
  - terminology binding cannot be skipped for cross-site harmonization
  - human review cannot be skipped for low-confidence classification outputs
- Activity dependencies must be enforced. If an upstream activity is skipped, downstream tasks that require its outputs must either stop or fall back to an explicitly approved alternative path.

## Human-in-the-loop verification model

Every activity must support two separate review gates:

1. input verification
- confirm source dataset, schema version, run policy, skip selections, and thresholds before execution
- validate whether the selected model, ruleset, or ontology version is allowed

2. output verification
- review quality metrics, confidence, evidence bundles, changed mappings, drift signals, and generated artifacts after execution
- approve, reject, request re-run, edit mapping, or escalate to governance

At minimum, each activity should emit:

- activity input package
- activity execution result
- activity output package
- reviewer decision
- reviewer notes
- evidence links
- promotion status

## Target architecture for NeuroEngine

### Stage 1: Dataset discovery and controlled download

- Register enterprise and public dataset sources.
- Store dataset metadata, licenses, access constraints, download URLs, schemas, and use restrictions.
- Support controlled ingest from secure connectors, API pulls, flat files, object stores, and manual uploads.
- Track download provenance so each imported asset can be re-created later.

### Stage 2: Raw ingestion and profiling

- Connect EHR, claims, labs, pharmacy, pathology, imaging, genomics, wearable, device, scheduling, referral, and patient-access systems.
- Profile every source for nulls, code variation, timestamp drift, unit inconsistency, identifier volatility, cardinality changes, and linkage gaps.
- Preserve raw payloads and source metadata for replay, audit, and compliance review.

### Stage 3: Semantic classification and ontology binding

- Map local fields and values to canonical entities and concepts.
- Bind clinical and administrative data to terminologies such as SNOMED CT, ICD-10, LOINC, RxNorm, CPT, CDT, MedDRA, and specialty-specific vocabularies.
- Build candidate ranking, synonym handling, alias resolution, and confidence scoring.
- Store candidate concepts and supporting evidence for every classification decision.

### Stage 4: Entity analysis and ontology optimization

- Build reusable entity models for patient, provider, encounter, diagnosis, procedure, medication, device, lab, imaging, biomarker, coverage, claim, authorization, and outcome domains.
- Add ontology creation packs for specialty-specific entities, research entities, and operational entities.
- Continuously optimize ontologies using reviewer feedback, drift detection, benchmark packs, and error analysis.

### Stage 5: Harmonization and longitudinal assembly

- Resolve patient, provider, encounter, order, procedure, medication, and observation identity across sites.
- Normalize units, dates, code systems, event boundaries, and source-specific representations.
- Merge competing source representations into a longitudinal, provenance-preserving canonical record.

### Stage 6: Cleaning, customization, and quality enforcement

- Standardize values, fill or quarantine missing fields, deduplicate entities, and isolate broken records.
- Support customer-specific customizations such as local code maps, cohort rules, business terms, and specialty packs.
- Add rule engines for unit conversions, range validation, referential integrity, and late-arriving event handling.
- Allow operators to enable or skip selected cleaning and customization activities per dataset run with review-backed controls.

### Stage 7: Labeling and adjudication

- Generate weak labels from structured evidence, note spans, order patterns, medication sequences, and outcome windows.
- Create reviewer queues for uncertain mappings, disputed labels, and ontology changes.
- Version label rules, reviewer decisions, and evidence bundles for reproducibility.
- Require human review on label inputs and outputs before labels are promoted to reusable gold sets.

### Stage 8: Analytics and insight preparation

- Publish FHIR-aligned canonical resources for interoperability.
- Publish analytics marts for quality, cohort assembly, utilization, outcomes, biomarker states, device streams, and operational gaps.
- Separate raw data, harmonized facts, inferred states, entity views, and executive insights into distinct layers.
- Use LLM-based summarization and insight drafting only on verified intermediate outputs, never directly on unresolved raw production feeds.

### Stage 9: Insight delivery

- Feed care management, utilization review, clinical research, patient navigation, payer operations, academic projects, and enterprise reporting.
- Support cohort finding, trial eligibility, coding consistency checks, gap detection, adherence risk, and outcome analysis.
- Keep execution inside approved infrastructure boundaries where required.

## Deployment models

### Option A: Managed SaaS

- NeuroEngine operates connectors, semantic services, ontology services, model versioning, monitoring, and governance end to end.
- Best for organizations without strict data-residency constraints.

### Option B: Customer-hosted

- NeuroEngine semantic services run inside the customer VPC, Kubernetes cluster, warehouse, lakehouse, or enterprise data platform footprint.
- Best for organizations with strict sovereignty, embedded, or defense-style requirements.
- Option B must be engineered as deployment-portable so the same pipeline definitions, ontology bindings, evidence models, reviewer workflows, and audit records can later move to Option A or split into Option C without redesigning the data-preparation logic.

### Option C: Hybrid federated

- Raw data remains local.
- Local agents perform harmonization, labeling, and entity analysis.
- Only governed artifacts such as evidence graphs, model updates, metadata summaries, and aggregate signals synchronize back.
- Best for multi-site enterprises and regulated federated networks.

## Deployment portability requirement

`Option B: Customer-hosted` must be intentionally migratable to both `Option A: Managed SaaS` and `Option C: Hybrid federated`.

This requires the following architecture rules:

- keep core pipeline definitions independent of hosting model
- keep ontology services, entity models, evidence graphs, and reviewer workflows environment-agnostic
- expose all major preparation functions through stable APIs and event contracts
- isolate storage, compute, secrets, networking, and identity dependencies behind adapters
- preserve run history, skip decisions, human approvals, and audit records in portable schemas
- support a split control-plane and execution-plane model so local execution can remain in place when moving from customer-hosted to hybrid federated

Migration interpretation:

- `Option B -> Option A` should mostly be an operational migration of hosting, monitoring, and control-plane ownership
- `Option B -> Option C` should mostly be a federation refactor where local execution stays near the data and only governed artifacts synchronize centrally

## Implementation workstreams

## Phase 1 implementation: public healthcare data preparation foundation

The first implementation phase should prioritize safe experimentation with public and synthetic healthcare datasets before adding more advanced model automation. The implemented foundation should make each dataset understandable before ingestion by exposing source links, access constraints, modalities, preparation focus areas, recommended pipeline activities, and intended insight goals.

Initial public dataset families:

- MIMIC-IV Demo for credentialed critical-care EHR preparation experiments
- CMS Synthetic RIF for synthetic claims and payer workflow experiments
- Synthea synthetic EHR records for FHIR-native and end-to-end no-PHI pipeline testing
- CDC PLACES for aggregate public-health and geography-linked analysis
- openFDA drug adverse events for pharmacovigilance entity extraction and evidence review
- PhysioNet Sleep-EDF for sleep signal preparation and label adjudication experiments
- AHRQ MEPS public use files for survey-weighted utilization, access, and expenditure analysis
- NIH ChestX-ray14 for imaging manifest, label-quality, and model-readiness preparation

Phase 1 capabilities now required in the product:

- public healthcare dataset catalog exposed through backend APIs and the frontend workbench
- dataset source links, access notes, license categories, and expected file/API formats
- modality metadata so users can distinguish EHR, claims, imaging, signal, survey, and aggregate public-health data
- insight-goal metadata that states what each dataset is appropriate for before analysis begins
- preparation-focus metadata that identifies where human review, terminology binding, quality checks, and entity analysis are most important
- recommended pipeline paths per dataset while still allowing operator-controlled activity selection and justified skips
- human-in-the-loop input and output verification for every selected activity

Phase 1 should deliberately avoid presenting raw public datasets as immediately analysis-ready. Each catalog entry must steer the user toward validation, profiling, quality scoring, de-identification review where relevant, semantic classification, entity analysis, and evidence-backed insight preparation before any advanced AI experiment consumes the data.

## Phase 2 implementation: controlled public dataset intake

The second implementation phase adds the intake layer between dataset discovery and preparation execution. This layer should not blindly download large public healthcare assets. It should create auditable intake jobs that capture the chosen source, access mode, intended use, expected format, landing-zone target, source warnings, and required controls before the connector-ingest activity begins.

Phase 2 capabilities now required in the product:

- dataset intake-readiness API for each public healthcare dataset
- readiness controls for license review, access approval, retrieval provenance, landing-zone validation, and input-package verification
- intake jobs that record source URL, source key, expected artifacts, warnings, intended use, and operator identity
- human intake review decisions with approve, reject, or changes-requested states
- gateway endpoints that expose readiness and intake job operations to the frontend
- frontend controls to inspect readiness, create intake jobs, and review intake jobs before running the main preparation pipeline

Phase 2 keeps external data retrieval as a governed follow-up step. This is intentional: public datasets vary by license, size, credentialing, file format, and privacy/linkage risk. The safe product behavior is to verify the intake package first, then run connector ingestion with explicit provenance and human approval.

## Phase 3 implementation: profiling and data quality workbench

The third implementation phase adds the first validation workbench after intake. Its purpose is to make each dataset measurable before semantic classification, labeling, or AI insight generation. Phase 3 should produce repeatable profiling reports with quality findings, sample/entity counts when sample records are available, source summaries, modality summaries, recommended pipeline path, and human-review next actions.

Phase 3 capabilities now required in the product:

- dataset profiling report API with deterministic quality findings
- sample record and entity summaries where local sample records exist
- quality score calculation from high and medium findings
- findings across access control, terminology, unit normalization, aggregate-data method risk, imaging label risk, and pharmacovigilance reporting bias
- gateway endpoints that expose profiling reports to the frontend
- frontend controls to generate profile reports and inspect quality findings before semantic classification
- documented human review requirement before approving schema-profiling and quality-check outputs

Phase 3 is intentionally rule-first. LLMs and advanced AI tools can later summarize or assist reviewer workflows, but validity checks, scoring, and blockers must remain deterministic and auditable.

## Phase 4 implementation: semantic classification and ontology binding

The fourth implementation phase adds semantic classification reports after profiling. Its purpose is to convert source codes, local aliases, and source displays into canonical concepts with confidence, evidence, and reviewer actions before entity resolution begins.

Phase 4 capabilities now required in the product:

- semantic classification report API for datasets with registered sample records
- source-to-canonical mapping candidates with confidence and evidence
- automatic separation of high-confidence mappings from review-required mappings
- ontology optimization candidates for local codes, aliases, and lower-confidence bindings
- gateway endpoints that expose classification reports to the frontend
- frontend controls to generate classification reports and inspect ontology candidates
- documented human review requirement before approving semantic-classification output

Phase 4 remains deterministic and evidence-first. LLMs can later help explain mappings or draft reviewer notes, but canonical binding decisions must retain explicit source code, canonical code, confidence, evidence, and reviewer action.

## Phase 5 implementation: entity resolution and longitudinal harmonization readiness

The fifth implementation phase adds entity resolution and harmonization reports after semantic classification. Its purpose is to show how source identifiers collapse into canonical entities, where identifier drift exists, which observations are ready for longitudinal assembly, and what review blockers remain before canonical bundles or insight marts are published.

Phase 5 capabilities now required in the product:

- entity-resolution report API for datasets with registered sample records
- source patient and encounter counts compared against canonical patient and encounter counts
- linkage groups with source identifiers, canonical identifiers, confidence, evidence, and reviewer actions
- harmonization findings for identifier stability, unit conversion, and semantic dependency risks
- canonical observation preview using normalized patient keys, encounter keys, code mappings, and unit conversions
- gateway endpoints that expose entity-resolution reports to the frontend
- frontend controls to generate entity-resolution reports and inspect linkage and harmonization blockers
- documented human review requirement before approving entity-resolution and harmonization outputs

Phase 5 continues the same governance rule: canonical bundles and insights should only be trusted after entity-resolution evidence and harmonization findings are reviewed by a human operator.

## Phase 6 implementation: weak labeling and reviewer adjudication

The sixth implementation phase adds weak labeling and adjudication reports after entity resolution. Its purpose is to turn verified canonical observations into reusable label candidates while clearly separating auto-labeled records from labels requiring human adjudication.

Phase 6 capabilities now required in the product:

- labeling report API for datasets with registered sample records
- deterministic weak labels generated from canonical observations, normalized units, and mapped concepts
- label confidence scoring that penalizes local-code dependencies, unit conversions, and unresolved canonical concepts
- adjudication queue for labels below the configured confidence threshold
- label evidence including canonical concept, normalized value, unit, and source record
- label-set versioning for future gold-set promotion and reproducibility
- gateway endpoints that expose labeling reports to the frontend
- frontend controls to generate labeling reports and inspect adjudication queues
- documented human review requirement before labels are promoted into reusable gold sets

Phase 6 keeps the labeling system evidence-first. LLMs can later summarize evidence or assist reviewer notes, but label promotion must depend on explicit confidence, provenance, and human adjudication for uncertain labels.

1. Dataset registry and download services
- source catalog
- download tracking
- access policy management
- license and usage constraints

2. Semantic ingestion workbench
- source connectors
- profiling jobs
- schema and code drift detectors
- ingest replay support
- configurable activity graph per dataset

3. Canonical healthcare model
- patient
- provider
- encounter
- diagnosis
- procedure
- medication
- lab
- imaging
- device
- biomarker
- coverage
- claim
- authorization
- outcome

4. Ontology and mapping services
- terminology binding
- synonym and alias handling
- unit normalization
- local-to-canonical crosswalk versioning
- ontology expansion packs

5. Entity analysis and resolution
- patient identity resolution
- encounter stitching
- provider and organization matching
- trial and biomarker entity extraction
- device and sensor entity normalization

6. Evidence graph and provenance
- source lineage
- mapping evidence
- confidence scoring
- reviewer decisions
- audit export
- skip-decision lineage
- input and output verification records

7. Labeling and adjudication
- weak labeling
- reviewer queue
- disagreement resolution
- gold set creation
- benchmark maintenance
- input verification and output verification checkpoints

8. Insight marts and dashboards
- data quality dashboards
- semantic drift dashboards
- cohort readiness dashboards
- entity coverage dashboards
- intervention opportunity dashboards
- pipeline activity status dashboards
- skip-pattern dashboards
- reviewer throughput dashboards

## Enterprise and public dataset source patterns

### Enterprise sources

- EHR extracts
- FHIR APIs
- claims and revenue cycle feeds
- laboratory and pathology systems
- imaging archives
- pharmacy systems
- wearable and device streams
- scheduling, patient access, and referral systems

### Public and research dataset downloads

- PhysioNet MIMIC-IV: https://physionet.org/content/mimiciv/
- PhysioNet MIMIC-CXR-JPG: https://physionet.org/content/mimic-cxr-jpg/
- CMS research and limited data products: https://www.cms.gov/data-available-researchers
- CMS Limited Data Sets: https://www.cms.gov/LimitedDataSets/
- NLM Dataset Catalog: https://datasetcatalog.nlm.nih.gov/
- NCBI GEO DataSets download guidance: https://www.ncbi.nlm.nih.gov/geo/info/download.html
- NIAID Data Ecosystem Discovery Portal: https://data.niaid.nih.gov/about
- NLM Visible Human Project: https://www.nlm.nih.gov/research/visible/visible_human.html
- NLM data distribution and PubMed/MEDLINE bulk downloads: https://www.nlm.nih.gov/databases/download/data_distrib_main.html

## Healthcare support coverage

- Clinical support: diagnoses, procedures, labs, medications, referrals, and outcomes
- Research and academics: biomarker cohorts, eligibility cohorts, study datasets, and reproducible evidence packs
- Payer and revenue workflows: claims meaning resolution, prior authorization, coding consistency, denials, and audit preparation
- Population health: utilization, adherence, risk segmentation, and gap closure
- Patient access: identity, eligibility, scheduling, navigation, and patient-mediated record delivery
- Medical-dental interoperability: referrals, claims, patient access, and FHIR R4 exchange with provenance

## Recommended NeuroEngine implementation plan

### Phase 1: Foundation

- Add a `semantic-preparation` middleware service.
- Add dataset registry and controlled download services.
- Add canonical healthcare schemas, terminology-binding interfaces, and field profiling scorecards.
- Add a dataset pipeline orchestrator that supports selectable activities and policy-checked skip controls.
- Add deployment-portability abstractions so customer-hosted installations can transition later to managed SaaS or hybrid federated modes.

### Phase 2: Harmonization

- Add patient and encounter linkage.
- Add unit normalization and code translation pipelines.
- Add provenance-preserving canonical record generation.
- Add entity analysis services and ontology optimization loops.
- Add human input-verification and output-verification gates for every activity.

### Phase 3: Labeling and governance

- Add weak-label generation pipelines.
- Add reviewer workflows and adjudication queues.
- Add benchmark packs for research and clinical service validation.
- Add data catalog, lineage, and stewardship surfaces in the frontend.
- Add LLM activity cards for extraction, summarization, and classification with structured output schemas and review routing.

### Phase 4: Insights and optimization

- Add insight marts for gaps, cohorts, risk triggers, utilization shifts, biomarker patterns, and trial eligibility.
- Feed `seizure-intelligence`, `sleep-analytics`, `neuro-phenotyping`, and future research workspaces from the harmonized layer instead of direct raw-source coupling.
- Add dashboards for download status, cleaning status, label coverage, ontology drift, entity quality, and insight readiness.
- Add pipeline analytics for per-step skip rates, reviewer acceptance rates, LLM confidence, re-run rates, and time-to-insight.

## Design rules

- Never let downstream models consume semantically unresolved production data by default.
- Keep every inference traceable to raw source evidence and harmonization decisions.
- Make low-confidence mappings visible and reviewable.
- Separate regulated clinical workflows from research experimentation even when they share the same semantic substrate.
- Keep deployment mode selectable: SaaS, customer-hosted, or hybrid federated.
- Every activity input and output must be human-verifiable before promotion.
