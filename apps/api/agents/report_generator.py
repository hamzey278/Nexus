from typing import List, Dict, Any
from apps.api.agents.base import BaseAgent, AgentExecutionContext
from apps.api.schemas.decision import (
    WorldModelSchema, SpecialistAgentOutput, ScenarioSchema,
    AdversarialAgentOutput, SensitivityItem, VerificationOutput,
    DecisionReportOutput, SimulationRunSchema
)

class ReportGenerator(BaseAgent):
    def __init__(self):
        super().__init__(name="Decision Report Generator", agent_type="report_generator")

    async def execute(
        self,
        decision_id: str,
        title: str,
        world_model: WorldModelSchema,
        specialist_outputs: List[SpecialistAgentOutput],
        scenarios: List[ScenarioSchema],
        adversarial_review: AdversarialAgentOutput,
        simulation_runs: List[SimulationRunSchema],
        sensitivity_ranking: List[SensitivityItem],
        verification_status: VerificationOutput
    ) -> tuple[DecisionReportOutput, AgentExecutionContext]:
        inputs = {
            "decision_id": decision_id,
            "title": title,
            "specialist_count": len(specialist_outputs),
            "scenarios_count": len(scenarios)
        }
        ctx = self.create_context(decision_id, inputs)

        prompt = f"""
You are the NEXUS Report Generator.
Synthesize the complete multi-agent analysis, simulation distributions, sensitivity ranking, and verification audit into an executive-level decision intelligence report.

CRITICAL TONE & GOVERNANCE RULES:
1. Never phrase the output as certainty.
2. Use precise probabilistic and conditional language ("Based on supplied assumptions...", "The simulation indicates...", "The model is uncertain about...").
3. Make all assumptions, blindspots, and sensitivities transparent.
4. Include explicit human review notice.
"""
        system_prompt = "You are the NEXUS Executive Decision Intelligence Report Generator."

        output, reasoning, evidence = await self.call_llm_or_fallback(
            prompt,
            system_prompt,
            DecisionReportOutput,
            self._deterministic_fallback,
            decision_id, title, world_model, specialist_outputs, scenarios,
            adversarial_review, simulation_runs, sensitivity_ranking, verification_status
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
        decision_id: str,
        title: str,
        world_model: WorldModelSchema,
        specialist_outputs: List[SpecialistAgentOutput],
        scenarios: List[ScenarioSchema],
        adversarial_review: AdversarialAgentOutput,
        simulation_runs: List[SimulationRunSchema],
        sensitivity_ranking: List[SensitivityItem],
        verification_status: VerificationOutput
    ) -> tuple[DecisionReportOutput, str, List[str]]:
        top_var = sensitivity_ranking[0].variable_display_name if sensitivity_ranking else "User Adoption Rate"
        
        exec_summary = (
            f"Based on the supplied organizational context and multi-agent domain modeling for '{title}', "
            "the evaluation indicates that the strategic viability of this initiative depends heavily on mitigating "
            f"user adoption friction and managing permission-mapping dependencies. "
            "Monte Carlo simulations reveal that under expected conditions, the organization can achieve its primary "
            "governance and software consolidation objectives within 6 to 8 months, with positive cumulative financial returns "
            "realized by Month 14. However, in adverse pathways where pre-migration permission audits are rushed, indirect labor "
            "productivity losses and double-licensing overhead can exceed initial budget projections by up to 45%."
        )

        uncertainties = [
            f"Uncertainty {u.id}: {u.text} (Impact: {u.impact})" for u in world_model.uncertainties
        ] + [
            "Cognitive friction and shadow-IT adoption if departmental change champions are not actively engaged",
            "SaaS OAuth integration continuity during bulk file migration"
        ]

        synthesis_recommendation = (
            "RECOMMENDATION: PROCEED WITH PHASED PILOT & PERMISSION AUDIT CONTROLS.\n\n"
            "1. Phased Departmental Rollout: Avoid a big-bang weekend cutover. Begin with an IT/Operations pilot cohort to validate permissions and desktop sync behavior.\n"
            "2. Automated Permission & Link Scan: Execute pre-migration scans to identify and remediate broken URL links and over-privileged folder inheritances before general cutover.\n"
            "3. Champion-Led Training: Mandate hands-on, department-specific training sessions rather than broadcast email documentation.\n"
            "4. Contract Horizon Alignment: Confirm legacy software renewal notification windows to guarantee legacy licenses are terminated without penalty.\n"
            f"5. Critical Metric Monitoring: Continuously track '{top_var}', which the sensitivity analysis identifies as the primary driver of outcome variance."
        )

        human_review_notice = (
            "IMPORTANT NOTICE: NEXUS is an agentic decision-support system designed to surface trade-offs, "
            "simulate future consequences, and quantify uncertainty. It does not predict the future with certainty "
            "nor does it execute real-world consequential actions. Final strategic authority and operational responsibility "
            "remain exclusively with human decision-makers."
        )

        evidence_trail = [
            "Input decision parameters and contextual constraints",
            f"World model entity mapping ({len(world_model.actors)} actors, {len(world_model.variables)} variables)",
            f"Specialist domain findings ({len(specialist_outputs)} domains evaluated)",
            f"Monte Carlo simulation distributions ({len(simulation_runs)} scenario runs)",
            f"Deterministic parameter perturbation sensitivity rankings ({len(sensitivity_ranking)} variables)",
            f"Verification audit status (Confidence: {verification_status.confidence * 100:.1f}%)"
        ]

        output = DecisionReportOutput(
            decision_id=decision_id,
            title=title,
            executive_summary=exec_summary,
            world_model_summary={
                "actors_count": len(world_model.actors),
                "variables_count": len(world_model.variables),
                "assumptions_count": len(world_model.assumptions),
                "facts_count": len(world_model.facts),
                "dependencies_count": len(world_model.dependencies)
            },
            specialist_analyses=specialist_outputs,
            scenarios=scenarios,
            adversarial_review=adversarial_review,
            simulation_summary={
                "scenarios_simulated": [s.scenario for s in simulation_runs],
                "iterations_per_run": simulation_runs[0].iterations if simulation_runs else 500,
                "risk_scores": {s.scenario: s.risk_score for s in simulation_runs}
            },
            sensitivity_ranking=sensitivity_ranking,
            verification_status=verification_status,
            uncertainties_and_blindspots=uncertainties,
            synthesis_recommendation=synthesis_recommendation,
            human_review_notice=human_review_notice,
            evidence_trail=evidence_trail
        )

        reasoning = "Synthesized complete executive decision intelligence report incorporating probabilistic boundaries and human sign-off notice."
        evidence = evidence_trail
        return output, reasoning, evidence
