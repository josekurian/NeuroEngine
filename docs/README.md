# Documentation Workflow

NeuroEngine documentation is maintained in Markdown for source control, but stakeholder-facing documents should also exist as `.docx` artifacts.

## Repository rule

- For major architecture, compliance, deployment, API, and strategy documents, keep the Markdown source in `docs/`
- Generate or refresh a `.docx` version when the document set changes materially
- Prefer consolidated `.docx` packages for executive, clinical, hospital, and enterprise sharing

## Current Word deliverable

- `docs/architecture/NeuroEngine-Architecture-Package.docx`

## Regeneration

- Use `scripts/build_architecture_docx.py` to rebuild the current architecture package
