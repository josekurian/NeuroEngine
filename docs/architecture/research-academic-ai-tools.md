# Research And Academic AI Tooling Update

This note captures the current AI tooling direction for medical research and academic projects that fit the `NeuroEngine` platform.

## Current tool categories

### Agentic orchestration

- OpenAI now recommends the `Responses API` for new builds, with built-in tools such as web search, file search, and code interpreter plus support for remote MCP servers.
- This is the practical foundation for literature-review agents, protocol assistants, cohort analysis helpers, and notebook-style research copilots.

### Scholarly and biomedical retrieval

- Semantic Scholar provides paper, citation, author, recommendation, and dataset APIs that are suitable for literature graphs and academic discovery workflows.
- NCBI E-utilities and PubMed APIs remain core for biomedical paper search, Entrez linking, and citation matching.
- These should be treated as governed retrieval connectors, not ad hoc scraping paths.

### Domain model and dataset ecosystems

- Hugging Face `Transformers` remains the fastest route for model experimentation across text, image, audio, and multimodal tasks.
- Hugging Face `Datasets` supports reproducible academic corpus loading, sharing, and dataset cards.
- NVIDIA `BioNeMo` adds a specialized biomolecular stack for drug discovery and biology-heavy research programs.
- Keras 3 enables portable training flows across TensorFlow, JAX, and PyTorch backends.

### NIH-aligned AI-ready data work

- NIH `Bridge2AI` has advanced into Stage II and continues to publish AI-ready biomedical datasets, best practices, and training materials.
- NeuroEngine research work should align to that model: AI-ready data, explicit provenance, responsible use controls, and reproducible dissemination.

## Recommended platform expansions

1. Add a `research-tools` workspace in the gateway for literature APIs, dataset registries, and experiment tracking.
2. Add retrieval connectors for Semantic Scholar, PubMed, and approved institutional repositories.
3. Add file-search and code-interpreter-backed research assistants for paper triage, methods extraction, and figure/table generation.
4. Expand benchmark workflows in `multimodal-intelligence`, `neuro-phenotyping`, and `sleep-analytics` with academic replay packs and ablation tracking.
5. Add experiment metadata capture: model version, dataset version, prompt version, source query, and run timestamp.

## Governance requirements

- Separate academic and clinical execution paths.
- Preserve source URLs, query parameters, and access dates.
- Enforce dataset license and provenance checks.
- Apply IRB, PHI, and de-identification controls before any patient-linked research data enters model workflows.

## Primary references

- OpenAI Responses API and built-in tools documentation
- OpenAI Responses API tooling update article
- Semantic Scholar API documentation
- NCBI E-utilities and PubMed developer guidance
- Hugging Face Transformers and Datasets documentation
- NVIDIA BioNeMo documentation and release notes
- NIH Bridge2AI program materials
