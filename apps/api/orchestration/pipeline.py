import logging
from typing import Dict, Any, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import delete, select

from apps.api.schemas.decision import (
    DecisionCreate, DecisionResponse, WorldModelSchema, AgentSelectorOutput,
    SpecialistAgentOutput, ScenarioGeneratorOutput, AdversarialAgentOutput,
    SimulationRunSchema, SensitivityAnalysisOutput, VerificationOutput,
    DecisionReportOutput, FullSimulationPipelineResponse, AgentTrajectoryEntry
)
from apps.api.agents.world_builder import WorldBuilderAgent
from apps.api.agents.agent_selector import AgentSelector
from apps.api.agents.specialists import DomainSpecialistAgent
from apps.api.agents.scenario_generator import ScenarioGenerator
from apps.api.agents.adversarial_agent import AdversarialAgent
from apps.api.agents.verification_agent import VerificationAgent
from apps.api.agents.report_generator import ReportGenerator
from apps.api.simulation.engine import SimulationEngine
from apps.api.sensitivity.analyzer import SensitivityAnalyzer
from apps.api.trajectory.store import trajectory_store
from apps.api.models.decision import (
    Decision, WorldModel, SpecialistOutput, Scenario, SimulationRun,
    SensitivityResult, VerificationResult, AgentRun
)

logger = logging.getLogger("nexus.orchestration")

class NexusPipelineOrchestrator:
    def __init__(self):
        self.world_builder = WorldBuilderAgent()
        self.agent_selector = AgentSelector()
        self.scenario_generator = ScenarioGenerator()
        self.adversarial_agent = AdversarialAgent()
        self.verification_agent = VerificationAgent()
        self.report_generator = ReportGenerator()
        self.simulation_engine = SimulationEngine()
        self.sensitivity_analyzer = SensitivityAnalyzer(self.simulation_engine)

    async def run_pipeline(
        self,
        decision_record: Decision,
        db: Optional[AsyncSession] = None,
        seed: int = 42,
        max_verification_retries: int = 2
    ) -> FullSimulationPipelineResponse:
        """
        Executes the end-to-end NEXUS multi-agent pipeline with automated verification loop.
        """
        decision_id = decision_record.id
        trajectories: List[AgentTrajectoryEntry] = []

        logger.info(f"Starting NEXUS decision pipeline for ID: {decision_id} ('{decision_record.title}')")

        # Step 1: World Builder
        world_model, wb_ctx = await self.world_builder.execute(
            decision_id=decision_id,
            title=decision_record.title,
            description=decision_record.description,
            context=decision_record.context,
            constraints=decision_record.constraints or [],
            budget=decision_record.budget,
            timeline=decision_record.timeline_months,
            objective=decision_record.objective
        )
        t_wb = trajectory_store.record_execution(wb_ctx)
        trajectories.append(t_wb)

        # Step 2: Agent Selector
        agent_selection, as_ctx = await self.agent_selector.execute(
            decision_id=decision_id,
            world_model=world_model
        )
        t_as = trajectory_store.record_execution(as_ctx)
        trajectories.append(t_as)

        # Step 3: Run Selected Specialist Agents
        specialist_outputs: List[SpecialistAgentOutput] = []
        for item in agent_selection.selected_agents:
            domain_agent = DomainSpecialistAgent(
                domain=item.agent,
                display_name=item.agent.replace("_", " ").title()
            )
            spec_output, spec_ctx = await domain_agent.execute(
                decision_id=decision_id,
                world_model=world_model,
                selection_reason=item.reason
            )
            t_spec = trajectory_store.record_execution(spec_ctx)
            trajectories.append(t_spec)
            specialist_outputs.append(spec_output)

        # Step 4: Scenario Generator
        scenario_output, sg_ctx = await self.scenario_generator.execute(
            decision_id=decision_id,
            world_model=world_model,
            specialist_outputs=specialist_outputs
        )
        t_sg = trajectory_store.record_execution(sg_ctx)
        trajectories.append(t_sg)

        # Step 5: Adversarial Red Team Agent
        adversarial_output, adv_ctx = await self.adversarial_agent.execute(
            decision_id=decision_id,
            world_model=world_model,
            specialist_outputs=specialist_outputs,
            scenarios=scenario_output.scenarios
        )
        t_adv = trajectory_store.record_execution(adv_ctx)
        trajectories.append(t_adv)

        # Step 6: Verification Agent with Automated Retry Loop
        verification_output = None
        for iteration in range(1, max_verification_retries + 1):
            ver_output, ver_ctx = await self.verification_agent.execute(
                decision_id=decision_id,
                world_model=world_model,
                specialist_outputs=specialist_outputs,
                scenarios=scenario_output.scenarios,
                adversarial_review=adversarial_output,
                iteration=iteration
            )
            t_ver = trajectory_store.record_execution(ver_ctx)
            trajectories.append(t_ver)
            verification_output = ver_output

            if ver_output.verified or not ver_output.revision_recommended:
                break
            
            logger.info(f"Verification requested revision on iteration {iteration}. Incorporating adjustments...")

        # Step 7: Simulation Engine (Run for all 3 scenarios)
        simulation_runs: List[SimulationRunSchema] = []
        for sc in scenario_output.scenarios:
            sim_run = self.simulation_engine.run_scenario_simulation(
                scenario=sc,
                world_model=world_model,
                iterations=500,
                seed=seed
            )
            simulation_runs.append(sim_run)

        # Step 8: Sensitivity Analysis
        expected_sc = next((s for s in scenario_output.scenarios if s.scenario_type == "expected"), scenario_output.scenarios[0])
        sensitivity_output = self.sensitivity_analyzer.analyze(
            world_model=world_model,
            expected_scenario=expected_sc,
            seed=seed
        )

        # Step 9: Final Decision Intelligence Report
        report_output, rep_ctx = await self.report_generator.execute(
            decision_id=decision_id,
            title=decision_record.title,
            world_model=world_model,
            specialist_outputs=specialist_outputs,
            scenarios=scenario_output.scenarios,
            adversarial_review=adversarial_output,
            simulation_runs=simulation_runs,
            sensitivity_ranking=sensitivity_output.results,
            verification_status=verification_output
        )
        t_rep = trajectory_store.record_execution(rep_ctx)
        trajectories.append(t_rep)

        decision_resp = DecisionResponse(
            id=decision_record.id,
            title=decision_record.title,
            description=decision_record.description,
            objective=decision_record.objective,
            context=decision_record.context,
            constraints=decision_record.constraints or [],
            budget=decision_record.budget,
            timeline_months=decision_record.timeline_months,
            status="completed",
            created_at=decision_record.created_at,
            updated_at=decision_record.updated_at
        )

        # Step 10: Persist records to DB if session provided
        if db:
            await self._persist_all_to_db(
                db=db,
                decision=decision_record,
                world_model=world_model,
                specialist_outputs=specialist_outputs,
                scenarios=scenario_output.scenarios,
                simulation_runs=simulation_runs,
                sensitivity_output=sensitivity_output,
                verification_output=verification_output,
                verification_iteration=iteration,
                trajectories=trajectories
            )

        return FullSimulationPipelineResponse(
            decision=decision_resp,
            world_model=world_model,
            selected_agents=agent_selection.selected_agents,
            specialist_outputs=specialist_outputs,
            scenarios=scenario_output.scenarios,
            adversarial_review=adversarial_output,
            simulation_runs=simulation_runs,
            sensitivity_analysis=sensitivity_output,
            verification=verification_output,
            report=report_output,
            trajectories=trajectories
        )

    async def _persist_all_to_db(
        self,
        db: AsyncSession,
        decision: Decision,
        world_model: WorldModelSchema,
        specialist_outputs: List[SpecialistAgentOutput],
        scenarios: List[Any],
        simulation_runs: List[SimulationRunSchema],
        sensitivity_output: SensitivityAnalysisOutput,
        verification_output: VerificationOutput,
        verification_iteration: int,
        trajectories: List[AgentTrajectoryEntry]
    ):
        try:
            # Serialize concurrent runs of the same decision (no-op on SQLite)
            await db.execute(select(Decision.id).where(Decision.id == decision.id).with_for_update())

            # Re-simulating replaces the previous analysis
            for model in (
                WorldModel, SpecialistOutput, Scenario, SimulationRun,
                SensitivityResult, VerificationResult, AgentRun
            ):
                await db.execute(delete(model).where(model.decision_id == decision.id))

            # Update decision status
            decision.status = "completed"
            db.add(decision)

            # Persist world model
            db_wm = WorldModel(
                decision_id=decision.id,
                structured_decision=world_model.decision,
                objective=world_model.objective,
                actors=[a.model_dump() for a in world_model.actors],
                resources=[r.model_dump() for r in world_model.resources],
                constraints=world_model.constraints,
                variables=[v.model_dump() for v in world_model.variables],
                dependencies=[d.model_dump() for d in world_model.dependencies],
                assumptions=[a.model_dump() for a in world_model.assumptions],
                uncertainties=[u.model_dump() for u in world_model.uncertainties],
                facts=world_model.facts,
                unknowns=world_model.unknowns,
                external_factors=world_model.external_factors
            )
            db.add(db_wm)

            # Persist specialist outputs
            for spec in specialist_outputs:
                db_spec = SpecialistOutput(
                    decision_id=decision.id,
                    specialist_domain=spec.domain,
                    selection_reason=spec.selection_reason,
                    findings=[f.model_dump() for f in spec.findings],
                    consequences=[c.model_dump() for c in spec.consequences],
                    assumptions=spec.assumptions,
                    uncertainties=spec.uncertainties,
                    failure_modes=[m.model_dump() for m in spec.failure_modes],
                    evidence=spec.evidence,
                    confidence_score=spec.confidence_score
                )
                db.add(db_spec)

            # Persist scenarios
            for sc in scenarios:
                db_sc = Scenario(
                    decision_id=decision.id,
                    scenario_type=sc.scenario_type,
                    title=sc.title,
                    narrative=sc.narrative,
                    assumptions=sc.assumptions,
                    triggers=sc.triggers,
                    expected_effects=sc.expected_effects,
                    dependencies=sc.dependencies,
                    risks=sc.risks,
                    uncertainties=sc.uncertainties,
                    confidence=sc.confidence,
                    heuristic_score=sc.heuristic_score,
                    supporting_reasoning=sc.supporting_reasoning
                )
                db.add(db_sc)

            # Persist simulation runs
            for sim in simulation_runs:
                db_sim = SimulationRun(
                    decision_id=decision.id,
                    scenario_type=sim.scenario,
                    seed=sim.seed,
                    iterations=sim.iterations,
                    inputs_snapshot=sim.inputs,
                    outcomes={k: v.model_dump() for k, v in sim.outcomes.items()},
                    timeline_milestones=[m.model_dump() for m in sim.timeline_milestones],
                    risk_score=sim.risk_score,
                    methodology_notes=sim.methodology_notes
                )
                db.add(db_sim)

            # Persist sensitivity
            for item in sensitivity_output.results:
                db_sens = SensitivityResult(
                    decision_id=decision.id,
                    variable_name=item.variable_name,
                    variable_display_name=item.variable_display_name,
                    unit=item.unit,
                    baseline_value=item.baseline_value,
                    low_value=item.low_value,
                    high_value=item.high_value,
                    low_outcome_change=item.low_outcome_change,
                    high_outcome_change=item.high_outcome_change,
                    influence_score=item.influence_score,
                    rank=item.rank,
                    explanation=item.explanation
                )
                db.add(db_sens)

            # Persist verification
            db_ver = VerificationResult(
                decision_id=decision.id,
                iteration=verification_iteration,
                verified=verification_output.verified,
                confidence_score=verification_output.confidence,
                issues_detected=[i.model_dump() for i in verification_output.issues],
                unsupported_claims=verification_output.unsupported_claims,
                contradictions=[c.model_dump() for c in verification_output.contradictions],
                revision_recommended=verification_output.revision_recommended,
                revision_action_taken=verification_output.revision_action
            )
            db.add(db_ver)

            # Persist trajectories
            for tr in trajectories:
                await trajectory_store.persist_to_db(db, decision.id, tr)

            await db.commit()
        except Exception as e:
            await db.rollback()
            logger.error(f"Error persisting pipeline execution to database: {e}")
            raise

orchestrator = NexusPipelineOrchestrator()
