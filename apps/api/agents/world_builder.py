import re
from typing import Dict, Any, List
from apps.api.agents.base import BaseAgent, AgentExecutionContext
from apps.api.schemas.decision import (
    WorldModelSchema, ActorModel, ResourceModel, VariableModel,
    DependencyModel, AssumptionModel, UncertaintyModel
)

class WorldBuilderAgent(BaseAgent):
    def __init__(self):
        super().__init__(name="World Builder", agent_type="world_builder")

    async def execute(self, decision_id: str, title: str, description: str, context: str, constraints: List[str], budget: float = None, timeline: int = None, objective: str = None) -> tuple[WorldModelSchema, AgentExecutionContext]:
        inputs = {
            "title": title,
            "description": description,
            "context": context,
            "constraints": constraints,
            "budget": budget,
            "timeline": timeline,
            "objective": objective
        }
        ctx = self.create_context(decision_id, inputs)

        prompt = f"""
Analyze this organizational decision and extract a strict structured world model.
Title: {title}
Description: {description}
Objective: {objective}
Context: {context}
Constraints: {constraints}
Budget: {budget}
Timeline (months): {timeline}

CRITICAL RULES:
1. Distinguish strictly between FACT (stated directly in input), ASSUMPTION (inferred or unverified belief), and UNKNOWN (missing information).
2. Never invent user facts.
3. Identify actors, resources, variables with numerical ranges and units, causal dependencies, assumptions with confidence scores, and uncertainties.
"""
        system_prompt = "You are the NEXUS World Builder. You parse unstructured organizational decisions into rigorous, structured world models."

        world_model, reasoning, evidence = await self.call_llm_or_fallback(
            prompt,
            system_prompt,
            WorldModelSchema,
            self._deterministic_fallback,
            title, description, context, constraints, budget, timeline, objective
        )

        self.finish_context(
            ctx,
            outputs=world_model.model_dump(),
            reasoning=reasoning,
            evidence=evidence,
            status="success"
        )
        return world_model, ctx

    def _deterministic_fallback(self, title: str, description: str, context: str, constraints: List[str], budget: float = None, timeline: int = None, objective: str = None) -> tuple[WorldModelSchema, str, List[str]]:
        combined_text = f"{title} {description} {context}".lower()

        # Extract explicit facts vs assumptions vs unknowns
        facts = []
        assumptions = []
        unknowns = []

        if budget is not None:
            facts.append(f"Budget ceiling is explicitly set to ${budget:,.2f}")
        else:
            unknowns.append("Total financial budget limit is unspecified")

        if timeline:
            facts.append(f"Target execution timeline is constrained to {timeline} months")
        else:
            unknowns.append("Firm implementation deadline is unspecified")

        for c in constraints:
            if c.strip():
                facts.append(f"Hard constraint: {c.strip()}")

        # Domain-specific entity extraction heuristics
        actors = []
        resources = []
        variables = []
        dependencies = []
        uncertainties = []
        external_factors = []

        # SharePoint / Google Drive / Migration patterns
        if "sharepoint" in combined_text or "google drive" in combined_text or "migration" in combined_text or "cloud" in combined_text:
            actors = [
                ActorModel(name="Executive Leadership & IT Steering", role="Decision Owner", incentive="Cost optimization & enterprise compliance"),
                ActorModel(name="Knowledge Workers & End Users", role="Daily System Users", incentive="Minimal workflow friction, fast search, seamless file sync"),
                ActorModel(name="IT Infrastructure & Security Team", role="Implementation Team", incentive="Centralized permissions, DLP compliance, low ticket volume"),
                ActorModel(name="External Collaborators / Partners", role="External Stakeholders", incentive="Frictionless document sharing without permission lockouts")
            ]
            resources = [
                ResourceModel(name="Existing Document Repositories", type="Data Asset", amount="10-50 TB", constraint="Active read/write during migration"),
                ResourceModel(name="Enterprise Software Licenses", type="Financial", amount=f"${budget:,.0f}" if budget is not None else "O365 / Google Workspace Bundles"),
                ResourceModel(name="IT Engineering Capacity", type="Human Resource", amount="2-4 Dedicated Engineers", constraint="Shared with ongoing operations")
            ]
            variables = [
                VariableModel(name="user_adoption_rate", display_name="User Adoption Rate (%)", base_val=75.0, min_val=40.0, max_val=95.0, unit="%", is_stochastic=True, description="Percentage of staff actively working in target platform by Month 6"),
                VariableModel(name="productivity_dip_pct", display_name="Initial Productivity Dip (%)", base_val=18.0, min_val=5.0, max_val=45.0, unit="%", is_stochastic=True, description="Temporary decrease in collaborative output during transition"),
                VariableModel(name="direct_licensing_savings", display_name="Net Annual License Savings ($)", base_val=45000.0, min_val=10000.0, max_val=90000.0, unit="USD", is_stochastic=True, description="Difference in annual seat licensing between platforms"),
                VariableModel(name="migration_delay_months", display_name="Migration Schedule Variance (Months)", base_val=1.5, min_val=0.0, max_val=6.0, unit="months", is_stochastic=True, description="Potential schedule slippage due to permission mapping and metadata sync"),
                VariableModel(name="training_hours_per_employee", display_name="Training Hours per Employee", base_val=4.0, min_val=1.0, max_val=12.0, unit="hours", is_stochastic=False, description="Mandatory and self-paced onboarding time required per user")
            ]
            dependencies = [
                DependencyModel(source="training_hours_per_employee", target="user_adoption_rate", relation="Positive correlation: More training reduces friction and speeds up adoption"),
                DependencyModel(source="migration_delay_months", target="productivity_dip_pct", relation="Prolonged dual-platform coexistence inflates user context-switching overhead"),
                DependencyModel(source="user_adoption_rate", target="direct_licensing_savings", relation="Full license decommissioning depends on reaching >90% adoption threshold")
            ]
            assumptions = [
                AssumptionModel(id="A-01", text="Existing Google Docs / Drive links and macros can be mapped to SharePoint without complete manual refactoring", confidence=0.65, source="IT initial assessment"),
                AssumptionModel(id="A-02", text="Users will adapt to OneDrive sync client and SharePoint permission model within 30 days of cutover", confidence=0.55, source="Departmental surveys"),
                AssumptionModel(id="A-03", text="No critical proprietary business processes depend on custom Google Apps Script extensions", confidence=0.50, source="Preliminary audit")
            ]
            uncertainties = [
                UncertaintyModel(id="U-01", text="Permission mismatch between Google Drive open sharing links and Microsoft 365 role-based access control (RBAC)", impact="High security and operational impact"),
                UncertaintyModel(id="U-02", text="External vendor file-sharing friction during transitional dual-platform state", impact="Medium business continuity impact")
            ]
            external_factors = [
                "Microsoft 365 licensing pricing changes or bundle restructuring",
                "Operating system updates affecting local sync client stability"
            ]
            facts.append("Organizational decision involves document collaboration and storage architecture")
        
        # General / default case entity extraction
        else:
            actors = [
                ActorModel(name="Executive Sponsors & Leadership", role="Decision Approvers", incentive="Organizational performance and strategic alignment"),
                ActorModel(name="Operational Teams & Staff", role="Execution & Day-to-Day Users", incentive="Workflow stability and clarity"),
                ActorModel(name="Finance & Compliance Officers", role="Governance Overseers", incentive="Fiscal discipline, regulatory adherence, and risk mitigation")
            ]
            resources = [
                ResourceModel(name="Budgetary Allocation", type="Financial", amount=f"${budget:,.0f}" if budget is not None else "Operational Budget", constraint="Quarterly allocation"),
                ResourceModel(name="Operational Bandwidth", type="Labor", amount="Staff Hours", constraint="Competing project priorities")
            ]
            variables = [
                VariableModel(name="execution_velocity", display_name="Execution Velocity (%)", base_val=80.0, min_val=40.0, max_val=100.0, unit="%", is_stochastic=True, description="Pace of organizational rollout against milestone targets"),
                VariableModel(name="operational_cost_variance", display_name="Cost Variance (%)", base_val=10.0, min_val=-5.0, max_val=35.0, unit="%", is_stochastic=True, description="Budget deviation under real execution friction"),
                VariableModel(name="adoption_friction_index", display_name="Adoption Friction Index", base_val=25.0, min_val=10.0, max_val=60.0, unit="pts", is_stochastic=True, description="Resistance or learning curve encountered across teams")
            ]
            dependencies = [
                DependencyModel(source="adoption_friction_index", target="execution_velocity", relation="Higher friction slows overall execution velocity"),
                DependencyModel(source="execution_velocity", target="operational_cost_variance", relation="Delays increase overhead burn rate")
            ]
            assumptions = [
                AssumptionModel(id="A-01", text="Current team bandwidth can accommodate rollout without halting baseline business operations", confidence=0.70, source="Management estimation"),
                AssumptionModel(id="A-02", text="Stakeholders will maintain alignment across quarterly transition milestones", confidence=0.60, source="Internal roadmap")
            ]
            uncertainties = [
                UncertaintyModel(id="U-01", text="Unanticipated edge cases during cross-functional execution", impact="Medium schedule variance"),
                UncertaintyModel(id="U-02", text="Second-order operational dependencies not captured in initial scoping", impact="High resource overhead")
            ]
            external_factors = [
                "Market conditions and vendor pricing volatility",
                "Shifts in organizational priorities"
            ]

        # Extract sentences from context as grounded facts or assumptions
        context_sentences = [s.strip().rstrip('.') for s in re.split(r'(?<=[.!?])\s+|\n+', context) if len(s.strip()) > 15]
        for s in context_sentences[:5]:
            if re.search(r"\b(?:currently|has|we have|our team|is using|budget is|timeline is)\b", s.lower()):
                facts.append(f"Grounded Context: {s}")
            else:
                assumptions.append(AssumptionModel(id=f"A-CTX-{len(assumptions)+1}", text=s, confidence=0.60, source="User contextual statement"))

        world_model = WorldModelSchema(
            decision=description,
            objective=objective or title,
            actors=actors,
            resources=resources,
            constraints=constraints or ["Standard organizational governance limits"],
            variables=variables,
            dependencies=dependencies,
            assumptions=assumptions,
            uncertainties=uncertainties,
            facts=facts,
            unknowns=unknowns,
            external_factors=external_factors
        )

        reasoning = (
            f"Extracted {len(actors)} key actor roles, {len(variables)} causal variables with min/max bounds, "
            f"{len(dependencies)} dependency vectors, and separated {len(facts)} grounded facts from {len(assumptions)} assumptions."
        )
        evidence = ["User decision input", "Provided constraints", "Context statements"]
        return world_model, reasoning, evidence
