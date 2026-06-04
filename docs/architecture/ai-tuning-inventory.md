# NeuroEngine AI Tuning Inventory

## Current Implementation Update

The additional tuning types are now represented as governed NeuroEngine tuning capabilities in the Agent Orchestration layer. The implementation exposes a tuning catalog, dry-run tuning plan previews, required evidence, safety gates, supported agents, and OpenAI Responses-style planning payloads. This does not start live external model training; supervised fine-tuning, reinforcement fine-tuning, distillation, and multimodal fine-tuning remain guarded behind external platform credentials, approved datasets, and human promotion controls.

Implemented API surfaces:

- GET /api/ai-tunings/catalog
- GET /api/ai-tunings/plans
- POST /api/ai-tunings/plans/preview
- POST /api/ai-tunings/plans

## Implemented Tuning Types

| Tuning type | Current implementation | Short description |
| --- | --- | --- |
| Threshold tuning | Seizure Intelligence, Sleep Analytics, Fatigue AI, service catalog | Configurable support thresholds for risk scores, escalation lanes, sleep/circadian routing, burnout scoring, and monitoring gates. |
| Confidence calibration | Semantic Preparation, service monitoring, frontend dashboards | Confidence values drive review-required versus auto-mapped or auto-labeled status. Drift and confidence distribution monitoring are documented and surfaced. |
| Human-in-the-loop tuning | Semantic Preparation pipeline | Inputs and outputs can be approved, rejected, or returned for changes before promotion. Reviewer decisions become audit events. |
| Ontology optimization | Semantic Classification reports | Local aliases and low-confidence source codes generate ontology optimization candidates with evidence and reviewer actions. |
| Weak-label tuning | Labeling reports | Labels are auto-labeled only above confidence thresholds; lower-confidence labels enter adjudication queues. |
| Entity-resolution tuning | Entity Resolution reports | Patient, encounter, and observation linkage confidence identifies identifier drift and harmonization review needs. |
| Prompt and policy tuning | Frontend workspace content, agent docs, AI abstraction | Prompt versions, policy packs, provider settings, and promotion flows are represented as governed development activities. |
| Provider parameter tuning | AI abstraction providers | OpenAI and Azure OpenAI provider requests support model selection and temperature configuration. |
| Tool-orchestration tuning | Agent Orchestration and OpenAI ToolBox | Responses-style dry-run payloads tune selected tools, web/file search options, remote MCP connectors, background mode, and safety identifiers before live execution. |
| Documentation-review tuning | OpenAI ToolBox documentation review | Dataset documentation reviews tune license, schema, protocol, and quality focus areas and create file-search payload previews. |
| Data-preparation pipeline tuning | Semantic Preparation pipeline | Pipeline activities can be selected or skipped with explicit reasons, enabling dataset-specific preparation tuning while preserving review gates. |
| Wearable adapter normalization tuning | Wearable MCP and multimodal fabric | Vendor adapters normalize Apple, Health Connect, Garmin, and WHOOP samples into common wearable records for downstream experimentation. |

## Additional Tuning Types Available To Add

| Tuning type | Short description | Recommended NeuroEngine use |
| --- | --- | --- |
| Supervised fine-tuning | Train a model on curated input-output examples. | Use after stable prompts, gold labels, and evaluation sets exist for data-preparation copilots or reviewer-note generation. |
| Reinforcement fine-tuning | Use graders or reward signals to improve behavior on a target task. | Use for reviewer copilots, semantic mapping assistance, and insight drafting after leakage-safe eval datasets are separated. |
| Direct preference optimization | Tune behavior from preferred versus rejected outputs. | Use for clinical-support wording, safe explanations, and analyst-facing insight summaries. |
| Model distillation | Transfer stronger model behavior into smaller or cheaper models. | Use for high-volume classification assistance and documentation triage once quality has been measured. |
| Vision or multimodal fine-tuning | Tune image-plus-text behavior for visual tasks. | Consider only for validated research workflows such as metadata QA, document image review, or non-diagnostic imaging support. |
| Prompt optimization | Improve system/developer instructions, examples, constraints, and output schemas. | First tuning layer for every NeuroEngine agent before model fine-tuning. |
| RAG retrieval tuning | Tune chunking, metadata, ranking, query rewriting, and vector-store selection. | Improve dataset documentation review, protocol review, ontology evidence lookup, and research assistant grounding. |
| Tool-selection tuning | Tune which function tools, MCP tools, and hosted tools are available per workflow. | Add policy-based tool routing for FHIR, DICOM, wearable, cloud storage, and research repository connectors. |
| Hyperparameter tuning | Tune temperature, reasoning effort, max output, thresholds, and confidence cutoffs. | Standardize per-agent and per-service configs for reproducible experiments. |
| Eval-driven tuning | Use regression suites and graders before promotion. | Required promotion gate for healthcare workflows, especially low-confidence labels and ontology changes. |
| Safety and guardrail tuning | Tune refusal rules, PHI checks, unsafe medical directive detection, and audit policies. | Expand clinical safety audit into central policy evaluation across all generated outputs. |
| Dataset curation tuning | Tune sampling, balancing, deduplication, de-identification, and leakage checks. | Highest priority before model training or insight generation on public healthcare data. |
| Federated tuning | Tune local models or adapters across sites without moving raw data. | Useful for Option C hybrid deployments and multi-hospital data-residency constraints. |
| Continual monitoring tuning | Tune drift thresholds, alert sensitivity, and retraining triggers. | Add production-readiness dashboards for model, data, ontology, and reviewer workflow drift. |
| Cost-latency tuning | Tune model choice, batching, caching, distillation, and background jobs. | Reduce cost for repeated documentation review, data profiling, and evidence summarization. |

## Practical Expansion Order

1. Add an explicit tuning registry that stores tuning type, owner, dataset, model/tool config, thresholds, eval set, reviewer status, and promotion decision.
2. Add prompt/policy pack versioning for each agent and clinical service.
3. Add eval suites and golden datasets for semantic classification, labeling, documentation review, and safety audit.
4. Add RAG retrieval tuning for dataset documentation and ontology evidence.
5. Add supervised fine-tuning only after approved labels and eval gates exist.
6. Add distillation and cost-latency tuning after quality targets are proven with stronger models.

## Notes

- OpenAI platform capabilities relevant to future tuning include Evals, fine-tuning, model distillation, prompts, vector stores, files, and Responses API permissions.
- Prompt tuning, examples/context, RAG, tool use, accessory models, supervised fine-tuning, reinforcement fine-tuning, direct preference optimization, and distillation are complementary; they should be applied in that order unless a measured bottleneck justifies changing the sequence.
- Healthcare tuning should never bypass human review for clinical, research-export, PHI, device-control, diagnosis, or treatment workflows.
