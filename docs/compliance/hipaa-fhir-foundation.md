# HIPAA and FHIR Foundation

## Baseline principles

- Minimize PHI movement across services
- Use FHIR-native schemas where clinical interoperability is required
- Segregate research, operational, and patient-facing contexts
- Log every material access, generation, and notification event
- Treat model prompts and outputs as governed clinical artifacts when they influence care workflows

## Security controls

- OAuth2.1 and OIDC through Keycloak
- Secret management through OCI Vault or equivalent
- Encryption at rest and in transit
- Least-privilege service identities
- Policy enforcement before high-risk agent actions

## Data governance

- Tag modalities and datasets by sensitivity level
- Track provenance for multimodal features and AI outputs
- Maintain retention and deletion policies aligned to regulatory and institutional obligations
- Separate research sandboxes from clinical production workloads
