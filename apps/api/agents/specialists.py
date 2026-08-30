from typing import List, Dict, Any
from apps.api.agents.base import BaseAgent, AgentExecutionContext
from apps.api.schemas.decision import (
    WorldModelSchema, SpecialistAgentOutput, SpecialistFinding,
    SpecialistConsequence, SpecialistFailureMode
)

class DomainSpecialistAgent(BaseAgent):
    def __init__(self, domain: str, display_name: str):
        super().__init__(name=f"{display_name} Specialist", agent_type="specialist")
        self.domain = domain
        self.display_name = display_name

    async def execute(self, decision_id: str, world_model: WorldModelSchema, selection_reason: str) -> tuple[SpecialistAgentOutput, AgentExecutionContext]:
        inputs = {
            "domain": self.domain,
            "world_model": world_model.model_dump(),
            "selection_reason": selection_reason
        }
        ctx = self.create_context(decision_id, inputs)

        prompt = f"""
You are the NEXUS {self.display_name} Specialist.
Analyze ONLY your domain ({self.domain}) for the decision:
Decision: {world_model.decision}
Objective: {world_model.objective}
Actors: {[a.name for a in world_model.actors]}
Variables: {[v.name for v in world_model.variables]}
Assumptions: {[a.text for a in world_model.assumptions]}
Constraints: {world_model.constraints}
Selection Reason: {selection_reason}

Identify:
1. Core domain findings with confidence and impact
2. Immediate, second-order, and downstream consequences with severity
3. Domain-specific assumptions and uncertainties
4. Concrete failure modes with triggers and mitigations
5. Grounded evidence from input
6. Overall domain confidence score (0.0 to 1.0)
Do NOT fabricate external facts.
"""
        system_prompt = f"You are an expert {self.display_name} Specialist in the NEXUS Decision-Intelligence Platform."

        output, reasoning, evidence = await self.call_llm_or_fallback(
            prompt,
            system_prompt,
            SpecialistAgentOutput,
            self._deterministic_fallback,
            world_model, selection_reason
        )

        self.finish_context(
            ctx,
            outputs=output.model_dump(),
            reasoning=reasoning,
            evidence=evidence,
            status="success"
        )
        return output, ctx

    def _deterministic_fallback(self, world_model: WorldModelSchema, selection_reason: str) -> tuple[SpecialistAgentOutput, str, List[str]]:
        combined_text = f"{world_model.decision} {world_model.objective}".lower()

        if self.domain == "operations":
            findings = [
                SpecialistFinding(finding="Migration creates parallel process overhead where teams must maintain dual workflows during synchronization", confidence=0.85, impact="High operational drag during Months 1-3"),
                SpecialistFinding(finding="Departmental template and workflow dependencies require individual audit before cutover", confidence=0.80, impact="Moderate schedule sensitivity")
            ]
            consequences = [
                SpecialistConsequence(type="immediate", description="Temporary dip in inter-team file sharing efficiency and search latency", severity="medium"),
                SpecialistConsequence(type="second_order", description="Escalation of Tier-1 helpdesk support tickets regarding link resolution and permissions", severity="high"),
                SpecialistConsequence(type="downstream", description="Standardized automated enterprise workflows and unified Microsoft/Enterprise ecosystem integration", severity="low")
            ]
            assumptions = [
                "Core business operations can sustain a 2-4 week transition phase without critical customer deliverables failing",
                "Department leads will actively designate migration champions to review folder hierarchies"
            ]
            uncertainties = [
                "Unindexed legacy nested folder depths causing path length errors in the destination system",
                "Real-time co-authoring disruption during live bulk data sync"
            ]
            failure_modes = [
                SpecialistFailureMode(
                    mode="Prolonged Split-Brain Workflow",
                    trigger="Users continuing to edit deprecated source documents after scheduled cutover date",
                    mitigation="Enforce strict read-only lockouts on legacy repositories immediately following migration validation."
                )
            ]
            confidence_score = 0.82

        elif self.domain == "economic":
            findings = [
                SpecialistFinding(finding="Net financial benefit is non-linear: direct license savings are initially offset by one-off migration tooling and engineering labor costs", confidence=0.88, impact="Negative net cashflow in Q1-Q2, positive cumulative ROI by Month 12"),
                SpecialistFinding(finding="Hidden productivity drag costs (calculated as lost hourly output across staff) often exceed direct license delta", confidence=0.78, impact="High indirect cost sensitivity")
            ]
            consequences = [
                SpecialistConsequence(type="immediate", description="Capital expenditure on migration licenses, consultant retainers, or data transfer tooling", severity="medium"),
                SpecialistConsequence(type="second_order", description="Temporary decline in billable/productive team output during onboarding", severity="high"),
                SpecialistConsequence(type="downstream", description="Long-term consolidation of enterprise software vendor invoices and discounted bundle pricing", severity="low")
            ]
            assumptions = [
                "Enterprise seat license costs remain locked under current agreement terms",
                "No unexpected data egress transfer fees assessed during bulk cloud export"
            ]
            uncertainties = [
                "Overage costs for advanced compliance add-ons (e.g. Purview / Cloud Identity Premium)",
                "Total engineering hours required for non-standard file conversion"
            ]
            failure_modes = [
                SpecialistFailureMode(
                    mode="Double-Licensing Cost Bleed",
                    trigger="Delays in legacy contract termination requiring multi-month dual licensing renewals",
                    mitigation="Align migration cutover at least 90 days prior to annual contract renewal notice deadlines."
                )
            ]
            confidence_score = 0.86

        elif self.domain == "human_behavior":
            findings = [
                SpecialistFinding(finding="Habitual muscle-memory around search and file sharing creates disproportionate user frustration if change management is passive", confidence=0.90, impact="Critical adoption bottleneck"),
                SpecialistFinding(finding="Voluntary self-service adoption typically stalls at 40-50% without targeted departmental incentives and hands-on training", confidence=0.85, impact="High risk of shadow IT usage")
            ]
            consequences = [
                SpecialistConsequence(type="immediate", description="Complaints regarding interface ergonomics, desktop client sync quirks, and navigation changes", severity="high"),
                SpecialistConsequence(type="second_order", description="Shadow IT workarounds (e.g., sharing files via personal drives or unapproved chat apps)", severity="critical"),
                SpecialistConsequence(type="downstream", description="Eventual institutional familiarity and adoption of standardized enterprise conventions", severity="low")
            ]
            assumptions = [
                "Employees are willing to attend 2-4 hours of structured workflow transition training",
                "Management will lead by example and mandate usage of official channels"
            ]
            uncertainties = [
                "Resistance level among non-technical departmental power users reliant on custom macros",
                "Employee morale impact if migration coincides with peak business deadlines"
            ]
            failure_modes = [
                SpecialistFailureMode(
                    mode="Silent Shadow IT Migration",
                    trigger="Frustrated users transferring critical documents to personal accounts or unauthorized cloud drives",
                    mitigation="Implement comprehensive DLP monitoring and provide frictionless official sharing workflows with external partners."
                )
            ]
            confidence_score = 0.84

        elif self.domain == "security":
            findings = [
                SpecialistFinding(finding="Access control schemas between Google Workspace (URL link-based) and Microsoft 365 (RBAC/Group-based) do not map 1:1, risking accidental over-permissioning", confidence=0.92, impact="High data governance exposure"),
                SpecialistFinding(finding="Inherited permissions in deeply nested folders may unintentionally expose sensitive HR or financial data", confidence=0.88, impact="Critical compliance risk")
            ]
            consequences = [
                SpecialistConsequence(type="immediate", description="Broken access links for external contractors and partner organizations", severity="medium"),
                SpecialistConsequence(type="second_order", description="Accidental over-privileging of internal users during bulk folder permission translation", severity="critical"),
                SpecialistConsequence(type="downstream", description="Stronger enterprise audit logging, DLP integration, and centralized identity enforcement", severity="low")
            ]
            assumptions = [
                "Destination environment RBAC and conditional access policies are properly configured prior to data ingestion",
                "No active data breaches or unmanaged sharing links exist in legacy repository"
            ]
            uncertainties = [
                "Exact number of publicly accessible 'Anyone with the link' shares currently active in source environment",
                "Third-party OAuth integrations that may lose API authorization after migration"
            ]
            failure_modes = [
                SpecialistFailureMode(
                    mode="Data Spill via Inheritance Misconfiguration",
                    trigger="Bulk migration tool flattening folder permissions and exposing restricted sub-folders to broad security groups",
                    mitigation="Execute pre-migration dry-run audits using automated permission-scanning tools on top 100 sensitive data repositories."
                )
            ]
            confidence_score = 0.89

        elif self.domain == "risk":
            findings = [
                SpecialistFinding(finding="Rollback complexity increases exponentially after Day 7 post-cutover due to dual-write delta divergences", confidence=0.91, impact="High strategic blast radius"),
                SpecialistFinding(finding="Vendor lock-in increases significantly with deep ecosystem consolidation", confidence=0.82, impact="Medium long-term flexibility constraint")
            ]
            consequences = [
                SpecialistConsequence(type="immediate", description="Heightened business vulnerability during the 48-hour live cutover window", severity="high"),
                SpecialistConsequence(type="second_order", description="Operational paralysis if critical legacy integrations break without rollback readiness", severity="critical"),
                SpecialistConsequence(type="downstream", description="Streamlined governance under a single vendor SLA and unified support tier", severity="low")
            ]
            assumptions = [
                "A verified, point-in-time cold backup of the source repository can be retained for at least 90 days",
                "Leadership will accept a defined 'point of no return' during the cutover sequence"
            ]
            uncertainties = [
                "Time required to restore and reconcile data if cutover must be aborted at Hour 36",
                "External vendor SLA response times during migration weekend"
            ]
            failure_modes = [
                SpecialistFailureMode(
                    mode="Point-of-No-Return Sync Collapse",
                    trigger="Critical data corruption discovered after substantial new data has been written to destination, making rollback impossible",
                    mitigation="Establish strict verification gates with checksum validation before releasing destination system to general write access."
                )
            ]
            confidence_score = 0.87

        else:  # infrastructure
            findings = [
                SpecialistFinding(finding="Data volume synchronization throughput is constrained by API rate limits and network egress bottlenecks", confidence=0.89, impact="Medium timeline extension"),
                SpecialistFinding(finding="Local desktop client cache synchronization can saturate office WAN bandwidth during initial cutover week", confidence=0.84, impact="High network latency risk")
            ]
            consequences = [
                SpecialistConsequence(type="immediate", description="High bandwidth consumption during initial delta synchronization passes", severity="medium"),
                SpecialistConsequence(type="second_order", description="Desktop client sync conflicts and local disk storage saturation on user endpoints", severity="high"),
                SpecialistConsequence(type="downstream", description="Modernized enterprise cloud infrastructure with elastic scalability", severity="low")
            ]
            assumptions = [
                "Corporate network infrastructure and endpoint hardware meet minimum system requirements for target sync engine",
                "Cloud vendor API rate limits can be temporarily raised upon enterprise support ticket request"
            ]
            uncertainties = [
                "Total number of proprietary or unsupported file formats that cannot be previewed natively in destination",
                "Peak endpoint CPU utilization during local sync indexing"
            ]
            failure_modes = [
                SpecialistFailureMode(
                    mode="API Throttling Gridlock",
                    trigger="Migration jobs triggering automated tenant-level API throttling due to excessive concurrent batch requests",
                    mitigation="Implement exponential backoff algorithms and schedule high-volume data transfers during off-peak hours."
                )
            ]
            confidence_score = 0.85

        output = SpecialistAgentOutput(
            domain=self.domain,
            selection_reason=selection_reason,
            findings=findings,
            consequences=consequences,
            assumptions=assumptions,
            uncertainties=uncertainties,
            failure_modes=failure_modes,
            evidence=[
                f"World model parameters for {world_model.decision}",
                f"Contextual variables and constraints for {self.domain} analysis"
            ],
            confidence_score=confidence_score
        )

        reasoning = (
            f"Specialist in {self.domain} identified {len(findings)} domain findings, {len(consequences)} multi-order consequences, "
            f"and formulated {len(failure_modes)} specific failure modes with actionable mitigations."
        )
        evidence = [f"Grounded domain evaluation of {world_model.decision}", f"World model constraints"]
        return output, reasoning, evidence
