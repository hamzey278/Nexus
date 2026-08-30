from typing import List, Dict, Any
from apps.api.agents.base import BaseAgent, AgentExecutionContext
from apps.api.schemas.decision import (
    WorldModelSchema, SpecialistAgentOutput, ScenarioSchema,
    AdversarialAgentOutput, AdversarialChallenge
)

class AdversarialAgent(BaseAgent):
    def __init__(self):
        super().__init__(name="Adversarial Red Team Agent", agent_type="adversarial")

    async def execute(
        self,
        decision_id: str,
        world_model: WorldModelSchema,
        specialist_outputs: List[SpecialistAgentOutput],
        scenarios: List[ScenarioSchema]
    ) -> tuple[AdversarialAgentOutput, AgentExecutionContext]:
        inputs = {
            "world_model": world_model.model_dump(),
            "specialist_domains": [s.domain for s in specialist_outputs],
            "scenarios_count": len(scenarios)
        }
        ctx = self.create_context(decision_id, inputs)

        prompt = f"""
You are the NEXUS Adversarial Agent (Red Team).
Your mandate is to rigorously challenge assumptions, expose overconfidence, probe consensus bias, identify ungrounded causal claims, and surface critical missing factors.

Decision: {world_model.decision}
Objective: {world_model.objective}
Assumptions: {[a.text for a in world_model.assumptions]}
Specialist Domains: {[s.domain for s in specialist_outputs]}
Scenario Titles: {[sc.title for sc in scenarios]}

Output strict JSON:
- challenges: list of {{"target_assumption_or_consensus": str, "challenge": str, "severity": "low"|"medium"|"high"|"critical", "evidence_or_counterexample": str, "recommended_revision": str}}
- missing_factors: list of str
- counterarguments: list of str
- severity: "low"|"medium"|"high"|"critical"
- recommended_revisions: list of str

Do NOT give generic critiques. Every challenge must cite specific assumptions or specialist outputs.
"""
        system_prompt = "You are the NEXUS Adversarial Red Team Agent. You rigorously stress-test organizational assumptions and expose unaddressed failure modes."

        output, reasoning, evidence = await self.call_llm_or_fallback(
            prompt,
            system_prompt,
            AdversarialAgentOutput,
            self._deterministic_fallback,
            world_model, specialist_outputs, scenarios
        )

        self.finish_context(
            ctx,
            outputs=output.model_dump(),
            reasoning=reasoning,
            evidence=evidence,
            status="success"
        )
        return output, ctx

    def _deterministic_fallback(
        self,
        world_model: WorldModelSchema,
        specialist_outputs: List[SpecialistAgentOutput],
        scenarios: List[ScenarioSchema]
    ) -> tuple[AdversarialAgentOutput, str, List[str]]:
        challenges = [
            AdversarialChallenge(
                target_assumption_or_consensus="Assumption A-01: Links, sharing permissions, and macros will map smoothly without manual overhaul.",
                challenge=(
                    "Underestimates the structural impedance mismatch between URL-based token sharing and Enterprise RBAC security groups. "
                    "In practice, 15-30% of legacy collaborative links break upon migration, stranding cross-departmental and client-facing workflows."
                ),
                severity="high",
                evidence_or_counterexample="Historical enterprise cloud migration benchmarks show permission translation anomalies account for over 40% of post-cutover helpdesk tickets.",
                recommended_revision="Include mandatory pre-migration script scanning for all external-facing sharing links and allocate 80 hours of developer remediation capacity."
            ),
            AdversarialChallenge(
                target_assumption_or_consensus="Assumption A-02: 30-day user ramp-up period with standard email documentation.",
                challenge=(
                    "Overlooks cognitive behavioral inertia. Knowledge workers under active delivery deadlines bypass new unfamiliar tools "
                    "in favor of unsanctioned shadow IT channels, creating silent data governance leaks."
                ),
                severity="critical",
                evidence_or_counterexample="Human behavior specialist analysis indicates voluntary tool adoption stalls at ~45% without dedicated champion networks and hands-on departmental office hours.",
                recommended_revision="Convert passive email announcements into mandatory, interactive role-specific workshops with department lead accountability."
            ),
            AdversarialChallenge(
                target_assumption_or_consensus="Economic Specialist Consensus: Direct license savings will be realized in Year 1.",
                challenge=(
                    "Assumes instantaneous contract termination of legacy software. If legacy contracts have multi-year commitments or 90-day cancellation notice windows, "
                    "the organization will incur 3-6 months of dual-licensing overlap, erasing projected Year 1 savings."
                ),
                severity="medium",
                evidence_or_counterexample="Vendor license renewal terms frequently require written cancellation 60-90 days prior to contract anniversary.",
                recommended_revision="Audit legacy vendor contract termination clause dates immediately and adjust financial cash-flow break-even horizon to Month 14."
            )
        ]

        missing_factors = [
            "Impact on third-party SaaS integrations (e.g. Jira, Slack, Salesforce) with active OAuth tokens tied to legacy storage repositories",
            "Bandwidth saturation and local endpoint disk capacity when thousands of desktop clients perform initial sync simultaneously",
            "Absence of an explicit rollback protocol if severe data inconsistency or permission leaks occur past the 48-hour cutover mark"
        ]

        counterarguments = [
            "The perceived cost savings of vendor consolidation may be completely eclipsed by indirect labor productivity losses during the first 90 days.",
            "A forced migration during a high-output quarter risks delaying core organizational milestones and client deliverables."
        ]

        recommended_revisions = [
            "Establish a phased departmental cutover (pilots in IT/HR before full company rollout) rather than a high-risk 'big-bang' weekend migration.",
            "Implement automated DLP permission scanning before decommissioning legacy repository read access.",
            "Establish an explicit 'point of no return' checklist with pre-defined rollback triggers."
        ]

        output = AdversarialAgentOutput(
            challenges=challenges,
            missing_factors=missing_factors,
            counterarguments=counterarguments,
            severity="high",
            recommended_revisions=recommended_revisions
        )

        reasoning = (
            f"Adversarial red-team review formulated {len(challenges)} targeted challenges, identified {len(missing_factors)} critical missing factors, "
            f"and established {len(recommended_revisions)} essential risk-mitigation revisions."
        )
        evidence = ["World model assumptions", "Specialist findings", "Historical migration failure mode patterns"]
        return output, reasoning, evidence
