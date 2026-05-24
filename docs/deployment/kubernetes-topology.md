# Kubernetes Topology

## Namespaces

- `gateway`
- `ai-services`
- `agent-runtime`
- `workflow`
- `streaming`
- `monitoring`
- `security`
- `research`

## Deployment guidance

- Use OCI Kubernetes Engine as the primary cluster foundation
- Use Azure for selected AI dependencies, DR patterns, or regional integration constraints
- Keep stateful infrastructure managed or isolated from rapid application deployments
- Enforce network policies between namespaces, especially around security, clinical data, and model execution paths

## Traffic flow

1. Client applications enter through Kong or Envoy
2. Identity and token validation occur at the gateway
3. Requests route into GraphQL, REST, MCP, or streaming entrypoints
4. Middleware coordinates agent, workflow, data, and AI service access
5. Observability and audit pipelines collect the complete interaction trail
