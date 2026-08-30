import pytest
from apps.api.agents.world_builder import WorldBuilderAgent

@pytest.mark.asyncio
async def test_world_builder_extraction():
    agent = WorldBuilderAgent()
    title = "Migrate from Google Drive to SharePoint"
    desc = "Should we migrate all employees from Google Drive to SharePoint?"
    context = "We currently spend $420k/year on Google licenses. We already have M365 E5. 1,200 Google Apps Scripts exist. Renewal in 6 months."
    constraints = ["Must remain HIPAA compliant", "Zero unscheduled daytime outages"]
    budget = 150000.0
    timeline = 6

    world_model, ctx = await agent.execute(
        decision_id="test_dec_1",
        title=title,
        description=desc,
        context=context,
        constraints=constraints,
        budget=budget,
        timeline=timeline
    )

    assert world_model.decision == desc
    assert len(world_model.actors) >= 3
    assert len(world_model.variables) >= 3
    assert len(world_model.assumptions) >= 2
    assert len(world_model.facts) >= 2
    assert ctx.status == "success"
    assert ctx.execution_time_ms >= 0
