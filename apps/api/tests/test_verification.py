import pytest
from apps.api.agents.verification_agent import VerificationAgent
from apps.api.schemas.decision import (
    WorldModelSchema, SpecialistAgentOutput, ScenarioSchema,
    AdversarialAgentOutput, AdversarialChallenge, SpecialistFinding,
    SpecialistConsequence, SpecialistFailureMode
)

@pytest.mark.asyncio
async def test_verification_agent_audit():
    agent = VerificationAgent()
    wm = WorldModelSchema(
        decision="Migrate to SharePoint",
        objective="Consolidate licensing",
        facts=["Fact 1: Current cost is $420k", "Fact 2: Timeline is 6 months"]
    )
    specs = [
        SpecialistAgentOutput(
            domain="operations",
            selection_reason="Workflow changes",
            findings=[SpecialistFinding(finding="Migration overhead exists", confidence=0.85, impact="High")],
            consequences=[SpecialistConsequence(type="immediate", description="Dip in sharing speed", severity="medium")],
            assumptions=["Change management is smooth"],
            uncertainties=[],
            failure_modes=[SpecialistFailureMode(mode="Split brain", trigger="Editing old files", mitigation="Lock old repo")],
            evidence=["World model"],
            confidence_score=0.85
        ),
        SpecialistAgentOutput(
            domain="economic",
            selection_reason="Cost optimization",
            findings=[SpecialistFinding(finding="License savings expected", confidence=0.88, impact="High")],
            consequences=[SpecialistConsequence(type="immediate", description="License delta", severity="low")],
            assumptions=["No vendor penalty"],
            uncertainties=[],
            failure_modes=[SpecialistFailureMode(mode="Double licensing", trigger="Late cancellation", mitigation="Align notice")],
            evidence=["World model"],
            confidence_score=0.88
        ),
        SpecialistAgentOutput(
            domain="security",
            selection_reason="Permissions",
            findings=[SpecialistFinding(finding="Permission discrepancies", confidence=0.90, impact="High")],
            consequences=[SpecialistConsequence(type="immediate", description="Link broken", severity="medium")],
            assumptions=["RBAC is ready"],
            uncertainties=[],
            failure_modes=[SpecialistFailureMode(mode="Data spill", trigger="Inheritance mismatch", mitigation="Audit permissions")],
            evidence=["World model"],
            confidence_score=0.90
        )
    ]
    scenarios = [
        ScenarioSchema(
            scenario_type="expected",
            title="Expected",
            narrative="Expected",
            assumptions=[],
            triggers=[],
            expected_effects=[],
            dependencies=[],
            risks=[],
            uncertainties=[],
            confidence=0.85,
            heuristic_score=55.0,
            supporting_reasoning="Expected"
        )
    ]
    adv = AdversarialAgentOutput(
        challenges=[
            AdversarialChallenge(
                target_assumption_or_consensus="Assumption A-01",
                challenge="Link breaking risk",
                severity="high",
                evidence_or_counterexample="Historical data",
                recommended_revision="Pre-scan links"
            )
        ],
        missing_factors=["Third-party integrations"],
        counterarguments=["Productivity loss"],
        severity="high",
        recommended_revisions=["Phased rollout"]
    )

    output, ctx = await agent.execute("test_dec_1", wm, specs, scenarios, adv, iteration=1)

    assert output.confidence > 0.8
    assert len(output.issues) > 0
    assert len(output.contradictions) > 0
    assert len(output.unsupported_claims) > 0
    assert ctx.status == "success"
