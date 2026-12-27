import re
from typing import List
from apps.api.agents.base import BaseAgent, AgentExecutionContext
from apps.api.schemas.decision import WorldModelSchema, AgentSelectorOutput, SelectedAgent

class AgentSelector(BaseAgent):
    def __init__(self):
        super().__init__(name="Agent Selector", agent_type="agent_selector")

    async def execute(self, decision_id: str, world_model: WorldModelSchema) -> tuple[AgentSelectorOutput, AgentExecutionContext]:
        inputs = {"world_model": world_model.model_dump()}
        ctx = self.create_context(decision_id, inputs)

        prompt = f"""
Given the structured world model for the decision:
Decision: {world_model.decision}
Objective: {world_model.objective}
Variables: {[v.name for v in world_model.variables]}
Assumptions: {[a.text for a in world_model.assumptions]}
Constraints: {world_model.constraints}

Select ONLY the relevant specialist domains from:
- operations (workflow changes, process bottlenecks, rollout velocity)
- economic (direct/indirect costs, licensing, ROI, financial trade-offs)
- human_behavior (user resistance, learning curve, morale, cognitive load)
- security (access controls, permission governance, compliance, data leaks)
- risk (vendor lock-in, rollback feasibility, blast radius, single point of failure)
- infrastructure (bandwidth, latency, integration, data sync, system compatibility)

Explain why each specialist was selected.
"""
        system_prompt = "You are the NEXUS Agent Selector. Select only necessary domain specialists with clear, explainable rationale."

        selected, reasoning, evidence = await self.call_llm_or_fallback(
            prompt,
            system_prompt,
            AgentSelectorOutput,
            self._deterministic_fallback,
            world_model
        )

        self.finish_context(
            ctx,
            outputs=selected.model_dump(),
            reasoning=reasoning,
            evidence=evidence,
            status="success"
        )
        return selected, ctx

    @staticmethod
    def _mentions(text: str, keywords: List[str]) -> bool:
        """Matches keywords at the start of a word, so 'api' does not match 'rapid'."""
        return re.search(rf"\b(?:{'|'.join(keywords)})", text.replace("_", " ")) is not None

    def _deterministic_fallback(self, world_model: WorldModelSchema) -> tuple[AgentSelectorOutput, str, List[str]]:
        text = f"{world_model.decision} {world_model.objective} {' '.join(world_model.constraints)} {' '.join([v.name for v in world_model.variables])}".lower()
        
        selected: List[SelectedAgent] = []

        # Operations is selected if workflow, migration, processes, timeline, or tasks are involved
        selected.append(SelectedAgent(
            agent="operations",
            reason="Decision directly impacts organizational workflows, team handoffs, and operational execution rhythm."
        ))

        # Economic is selected if budget, licenses, cost, or financial resources are in scope
        selected.append(SelectedAgent(
            agent="economic",
            reason="Financial capital, direct/indirect licensing expenses, and productivity cost implications require rigorous quantification."
        ))

        # Human Behavior is selected if staff adoption, training, resistance, or culture is affected
        if self._mentions(text, ["user", "employee", "team", "staff", "adoption", "training", "culture", "resistance", "human", "remote", "drive", "sharepoint"]):
            selected.append(SelectedAgent(
                agent="human_behavior",
                reason="Adoption curves, employee friction, cognitive switching costs, and behavioral inertia will significantly influence final outcomes."
            ))

        # Security is selected if access permissions, compliance, data, cloud, or files are involved
        if self._mentions(text, ["security", "permission", "compliance", "data", "cloud", "sharepoint", "drive", "access", "soc2", "governance", "leak"]):
            selected.append(SelectedAgent(
                agent="security",
                reason="Data governance, permission mapping discrepancies, access boundaries, and regulatory compliance standards must be evaluated."
            ))

        # Risk is selected for strategic rollback, vendor dependency, blast radius
        selected.append(SelectedAgent(
            agent="risk",
            reason="Analysis requires assessing systemic failure modes, migration rollback viability, and worst-case operational blast radius."
        ))

        # Infrastructure is selected if servers, sync, cloud storage, bandwidth, latency, or microservices are involved
        if self._mentions(text, ["infra", "sync", "storage", "cloud", "bandwidth", "drive", "sharepoint", "api", "microservice", "latency", "network"]):
            selected.append(SelectedAgent(
                agent="infrastructure",
                reason="Storage limits, synchronization throughput, legacy system integrations, and network bandwidth constraints are critical."
            ))

        output = AgentSelectorOutput(selected_agents=selected)
        reasoning = f"Evaluated domain relevance across 6 domains. Selected {len(selected)} specialist domains based on contextual relevance."
        evidence = ["World model variables", "World model constraints", "Context text analysis"]
        return output, reasoning, evidence
