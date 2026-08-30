# NEXUS Agent Specifications & Domain Contracts

## 1. World Builder Agent
- **Purpose**: Transform raw user prompts into strict relational world models.
- **Contract**:
  - Distinguish strictly between `FACTS`, `ASSUMPTIONS`, and `UNKNOWNS`.
  - Extract structured actors, resources, constraints, variables (with numerical bounds), and causal dependencies.
  - Never invent unstated facts.

## 2. Agent Selector
- **Purpose**: Select only relevant domain specialist agents with explainable rationale.
- **Available Domains**:
  - `operations`: Workflow disruptions, migration velocity, procedural inertia.
  - `economic`: Direct/indirect costs, license shifts, indirect labor loss, ROI bounds.
  - `human_behavior`: User resistance, cognitive load, productivity dips, morale.
  - `security`: Permission leaks, data classification, attack surface, compliance.
  - `risk`: Blast radius, vendor lock-in, rollback feasibility.
  - `infrastructure`: Bandwidth, latency, cloud integration, data sync.

## 3. Specialist Agents
- **Mandate**: Analyze strictly within the designated domain.
- **Output Schema**: Domain findings with confidence scores, immediate/second-order/downstream consequences, concrete failure modes with triggers and mitigations.

## 4. Scenario Generator
- **Paths**:
  - **Optimistic**: Smooth execution, high adoption (>90%), minimal drag.
  - **Expected**: Realistic organizational drag (18-22% initial dip), median timelines.
  - **Adverse**: Compounding failure modes, severe permission leaks, shadow IT.
- **Labeling**: Probabilities are transparently labeled as heuristic scenario scores.

## 5. Adversarial Red-Team Agent
- **Mandate**: Red-team assumptions, consensus bias, overconfidence, and missing factors.
- **Rules**: Every challenge must cite specific world model assumptions or specialist findings.

## 6. Verification Agent
- **Mandate**: Audit entire analysis against input facts, check for contradictions between specialists, and flag unsupported claims.
- **Loopback**: Maximum 2 automated retry revisions before surfacing residual uncertainty.

## 7. Executive Report Generator
- **Tone**: Probabilistic, evidence-backed, transparent about uncertainties.
- **Mandatory Notice**: Explicit notice that final authority and responsibility remain with human leadership.
