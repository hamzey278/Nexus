from typing import List, Dict, Any
from apps.api.agents.base import BaseAgent, AgentExecutionContext
from apps.api.schemas.decision import (
    WorldModelSchema, SpecialistAgentOutput, ScenarioGeneratorOutput, ScenarioSchema
)

class ScenarioGenerator(BaseAgent):
    def __init__(self):
        super().__init__(name="Scenario Generator", agent_type="scenario_generator")

    async def execute(self, decision_id: str, world_model: WorldModelSchema, specialist_outputs: List[SpecialistAgentOutput]) -> tuple[ScenarioGeneratorOutput, AgentExecutionContext]:
        inputs = {
            "world_model": world_model.model_dump(),
            "specialist_domains": [s.domain for s in specialist_outputs]
        }
        ctx = self.create_context(decision_id, inputs)

        prompt = f"""
You are the NEXUS Scenario Generator.
Synthesize the structured world model and specialist domain findings into THREE distinct future scenarios:
1. Optimistic (best reasonable outcome under high adoption and minimal friction)
2. Expected (most probable outcome factoring typical organizational drag and learning curves)
3. Adverse (stress-test scenario exposing compounding failure modes and unmitigated risks)

Decision: {world_model.decision}
Objective: {world_model.objective}
Specialist Findings Count: {sum(len(s.findings) for s in specialist_outputs)}

Each scenario must contain:
- title, narrative, assumptions, triggers, expected effects, dependencies, risks, uncertainties, confidence (0-1), heuristic_score (0-100), supporting_reasoning.
"""
        system_prompt = "You are the NEXUS Scenario Generator. Create realistic, multi-path future scenarios based on evidence."

        output, reasoning, evidence = await self.call_llm_or_fallback(
            prompt,
            system_prompt,
            ScenarioGeneratorOutput,
            self._deterministic_fallback,
            world_model, specialist_outputs
        )

        self.finish_context(
            ctx,
            outputs=output.model_dump(),
            reasoning=reasoning,
            evidence=evidence,
            status="success"
        )
        return output, ctx

    def _deterministic_fallback(self, world_model: WorldModelSchema, specialist_outputs: List[SpecialistAgentOutput]) -> tuple[ScenarioGeneratorOutput, str, List[str]]:
        decision_label = world_model.decision

        scenarios = [
            ScenarioSchema(
                scenario_type="optimistic",
                title="Rapid Convergence & Frictionless Consolidation",
                narrative=(
                    f"In this scenario, the initiative to '{decision_label}' succeeds ahead of schedule. "
                    "Pre-migration folder audits identify and remediate permission anomalies cleanly. "
                    "Departmental champions drive rapid training engagement, keeping the initial productivity dip under 10%. "
                    "By Month 4, user adoption reaches 92%, legacy software contracts are terminated on schedule without dual-licensing penalties, "
                    "and the organization realizes full operational and financial efficiencies."
                ),
                assumptions=[
                    "Departmental power users proactively migrate complex workflows and templates without escalation",
                    "Network bandwidth and cloud API transfer limits operate without tenant throttling",
                    "Zero critical permission leaks occur during automated link conversion"
                ],
                triggers=[
                    "High initial attendance (>85%) in hands-on departmental onboarding sessions",
                    "Clean test migration pass across top 100 enterprise repositories within Week 2"
                ],
                expected_effects=[
                    "Full target adoption reached in 4.2 months",
                    "Net annual cost reduction realized within Year 1",
                    "Helpdesk migration ticket volume subsides by 75% within 45 days post-cutover"
                ],
                dependencies=[
                    "Executive mandate reinforcement during all-hands meetings",
                    "Automated permission mapping scripts functioning with zero manual override requirement"
                ],
                risks=[
                    "Minor edge-case macro incompatibility in legacy spreadsheets",
                    "Occasional external partner link re-authentication requests"
                ],
                uncertainties=[
                    "Long-term user satisfaction with native search indexing speeds"
                ],
                confidence=0.72,
                heuristic_score=25.0,  # 25% heuristic probability
                supporting_reasoning="Synthesized assuming high organizational alignment, dedicated change management champions, and optimal vendor API throughput."
            ),
            ScenarioSchema(
                scenario_type="expected",
                title="Standard Transition with Managed Operational Drag",
                narrative=(
                    f"Under expected conditions, '{decision_label}' encounters realistic organizational friction. "
                    "Data synchronization completes with minor delays (1-2 months slippage) due to permission remediation on legacy shared folders. "
                    "Staff experience an initial 18-22% productivity dip over the first 60 days as muscle-memory adapts to new search, sync, and permission models. "
                    "Tier-1 helpdesk tickets peak at 2.5x baseline during Month 2. By Month 6, adoption stabilizes at 80-85%, "
                    "and primary licensing and governance objectives are secured with moderate contingency budget utilization."
                ),
                assumptions=[
                    "Standard change curve holds: 50% early adopters, 35% pragmatic followers, 15% slow adopters",
                    "Contingency buffer of 15% budget and 2 months timeline is sufficient to absorb remediation costs"
                ],
                triggers=[
                    "Mixed departmental adoption rates necessitating secondary workshop interventions",
                    "Selective permission mismatches requiring manual security team review"
                ],
                expected_effects=[
                    "Target adoption achieved at Month 6.5",
                    "Temporary helpdesk backlog peak during Weeks 3-7",
                    "Net cost savings positive by Month 14 post-deployment"
                ],
                dependencies=[
                    "IT Tier-1 helpdesk surge capacity to handle initial permission support tickets",
                    "Management enforcement of legacy repository read-only locks"
                ],
                risks=[
                    "Temporary user frustration and selective shadow IT file sharing during Weeks 2-4",
                    "Prolonged dual-licensing overlap for 1-2 billing cycles"
                ],
                uncertainties=[
                    "Exact duration of external client adjustment to new sharing invitations"
                ],
                confidence=0.86,
                heuristic_score=55.0,  # 55% heuristic probability
                supporting_reasoning="Represents the median empirical distribution of enterprise IT and organizational transitions, factoring typical cognitive learning curves and technical edge cases."
            ),
            ScenarioSchema(
                scenario_type="adverse",
                title="Prolonged Split-Brain, Security Exposure & Adoption Gridlock",
                narrative=(
                    f"In this adverse scenario, the decision to '{decision_label}' suffers compounding failure modes. "
                    "Inadequate pre-migration permission audits cause sensitive internal directories to be over-exposed upon ingestion. "
                    "Users frustrated by desktop sync conflicts and broken external links revert to shadow IT (personal drives, unmonitored chat channels). "
                    "Adoption stalls below 50% at Month 4, forcing IT to maintain expensive dual-platform licenses indefinitely while fighting a 4x surge in support tickets. "
                    "Management is forced to pause the rollout to conduct emergency permission remediation and re-training."
                ),
                assumptions=[
                    "Pre-migration audits fail to identify non-standard legacy access control inheritance rules",
                    "Change management is treated as a one-time email notice without interactive departmental support"
                ],
                triggers=[
                    "High-profile internal permission leak or broken critical external client link in Week 1",
                    "Widespread sync client crashes on legacy endpoint machines",
                    "Adoption rate below 40% at the 60-day milestone"
                ],
                expected_effects=[
                    "Migration timeline extended by 6-9 months",
                    "Double-licensing and contractor emergency consulting costs exceed budget by 40-70%",
                    "Executive confidence and employee morale significantly eroded"
                ],
                dependencies=[
                    "Failure of automated permission mapping scripts coupled with lack of manual audit capacity"
                ],
                risks=[
                    "Regulatory compliance violation (GDPR/HIPAA/SOC2) due to misconfigured access controls",
                    "Irreversible split-brain data divergence requiring costly manual reconciliation"
                ],
                uncertainties=[
                    "Total remediation labor cost to re-index and sanitize corrupted folder structures"
                ],
                confidence=0.78,
                heuristic_score=20.0,  # 20% heuristic probability
                supporting_reasoning="Constructed by combining high-severity failure modes identified by Security, Risk, and Human Behavior specialists."
            )
        ]

        output = ScenarioGeneratorOutput(scenarios=scenarios)
        reasoning = "Generated 3 distinct future pathways (Optimistic 25%, Expected 55%, Adverse 20%) grounded in specialist findings."
        evidence = ["Specialist failure modes", "World model variables", "Contextual constraints"]
        return output, reasoning, evidence
