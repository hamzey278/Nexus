# NEXUS Security Architecture & Threat Model

## 1. Safety Guardrails & Operational Boundaries
- **No Consequential Real-World Actions**: NEXUS is strictly a decision-support and scenario analysis system. It cannot trigger database writes to production corporate systems, issue API requests to third-party services, or automate personnel actions.
- **No Arbitrary Shell Execution**: Agents have zero access to system shell or arbitrary script execution tools.
- **Explicit External Tool Whitelisting**: External tool calls are restricted to structured schema-validated interfaces.

---

## 2. Credential & Secret Sanitization
The Trajectory Store (`apps/api/trajectory/store.py`) runs all inputs, outputs, and reasoning strings through an automated recursive secret scrubber:
- Keys matching `api_key`, `token`, `password`, `secret`, or `auth` are replaced with `[REDACTED_SECRET]`.
- String patterns matching standard API key formats (e.g. `sk-...`, `Bearer ...`) are redacted before database persistence.

---

## 3. Data Governance & Privacy
- Zero-API-Key offline deterministic mode allows full system evaluation in air-gapped environments without transmitting prompts to third-party AI APIs.
- When external LLMs are enabled, telemetry retention headers are configured to prevent training on enterprise context data.
