# AI Agent Orchestration Expansion Plan

## Purpose

This document defines the first implementation slice for adding latest AI agent tools to NeuroEngine. The initial goal is to create a safe orchestration layer that can preview OpenAI Responses API payloads, map agent tools to existing NeuroEngine APIs, and prepare the application for future live execution with hosted tools, remote MCP servers, and cloud healthcare connectors.

## Phase 7 implementation: agent orchestration foundation

The implemented foundation includes:

- Agent profiles for data preparation orchestration, medical research assistance, human reviewer copilots, and healthcare insight generation.
- Function-tool definitions that map to existing NeuroEngine gateway APIs for dataset intake, profiling, semantic classification, entity resolution, labeling, audit, and canonical bundle retrieval.
- Responses API-style dry-run payload generation with model, input, tools, background-mode flag, and optional hosted tools.
- Hosted tool options for web search, file search, remote MCP, function calling, Code Interpreter-style profiling, background jobs, and reasoning summaries.
- Cloud expansion targets for Azure Health Data Services, AWS healthcare AI services, Google Cloud healthcare AI services, Snowflake, Databricks, FHIR, DICOM, cloud storage, and public data portal connectors.
- Frontend page for viewing agent profiles and previewing a Responses API payload without calling external providers.

## Safety posture

- Dry-run mode is the default.
- Execute mode requires `OPENAI_API_KEY`.
- Live Responses API execution is intentionally deferred to a later slice so credentials, audit logging, PHI controls, and human approval requirements can be added first.
- Remote MCP tools are configured with approval requirements.
- Agent instructions require human review before promotion of data-preparation outputs.

## Next implementation slices

1. Add credential-gated live OpenAI Responses API execution with audit logging.
2. Add file-search vector store lifecycle for dataset dictionaries, licenses, schemas, and study protocols.
3. Add Code Interpreter-style profiling jobs for uploaded CSV, FHIR JSON, and sample bundles.
4. Add remote MCP connector registry for FHIR, DICOM, Snowflake, Databricks, cloud storage, and public data portals.
5. Add LLM reviewer copilots for quality findings, ontology mapping, entity linkage, label adjudication, and insight drafting.
6. Add regulated deployment adapters for Azure Health Data Services, AWS HealthLake, and Google Cloud Healthcare API.

## OpenAI documentation alignment

The implementation follows the OpenAI tools model where Responses API requests can include built-in tools, function calling, file search, web search, tool search, and remote MCP configuration. The current implementation builds compatible payloads but does not call external model APIs in dry-run mode.
