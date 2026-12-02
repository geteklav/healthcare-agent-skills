# Epic, FHIR and MCP context

Checked December 2, 2026. Recheck official sources before a current integration decision.

## Three different surfaces

1. **open.epic documentation MCP** is available for searching developer documentation, specifications and playbooks. It does not grant a startup access to patient records. [Official open.epic announcement](https://open.epic.com/).
2. **Agent Factory** is Epic's agent platform for health systems. Its September 2026 update describes early-adopter training and broader availability planned for 2027. Availability for a particular organization requires confirmation. [Official Epic update](https://www.epic.com/epic/post/at-agent-factory-build-a-thon-health-systems-create-their-own-ai-agents/).
3. **External MCP resources for Agent Factory** were announced for 2027, with preconfigured connectors on Epic Showroom planned from March 2027. An announcement is not a tested integration or an available contract for every startup. [Official Open@Epic announcements](https://www.oec.epic.com/).

For conventional data integration, Epic documents SMART on FHIR OAuth flows and publishes separate sandbox endpoints containing test data. A listed production endpoint is not authorization to call it. [FHIR interface guidance](https://open.epic.com/Interface/FHIR), [sandbox and endpoint directory](https://open.epic.com/MyApps/Endpoints).

## Apply the review

- Identify whether the proposal searches public documentation, reads sandbox data, connects to a customer's EHR, or exposes an external action to an Epic-hosted agent. Do not mix them into “Epic integration.”
- Establish the intended actor, authorization flow, resource scopes, patient context and authoritative enforcement boundary. Verify the exact flow in current official documentation; do not invent endpoint or scope names.
- Inspect how the application carries trusted user/tenant context from that boundary into its own tool handlers. A model-supplied patient argument does not establish authorization.
- Inspect data that leaves the EHR context for model processing, traces, caching, exports or external MCP tools. Review the organization's requirements and ownership of vendor/data-handling decisions.
- Distinguish observation from mutation, drafting from submitting, and policy-gated approval from an agent's own assertion. Do not impose a universal clinical approval rule from this skill.
- Use your own local fabricated fixtures for negative authorization/security checks. Confirm vendor sandbox rules before running tests there; ordinary API integration access is not permission for security testing. Record what was actually tested and what requires customer-side configuration or approval.

Use a connected official documentation tool when already available; otherwise read the public documentation. This skill does not install an Epic connection, obtain credentials, register an app, or claim Epic certification. No affiliation with Epic is implied.
