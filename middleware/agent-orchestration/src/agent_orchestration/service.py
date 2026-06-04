from __future__ import annotations

import os
from uuid import uuid4

from fastapi import HTTPException

from agent_orchestration.models import (
    AgentCapabilityCatalog,
    AgentProfile,
    AgentRunRequest,
    AgentRunResult,
    AgentToolDefinition,
    TuningCapability,
    TuningPlanRequest,
    TuningPlanResult,
)


DEFAULT_MODEL = os.getenv("NEUROENGINE_AGENT_MODEL", "gpt-5.5")

AGENT_PROFILES: list[AgentProfile] = [
    AgentProfile(
        key="data-preparation-orchestrator",
        label="Data Preparation Orchestrator",
        description="Coordinates dataset intake, profiling, classification, entity resolution, labeling, and human review.",
        default_model=DEFAULT_MODEL,
        instructions=(
            "You are a healthcare data preparation orchestrator. Use NeuroEngine API tools to inspect dataset "
            "state, recommend the next governed activity, and never promote outputs without human review evidence."
        ),
        supported_tools=[
            "list_datasets",
            "inspect_intake_readiness",
            "create_profiling_report",
            "create_classification_report",
            "create_entity_resolution_report",
            "create_labeling_report",
            "preview_pipeline_run",
        ],
        recommended_workflows=[
            "Public dataset readiness review",
            "Profile-to-classification transition review",
            "Canonical bundle readiness audit",
        ],
    ),
    AgentProfile(
        key="research-assistant",
        label="Medical Research Assistant",
        description="Reviews dataset documentation, study protocols, data dictionaries, and public research context.",
        default_model=DEFAULT_MODEL,
        instructions=(
            "You are a medical research assistant. Use file search and approved web search only for public or "
            "governed research context. Summarize evidence, limitations, and citation needs."
        ),
        supported_tools=["list_datasets", "inspect_intake_readiness", "file_search", "web_search_preview"],
        recommended_workflows=["Dataset documentation review", "Research protocol summarization", "Study limitation extraction"],
    ),
    AgentProfile(
        key="reviewer-copilot",
        label="Human Review Copilot",
        description="Assists reviewers with quality findings, ontology mappings, linkage evidence, and label adjudication.",
        default_model=DEFAULT_MODEL,
        instructions=(
            "You are a reviewer copilot. Explain findings and evidence, propose review notes, and keep final "
            "approval decisions with the human reviewer."
        ),
        supported_tools=[
            "create_classification_report",
            "create_entity_resolution_report",
            "create_labeling_report",
            "list_pipeline_runs",
            "get_run_audit",
        ],
        recommended_workflows=["Ontology review", "Entity linkage review", "Weak-label adjudication"],
    ),
    AgentProfile(
        key="insight-generator",
        label="Healthcare Insight Generator",
        description="Drafts insight summaries only from verified preparation artifacts and approved labels.",
        default_model=DEFAULT_MODEL,
        instructions=(
            "You are an insight-generation assistant. Draft concise insights only from verified artifacts. "
            "Clearly separate facts, inferred signals, limitations, and recommended follow-up analysis."
        ),
        supported_tools=["get_entity_summary", "get_canonical_bundle", "get_run_audit", "web_search_preview"],
        recommended_workflows=["Verified insight drafting", "Evidence graph narration", "Executive summary preparation"],
    ),
]


TOOL_DEFINITIONS: list[AgentToolDefinition] = [
    AgentToolDefinition(
        key="list_datasets",
        label="List public healthcare datasets",
        tool_type="function",
        description="List registered public and synthetic healthcare datasets.",
        target="GET /api/data-preparation/datasets",
        request_schema={"type": "object", "properties": {}, "additionalProperties": False},
    ),
    AgentToolDefinition(
        key="inspect_intake_readiness",
        label="Inspect intake readiness",
        tool_type="function",
        description="Inspect access modes, warnings, and required controls before dataset intake.",
        target="GET /api/data-preparation/datasets/{dataset_id}/intake-readiness",
        request_schema={"type": "object", "properties": {"dataset_id": {"type": "string"}}, "required": ["dataset_id"]},
    ),
    AgentToolDefinition(
        key="create_profiling_report",
        label="Create profiling report",
        tool_type="function",
        description="Generate deterministic data profiling and quality report.",
        target="POST /api/data-preparation/profiling/reports",
        request_schema={"type": "object", "properties": {"dataset_id": {"type": "string"}}, "required": ["dataset_id"]},
    ),
    AgentToolDefinition(
        key="create_classification_report",
        label="Create semantic classification report",
        tool_type="function",
        description="Generate source-to-canonical mapping report and ontology candidates.",
        target="POST /api/data-preparation/classification/reports",
        request_schema={"type": "object", "properties": {"dataset_id": {"type": "string"}}, "required": ["dataset_id"]},
    ),
    AgentToolDefinition(
        key="create_entity_resolution_report",
        label="Create entity resolution report",
        tool_type="function",
        description="Generate linkage, harmonization, and canonical preview report.",
        target="POST /api/data-preparation/entity-resolution/reports",
        request_schema={"type": "object", "properties": {"dataset_id": {"type": "string"}}, "required": ["dataset_id"]},
    ),
    AgentToolDefinition(
        key="create_labeling_report",
        label="Create weak labeling report",
        tool_type="function",
        description="Generate weak labels and adjudication queue.",
        target="POST /api/data-preparation/labeling/reports",
        request_schema={"type": "object", "properties": {"dataset_id": {"type": "string"}}, "required": ["dataset_id"]},
    ),
    AgentToolDefinition(
        key="preview_pipeline_run",
        label="Preview preparation pipeline run",
        tool_type="function",
        description="Preview pipeline activity selection and diagnostics without persisting.",
        target="POST /api/data-preparation/runs/preview",
        request_schema={"type": "object", "properties": {"dataset_id": {"type": "string"}}, "required": ["dataset_id"]},
    ),
    AgentToolDefinition(
        key="list_pipeline_runs",
        label="List pipeline runs",
        tool_type="function",
        description="List preparation runs and diagnostics.",
        target="GET /api/data-preparation/runs",
        request_schema={"type": "object", "properties": {}, "additionalProperties": False},
    ),
    AgentToolDefinition(
        key="get_run_audit",
        label="Get run audit trail",
        tool_type="function",
        description="Retrieve human review and bundle readiness audit trail.",
        target="GET /api/data-preparation/runs/{run_id}/audit",
        request_schema={"type": "object", "properties": {"run_id": {"type": "string"}}, "required": ["run_id"]},
    ),
    AgentToolDefinition(
        key="get_entity_summary",
        label="Get entity summary",
        tool_type="function",
        description="Summarize normalized patients, encounters, observations, and concepts.",
        target="GET /api/data-preparation/datasets/{dataset_id}/entity-summary",
        request_schema={"type": "object", "properties": {"dataset_id": {"type": "string"}}, "required": ["dataset_id"]},
    ),
    AgentToolDefinition(
        key="get_canonical_bundle",
        label="Get canonical bundle",
        tool_type="function",
        description="Retrieve canonical bundle after entity resolution and harmonization approval.",
        target="GET /api/data-preparation/runs/{run_id}/canonical-bundle",
        request_schema={"type": "object", "properties": {"run_id": {"type": "string"}}, "required": ["run_id"]},
    ),
]


HOSTED_TOOL_OPTIONS = [
    "web_search_preview",
    "file_search",
    "function_calling",
    "remote_mcp",
    "code_interpreter_style_profiling",
    "background_mode",
    "reasoning_summaries",
]

CLOUD_EXPANSION_TARGETS = [
    "Azure Health Data Services FHIR/DICOM/MedTech",
    "AWS HealthLake, HealthImaging, Bedrock, Guardrails, SageMaker, HealthScribe",
    "Google Cloud Healthcare API, Vertex AI, MedLM, Healthcare Data Engine, Vertex AI Search",
    "Snowflake and Databricks healthcare lakehouse connectors",
    "FHIR, DICOM, cloud storage, and public data portal MCP servers",
]


TUNING_CAPABILITIES: list[TuningCapability] = [
    TuningCapability(
        key="supervised-fine-tuning",
        label="Supervised Fine-Tuning",
        category="model",
        short_description="Train a model on curated input-output examples.",
        recommended_neuroengine_use=(
            "Use after stable prompts, approved labels, and evaluation sets exist for data-preparation copilots "
            "or reviewer-note generation."
        ),
        implementation_status="requires_external_platform",
        required_inputs=["approved training examples", "held-out eval set", "promotion policy"],
        safety_gates=["no PHI in training files", "human approval", "eval pass before promotion"],
        supported_agents=["data-preparation-orchestrator", "reviewer-copilot", "insight-generator"],
    ),
    TuningCapability(
        key="reinforcement-fine-tuning",
        label="Reinforcement Fine-Tuning",
        category="model",
        short_description="Use graders or reward signals to improve behavior on a target task.",
        recommended_neuroengine_use=(
            "Use for reviewer copilots, semantic mapping assistance, and insight drafting after leakage-safe "
            "eval datasets are separated."
        ),
        implementation_status="requires_external_platform",
        required_inputs=["trusted graders", "reward rubric", "separate train and eval sets"],
        safety_gates=["grader audit", "eval leakage check", "human release approval"],
        supported_agents=["reviewer-copilot", "insight-generator"],
    ),
    TuningCapability(
        key="direct-preference-optimization",
        label="Direct Preference Optimization",
        category="model",
        short_description="Tune behavior from preferred versus rejected outputs.",
        recommended_neuroengine_use="Use for clinical-support wording, safe explanations, and analyst-facing insight summaries.",
        implementation_status="planned",
        required_inputs=["preference pairs", "reviewer rationale", "safety rubric"],
        safety_gates=["clinical wording review", "bias review", "unsafe directive audit"],
        supported_agents=["reviewer-copilot", "insight-generator"],
    ),
    TuningCapability(
        key="model-distillation",
        label="Model Distillation",
        category="model",
        short_description="Transfer stronger model behavior into smaller or cheaper models.",
        recommended_neuroengine_use=(
            "Use for high-volume classification assistance and documentation triage once quality has been measured."
        ),
        implementation_status="requires_external_platform",
        required_inputs=["teacher outputs", "student target model", "cost-quality benchmark"],
        safety_gates=["teacher output audit", "student eval parity", "human approval before routing traffic"],
        supported_agents=["research-assistant", "reviewer-copilot"],
    ),
    TuningCapability(
        key="vision-multimodal-fine-tuning",
        label="Vision or Multimodal Fine-Tuning",
        category="model",
        short_description="Tune image-plus-text behavior for visual tasks.",
        recommended_neuroengine_use=(
            "Consider only for validated research workflows such as metadata QA, document image review, or "
            "non-diagnostic imaging support."
        ),
        implementation_status="planned",
        required_inputs=["approved image-text examples", "task boundaries", "non-diagnostic use policy"],
        safety_gates=["no autonomous diagnosis", "image de-identification", "specialist review"],
        supported_agents=["research-assistant"],
    ),
    TuningCapability(
        key="prompt-optimization",
        label="Prompt Optimization",
        category="prompt",
        short_description="Improve system/developer instructions, examples, constraints, and output schemas.",
        recommended_neuroengine_use="First tuning layer for every NeuroEngine agent before model fine-tuning.",
        implementation_status="preview_ready",
        required_inputs=["prompt version", "target task", "expected output schema", "eval cases"],
        safety_gates=["prompt provenance", "unsafe instruction review", "regression eval"],
        supported_agents=[agent.key for agent in AGENT_PROFILES],
    ),
    TuningCapability(
        key="rag-retrieval-tuning",
        label="RAG Retrieval Tuning",
        category="retrieval",
        short_description="Tune chunking, metadata, ranking, query rewriting, and vector-store selection.",
        recommended_neuroengine_use=(
            "Improve dataset documentation review, protocol review, ontology evidence lookup, and research assistant grounding."
        ),
        implementation_status="preview_ready",
        required_inputs=["document corpus", "vector store", "retrieval eval questions", "citation policy"],
        safety_gates=["source authorization", "citation review", "stale document detection"],
        supported_agents=["research-assistant", "data-preparation-orchestrator"],
    ),
    TuningCapability(
        key="tool-selection-tuning",
        label="Tool-Selection Tuning",
        category="tooling",
        short_description="Tune which function tools, MCP tools, and hosted tools are available per workflow.",
        recommended_neuroengine_use=(
            "Add policy-based tool routing for FHIR, DICOM, wearable, cloud storage, and research repository connectors."
        ),
        implementation_status="preview_ready",
        required_inputs=["workflow policy", "allowed tools", "connector approvals", "audit scope"],
        safety_gates=["least-privilege tool set", "MCP approval policy", "tool-call audit"],
        supported_agents=[agent.key for agent in AGENT_PROFILES],
    ),
    TuningCapability(
        key="hyperparameter-tuning",
        label="Hyperparameter Tuning",
        category="operations",
        short_description="Tune temperature, reasoning effort, max output, thresholds, and confidence cutoffs.",
        recommended_neuroengine_use="Standardize per-agent and per-service configs for reproducible experiments.",
        implementation_status="preview_ready",
        required_inputs=["baseline config", "metric targets", "experiment matrix", "rollback rule"],
        safety_gates=["config versioning", "bounded ranges", "regression comparison"],
        supported_agents=[agent.key for agent in AGENT_PROFILES],
    ),
    TuningCapability(
        key="eval-driven-tuning",
        label="Eval-Driven Tuning",
        category="evaluation",
        short_description="Use regression suites and graders before promotion.",
        recommended_neuroengine_use=(
            "Required promotion gate for healthcare workflows, especially low-confidence labels and ontology changes."
        ),
        implementation_status="preview_ready",
        required_inputs=["golden dataset", "grader rubric", "pass/fail threshold", "regression history"],
        safety_gates=["eval data isolation", "clinical safety cases", "promotion approval"],
        supported_agents=[agent.key for agent in AGENT_PROFILES],
    ),
    TuningCapability(
        key="safety-guardrail-tuning",
        label="Safety and Guardrail Tuning",
        category="safety",
        short_description="Tune refusal rules, PHI checks, unsafe medical directive detection, and audit policies.",
        recommended_neuroengine_use="Expand clinical safety audit into central policy evaluation across all generated outputs.",
        implementation_status="preview_ready",
        required_inputs=["policy pack", "unsafe examples", "PHI detector config", "audit sink"],
        safety_gates=["compliance review", "false-negative testing", "human override policy"],
        supported_agents=[agent.key for agent in AGENT_PROFILES],
    ),
    TuningCapability(
        key="dataset-curation-tuning",
        label="Dataset Curation Tuning",
        category="data",
        short_description="Tune sampling, balancing, deduplication, de-identification, and leakage checks.",
        recommended_neuroengine_use="Highest priority before model training or insight generation on public healthcare data.",
        implementation_status="preview_ready",
        required_inputs=["dataset profile", "sampling policy", "de-identification status", "leakage checks"],
        safety_gates=["data-use approval", "re-identification review", "train/eval split audit"],
        supported_agents=["data-preparation-orchestrator", "research-assistant"],
    ),
    TuningCapability(
        key="federated-tuning",
        label="Federated Tuning",
        category="operations",
        short_description="Tune local models or adapters across sites without moving raw data.",
        recommended_neuroengine_use="Useful for Option C hybrid deployments and multi-hospital data-residency constraints.",
        implementation_status="planned",
        required_inputs=["site agent policy", "federated metrics", "aggregation rule", "sovereignty controls"],
        safety_gates=["raw data stays local", "site approval", "aggregate-only artifact review"],
        supported_agents=["data-preparation-orchestrator"],
    ),
    TuningCapability(
        key="continual-monitoring-tuning",
        label="Continual Monitoring Tuning",
        category="operations",
        short_description="Tune drift thresholds, alert sensitivity, and retraining triggers.",
        recommended_neuroengine_use="Add production-readiness dashboards for model, data, ontology, and reviewer workflow drift.",
        implementation_status="preview_ready",
        required_inputs=["drift metrics", "alert policy", "baseline window", "owner escalation"],
        safety_gates=["alert fatigue review", "rollback trigger", "human triage"],
        supported_agents=[agent.key for agent in AGENT_PROFILES],
    ),
    TuningCapability(
        key="cost-latency-tuning",
        label="Cost-Latency Tuning",
        category="operations",
        short_description="Tune model choice, batching, caching, distillation, and background jobs.",
        recommended_neuroengine_use="Reduce cost for repeated documentation review, data profiling, and evidence summarization.",
        implementation_status="preview_ready",
        required_inputs=["cost baseline", "latency target", "quality floor", "routing policy"],
        safety_gates=["quality floor preserved", "cache privacy review", "fallback model defined"],
        supported_agents=[agent.key for agent in AGENT_PROFILES],
    ),
]


class AgentOrchestrationService:
    def __init__(self) -> None:
        self.runs: dict[str, AgentRunResult] = {}
        self.tuning_plans: dict[str, TuningPlanResult] = {}

    def catalog(self) -> AgentCapabilityCatalog:
        return AgentCapabilityCatalog(
            agents=AGENT_PROFILES,
            tools=TOOL_DEFINITIONS,
            tuning_capabilities=TUNING_CAPABILITIES,
            hosted_tool_options=HOSTED_TOOL_OPTIONS,
            cloud_expansion_targets=CLOUD_EXPANSION_TARGETS,
        )

    def list_runs(self) -> list[AgentRunResult]:
        return list(self.runs.values())

    def list_tunings(self) -> list[TuningCapability]:
        return TUNING_CAPABILITIES

    def list_tuning_plans(self) -> list[TuningPlanResult]:
        return list(self.tuning_plans.values())

    def preview_tuning_plan(self, request: TuningPlanRequest) -> TuningPlanResult:
        return self._build_tuning_plan(request, persist=False)

    def create_tuning_plan(self, request: TuningPlanRequest) -> TuningPlanResult:
        if request.mode != "dry_run" and not os.getenv("OPENAI_API_KEY"):
            raise HTTPException(
                status_code=409,
                detail="OPENAI_API_KEY is required for execute mode; use dry_run to preview tuning plans.",
            )
        plan = self._build_tuning_plan(request, persist=True)
        self.tuning_plans[plan.plan_id] = plan
        return plan

    def preview_run(self, request: AgentRunRequest) -> AgentRunResult:
        run = self._build_run(request, execute=False)
        self.runs[run.run_id] = run
        return run

    async def run(self, request: AgentRunRequest) -> AgentRunResult:
        if request.mode == "dry_run":
            return self.preview_run(request)
        if not os.getenv("OPENAI_API_KEY"):
            raise HTTPException(
                status_code=409,
                detail="OPENAI_API_KEY is required for execute mode; use dry_run to preview payloads.",
            )
        run = self._build_run(request, execute=True)
        # Execution hook intentionally isolated for the next implementation slice.
        run.status = "ready_for_openai_execution"
        run.execution_notes.append("Execution mode validated credentials; live Responses API call is not enabled in this slice.")
        self.runs[run.run_id] = run
        return run

    def _build_run(self, request: AgentRunRequest, execute: bool) -> AgentRunResult:
        agent = self._agent(request.agent_key)
        tool_keys = request.selected_tools or agent.supported_tools
        tools = self._responses_tools(tool_keys, request)
        payload = {
            "model": request.model or agent.default_model,
            "input": self._agent_input(agent, request),
            "tools": tools,
        }
        if request.background:
            payload["background"] = True
        return AgentRunResult(
            run_id=f"agent-{uuid4().hex[:10]}",
            agent_key=agent.key,
            mode=request.mode,
            status="ready_for_execution" if execute else "dry_run_preview",
            responses_payload=payload,
            selected_tool_keys=tool_keys,
            execution_notes=[
                "Payload is compatible with OpenAI Responses API tool configuration.",
                "NeuroEngine function tools map to existing gateway endpoints.",
                "Dry-run mode does not call external AI providers or expose secrets.",
            ],
        )

    def _build_tuning_plan(self, request: TuningPlanRequest, persist: bool) -> TuningPlanResult:
        selected = self._selected_tunings(request.tuning_keys)
        if request.target_agent_key:
            self._agent(request.target_agent_key)
        ordered_steps = [
            {
                "step": index + 1,
                "tuning_key": tuning.key,
                "label": tuning.label,
                "status": tuning.implementation_status,
                "required_inputs": tuning.required_inputs,
                "safety_gates": tuning.safety_gates,
                "recommended_use": tuning.recommended_neuroengine_use,
            }
            for index, tuning in enumerate(selected)
        ]
        required_evidence = sorted(
            {
                "approved dataset profile",
                "human review owner",
                "baseline evaluation result",
                "promotion rollback rule",
                *[input_name for tuning in selected for input_name in tuning.required_inputs],
            }
        )
        payload_preview = {
            "model": DEFAULT_MODEL,
            "input": [
                {
                    "role": "developer",
                    "content": (
                        "You are the NeuroEngine AI tuning planner. Build governed healthcare AI tuning plans "
                        "with explicit evidence, safety gates, and human approval. Do not start live fine-tuning "
                        "or transmit sensitive data."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"Objective: {request.objective}\n"
                        f"Dataset: {request.dataset_id or 'not specified'}\n"
                        f"Target agent: {request.target_agent_key or 'not specified'}\n"
                        f"Requested tunings: {', '.join(tuning.key for tuning in selected)}"
                    ),
                },
            ],
            "tools": [
                {
                    "type": "function",
                    "name": "preview_tuning_plan",
                    "description": "Preview governed NeuroEngine AI tuning plan steps.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "tuning_keys": {"type": "array", "items": {"type": "string"}},
                            "dataset_id": {"type": "string"},
                            "target_agent_key": {"type": "string"},
                        },
                    },
                }
            ],
        }
        return TuningPlanResult(
            plan_id=f"tuning-plan-{uuid4().hex[:10]}",
            status="created" if persist else "dry_run_preview",
            dataset_id=request.dataset_id,
            target_agent_key=request.target_agent_key,
            selected_tunings=selected,
            ordered_steps=ordered_steps,
            required_evidence=required_evidence,
            safety_notes=[
                "This tuning plan is a governed preview and does not start live model training.",
                "Healthcare tuning requires human approval, eval evidence, and PHI/data-use checks before promotion.",
                "External fine-tuning, distillation, or reinforcement jobs require approved platform credentials.",
            ],
            responses_payload_preview=payload_preview,
        )

    @staticmethod
    def _selected_tunings(tuning_keys: list[str]) -> list[TuningCapability]:
        if not tuning_keys:
            return TUNING_CAPABILITIES
        selected: list[TuningCapability] = []
        for tuning_key in tuning_keys:
            match = next((tuning for tuning in TUNING_CAPABILITIES if tuning.key == tuning_key), None)
            if match is None:
                raise HTTPException(status_code=404, detail=f"tuning capability not found: {tuning_key}")
            selected.append(match)
        return selected

    @staticmethod
    def _agent(agent_key: str) -> AgentProfile:
        for agent in AGENT_PROFILES:
            if agent.key == agent_key:
                return agent
        raise HTTPException(status_code=404, detail="agent not found")

    @staticmethod
    def _tool(tool_key: str) -> AgentToolDefinition:
        for tool in TOOL_DEFINITIONS:
            if tool.key == tool_key:
                return tool
        raise HTTPException(status_code=404, detail=f"agent tool not found: {tool_key}")

    def _responses_tools(self, tool_keys: list[str], request: AgentRunRequest) -> list[dict[str, object]]:
        tools: list[dict[str, object]] = []
        for tool_key in tool_keys:
            if tool_key == "web_search_preview":
                if request.include_web_search:
                    tools.append({"type": "web_search_preview"})
                continue
            if tool_key == "file_search":
                if request.include_file_search:
                    tools.append({"type": "file_search", "vector_store_ids": request.vector_store_ids})
                continue
            definition = self._tool(tool_key)
            tools.append(
                {
                    "type": "function",
                    "name": definition.key,
                    "description": f"{definition.description} Target: {definition.target}",
                    "parameters": definition.request_schema,
                }
            )
        if request.include_web_search and not any(tool.get("type") == "web_search_preview" for tool in tools):
            tools.append({"type": "web_search_preview"})
        if request.include_file_search and not any(tool.get("type") == "file_search" for tool in tools):
            tools.append({"type": "file_search", "vector_store_ids": request.vector_store_ids})
        if request.include_remote_mcp:
            for server_url in request.remote_mcp_servers:
                tools.append(
                    {
                        "type": "mcp",
                        "server_label": "neuroengine-remote-mcp",
                        "server_description": "Approved NeuroEngine remote MCP connector.",
                        "server_url": server_url,
                        "require_approval": "always",
                    }
                )
        return tools

    @staticmethod
    def _agent_input(agent: AgentProfile, request: AgentRunRequest) -> list[dict[str, str]]:
        context = f"Dataset: {request.dataset_id}" if request.dataset_id else "Dataset: not specified"
        return [
            {"role": "developer", "content": agent.instructions},
            {
                "role": "user",
                "content": (
                    f"Objective: {request.objective}\n{context}\n"
                    "Return next actions, required tool calls, human review gates, and safety limitations."
                ),
            },
        ]
