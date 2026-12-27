import asyncio

import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy import func, select

from apps.api.agents.agent_selector import AgentSelector
from apps.api.agents.world_builder import WorldBuilderAgent
from apps.api.core.database import AsyncSessionLocal
from apps.api.main import app
from apps.api.models.decision import AgentRun, SimulationRun
from apps.api.orchestration.pipeline import orchestrator
from apps.api.schemas.decision import ScenarioSchema, VariableModel, WorldModelSchema
from apps.api.sensitivity.analyzer import SensitivityAnalyzer
from apps.api.trajectory.store import trajectory_store
from evaluation.runner import EvaluationRunner

PAYLOAD = {
    "title": "Hybrid Work Policy",
    "description": "Should we adopt a hybrid work policy?",
    "objective": "Reduce attrition",
    "context": "Staff are unhappy about the current plan.",
}

def client():
    return AsyncClient(transport=ASGITransport(app=app), base_url="http://test")

async def create(c):
    res = await c.post("/api/decisions", json=PAYLOAD)
    assert res.status_code == 200
    return res.json()["id"]

async def count(model, decision_id):
    async with AsyncSessionLocal() as db:
        return await db.scalar(select(func.count()).select_from(model).where(model.decision_id == decision_id))

async def test_resimulation_replaces_previous_analysis():
    async with client() as c:
        dec_id = await create(c)
        await c.post(f"/api/decisions/{dec_id}/simulate?seed=1")
        second = (await c.post(f"/api/decisions/{dec_id}/simulate?seed=2")).json()

        trajectory = (await c.get(f"/api/decisions/{dec_id}/trajectory")).json()
        assert [t["id"] for t in trajectory] == [t["id"] for t in second["trajectories"]]
        report = (await c.get(f"/api/decisions/{dec_id}/report")).json()
        assert report == second["report"]
        assert report["adversarial_review"]["challenges"]

    assert await count(SimulationRun, dec_id) == 3
    async with AsyncSessionLocal() as db:
        seeds = await db.scalars(select(SimulationRun.seed).where(SimulationRun.decision_id == dec_id))
        assert set(seeds) == {2}

async def test_concurrent_simulations_leave_one_analysis():
    async with client() as c:
        dec_id = await create(c)
        results = await asyncio.gather(*(c.post(f"/api/decisions/{dec_id}/simulate?seed={s}") for s in range(4)))
    assert [r.status_code for r in results] == [200] * 4
    assert await count(SimulationRun, dec_id) == 3

async def test_persistence_failure_is_raised_and_rolled_back(monkeypatch):
    async def fail(*args):
        raise RuntimeError("disk full")

    async with client() as c:
        dec_id = await create(c)
        monkeypatch.setattr(trajectory_store, "persist_to_db", fail)
        with pytest.raises(RuntimeError):
            await c.post(f"/api/decisions/{dec_id}/simulate")
        assert (await c.get(f"/api/decisions/{dec_id}")).json()["status"] == "pending"
    assert await count(AgentRun, dec_id) == 0
    assert await count(SimulationRun, dec_id) == 0

async def test_report_requires_simulation():
    async with client() as c:
        dec_id = await create(c)
        assert (await c.get(f"/api/decisions/{dec_id}/report")).status_code == 400
        assert (await c.get("/api/decisions/missing/report")).status_code == 404

async def test_cors_does_not_allow_credentials_from_any_origin():
    async with client() as c:
        res = await c.get("/health", headers={"Origin": "https://evil.example"})
    assert "access-control-allow-credentials" not in res.headers

async def test_world_builder_parses_context_and_objective():
    wm, _ = await WorldBuilderAgent().execute(
        decision_id="d", title="Title", description="Policy change", constraints=[], budget=0,
        context="We purchase tooling at $1.5M per phase. Our office currently has two floors.",
        objective="Reduce attrition",
    )
    assert wm.objective == "Reduce attrition"
    assert "Budget ceiling is explicitly set to $0.00" in wm.facts
    assert "Grounded Context: Our office currently has two floors" in wm.facts
    # "purchase" and "phase" contain "has" but are not grounding phrases
    assert "We purchase tooling at $1.5M per phase" in [a.text for a in wm.assumptions]

def test_agent_selector_matches_whole_word_prefixes():
    wm = WorldModelSchema(decision="Rapid capital therapist hiring", objective="Growth")
    output, _, _ = AgentSelector()._deterministic_fallback(wm)
    assert "infrastructure" not in [a.agent for a in output.selected_agents]
    assert AgentSelector._mentions("user_adoption_rate", ["adoption"])

def test_sanitizer_redacts_secrets_but_keeps_prose():
    clean = {"note": "A risk-averse, desk-based plan; Bearer of bad news", "author": "Sam"}
    assert trajectory_store.sanitize_data(clean) == clean
    key = "sk-" + "a1B2" * 8
    dirty = trajectory_store.sanitize_data({"openai_api_key": "x", "log": f"used {key} and Bearer {'z9' * 12}"})
    assert dirty == {
        "openai_api_key": "[REDACTED_SECRET]",
        "log": "used [REDACTED_SECRET] and [REDACTED_SECRET]",
    }

@pytest.mark.parametrize("name,higher_is_better", [
    ("adoption_friction_index", False),
    ("operational_cost_variance", False),
    ("direct_licensing_savings", True),
    ("user_adoption_rate", True),
])
def test_sensitivity_direction(name, higher_is_better):
    wm = WorldModelSchema(decision="d", objective="o", variables=[
        VariableModel(name=name, display_name=name, base_val=25, min_val=10, max_val=60, unit="", description="")
    ])
    sc = ScenarioSchema(
        scenario_type="expected", title="", narrative="", assumptions=[], triggers=[], expected_effects=[],
        dependencies=[], risks=[], uncertainties=[], confidence=0.8, heuristic_score=50, supporting_reasoning=""
    )
    item = SensitivityAnalyzer().analyze(wm, sc).results[0]
    assert (item.high_outcome_change > 0) is higher_is_better
    assert (item.low_outcome_change < 0) is higher_is_better

def test_evaluation_cases_load_from_any_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert len(EvaluationRunner().load_cases()) == 12
    assert list(tmp_path.iterdir()) == []
