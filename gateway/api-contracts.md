# API Gateway and Interface Contracts

## Gateway role

The gateway layer is not only request routing. It is the enforcement point for hospital tenancy, FHIR-aware auth, model usage policy, and cross-service observability.

## Required gateway capabilities

- Tenant and facility context injection
- JWT, OAuth2.1, and service identity validation
- FHIR scope enforcement
- AI request rate controls and quota policies
- Streaming channel admission and throttling
- GraphQL aggregation policy checks
- Audit and trace propagation into downstream services

## Northbound interfaces

- `/api/rest/*` for clinical and administrative APIs
- `/api/graphql` for frontend aggregation
- `/api/ws/*` for monitoring and alert streaming
- `/api/fhir/*` for EHR interoperability
- `/api/mcp/*` for MCP-compatible agent tool access

## Southbound routing targets

- Middleware services
- AI clinical services
- MCP servers
- Workflow engines
- Hospital integration adapters
