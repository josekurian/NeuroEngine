# Clinical Service Interface Matrix

| Service | Frontend Route | Primary APIs | Required MCP | Primary Agent Team |
| --- | --- | --- | --- | --- |
| Neuro-Wellness AI | `/services/neuro-wellness` | GraphQL, REST, WebSocket | wearable-mcp, ai-gateway-mcp, compliance-mcp | Wellness and Coordination Team |
| Seizure Intelligence | `/services/seizure-intelligence` | GraphQL, REST, gRPC, WebSocket | eeg-mcp, ehr-mcp, ai-gateway-mcp, compliance-mcp | Seizure Intelligence Team |
| Pediatric Biomarkers | `/services/pediatric-biomarkers` | GraphQL, REST, WebSocket | wearable-mcp, sleep-mcp, ehr-mcp, compliance-mcp | Pediatric Biomarker Team |
| Sleep Analytics | `/services/sleep-analytics` | GraphQL, REST, WebSocket | sleep-mcp, wearable-mcp, ai-gateway-mcp | Sleep Intelligence Team |
| Fatigue AI | `/services/fatigue-ai` | GraphQL, REST | voice-mcp, wearable-mcp, ai-gateway-mcp, compliance-mcp | Fatigue Risk Team |
| Neuro Phenotyping | `/services/neuro-phenotyping` | GraphQL, REST, gRPC | ehr-mcp, research-mcp, ai-gateway-mcp, compliance-mcp | Longitudinal Intelligence Team |
| Multimodal Intelligence | `/services/multimodal-intelligence` | GraphQL, REST, gRPC, WebSocket | eeg-mcp, imaging-mcp, voice-mcp, wearable-mcp, ai-gateway-mcp | Multimodal Intelligence Team |
