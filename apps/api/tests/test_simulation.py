import pytest
from apps.api.simulation.engine import SimulationEngine
from apps.api.schemas.decision import WorldModelSchema, ScenarioSchema, VariableModel

def create_sample_world_and_scenario():
    wm = WorldModelSchema(
        decision="Test Decision",
        objective="Test Objective",
        variables=[
            VariableModel(name="user_adoption_rate", display_name="User Adoption Rate (%)", base_val=75.0, min_val=40.0, max_val=95.0, unit="%", description="Adoption pct"),
            VariableModel(name="productivity_dip_pct", display_name="Productivity Dip (%)", base_val=18.0, min_val=5.0, max_val=45.0, unit="%", description="Prod dip")
        ]
    )
    sc = ScenarioSchema(
        scenario_type="expected",
        title="Expected Pathway",
        narrative="Standard progression",
        assumptions=["Standard adoption"],
        triggers=["Kickoff"],
        expected_effects=["Adoption stabilization"],
        dependencies=[],
        risks=[],
        uncertainties=[],
        confidence=0.85,
        heuristic_score=55.0,
        supporting_reasoning="Median projections"
    )
    return wm, sc

def test_simulation_determinism():
    engine = SimulationEngine()
    wm, sc = create_sample_world_and_scenario()

    # Run twice with same seed
    run1 = engine.run_scenario_simulation(sc, wm, iterations=500, seed=12345)
    run2 = engine.run_scenario_simulation(sc, wm, iterations=500, seed=12345)

    assert run1.outcomes["cumulative_cost_usd"].mean == run2.outcomes["cumulative_cost_usd"].mean
    assert run1.outcomes["user_adoption_pct"].p90 == run2.outcomes["user_adoption_pct"].p90
    assert run1.risk_score == run2.risk_score
    assert len(run1.timeline_milestones) == 4

def test_simulation_scenario_divergence():
    engine = SimulationEngine()
    wm, sc = create_sample_world_and_scenario()

    sc_adverse = ScenarioSchema(
        scenario_type="adverse",
        title="Adverse Pathway",
        narrative="High friction",
        assumptions=[],
        triggers=[],
        expected_effects=[],
        dependencies=[],
        risks=[],
        uncertainties=[],
        confidence=0.75,
        heuristic_score=20.0,
        supporting_reasoning="Adverse stress test"
    )

    run_expected = engine.run_scenario_simulation(sc, wm, iterations=300, seed=42)
    run_adverse = engine.run_scenario_simulation(sc_adverse, wm, iterations=300, seed=42)

    # Adverse risk and costs must strictly exceed expected outcomes
    assert run_adverse.risk_score > run_expected.risk_score
    assert run_adverse.outcomes["cumulative_cost_usd"].mean > run_expected.outcomes["cumulative_cost_usd"].mean
    assert run_adverse.outcomes["user_adoption_pct"].mean < run_expected.outcomes["user_adoption_pct"].mean
