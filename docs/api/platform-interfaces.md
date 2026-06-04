# Platform Interfaces

## External interfaces

### REST

Used for:

- Clinical system integrations
- Hospital admin operations
- Device onboarding and webhook receivers

### GraphQL

Used for:

- Frontend aggregation
- Service workspace dashboards
- Cross-service summary views

### WebSockets

Used for:

- Real-time neurological monitoring
- Alerting and streaming dashboards
- Human-in-the-loop escalation consoles

### FHIR APIs

Used for:

- Patient, encounter, observation, condition, medication, and document exchange
- Write-back of governed AI findings and clinical events

### MCP interfaces

Used for:

- Agent tool interoperability
- Model routing tools
- Research retrieval and governed execution

## Internal interfaces

### gRPC

Used for:

- Low-latency service-to-service calls
- Agent runtime integration
- Multimodal feature pipelines

### Kafka topics

Used for:

- EEG events
- Wearable telemetry
- Sleep analytics streams
- Agent audit events
- Workflow triggers

## API governance rules

- Every interface must declare tenant, facility, and environment context
- Clinical write operations require explicit provenance and audit metadata
- Sensitive agent actions must pass policy checks before execution
- Model invocation metadata must be capturable for cost, latency, and safety analysis
