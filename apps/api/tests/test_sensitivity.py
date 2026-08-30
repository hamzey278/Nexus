import pytest
from apps.api.sensitivity.analyzer import SensitivityAnalyzer
from apps.api.schemas.decision import WorldModelSchema, ScenarioSchema, VariableModel

def test_sensitivity_ranking():
    analyzer = SensitivityAnalyzer()
    wm = WorldModelSchema(
        decision="Test Decision",
        objective="Test Objective",
        variables=[
            VariableModel(name="user_adoption_rate", display_name="User Adoption Rate (%)", base_val=75.0, min_val=40.0, max_val=95.0, unit="%", description="Adoption rate"),
            VariableModel(name="training_hours_per_employee", display_name="Training Hours per Employee", base_val=4.0, min_val=1.0, max_val=12.0, unit="hours", description="Training hours"),
            VariableModel(name="migration_delay_months", display_name="Migration Delay Months", base_val=1.5, min_val=0.0, max_val=6.0, unit="months", description="Delay months")
        ]
    )
    sc = ScenarioSchema(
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

    output = analyzer.analyze(wm, sc, seed=42)

    assert len(output.results) == 3
    # Check ranking structure (ranks must be sequential 1, 2, 3)
    assert output.results[0].rank == 1
    assert output.results[1].rank == 2
    assert output.results[2].rank == 3
    # Influence scores must be normalized between 0.0 and 1.0
    for item in output.results:
        assert 0.0 <= item.influence_score <= 1.0
        assert item.explanation != ""
