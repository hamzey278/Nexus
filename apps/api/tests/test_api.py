import pytest
from httpx import AsyncClient, ASGITransport
from apps.api.main import app

@pytest.mark.asyncio
async def test_health_and_root_endpoints():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        res = await client.get("/health")
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "healthy"

        res_root = await client.get("/")
        assert res_root.status_code == 200

@pytest.mark.asyncio
async def test_decisions_crud_and_simulation():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Create decision
        payload = {
            "title": "API Test Migration",
            "description": "Should we migrate from Platform A to Platform B?",
            "objective": "Cost optimization",
            "context": "Context description with $100k budget and 6 months deadline.",
            "constraints": ["Zero downtime"],
            "budget": 100000.0,
            "timeline_months": 6
        }
        create_res = await client.post("/api/decisions", json=payload)
        assert create_res.status_code == 200
        dec = create_res.json()
        dec_id = dec["id"]
        assert dec["title"] == "API Test Migration"

        # List decisions
        list_res = await client.get("/api/decisions")
        assert list_res.status_code == 200
        dec_list = list_res.json()
        assert len(dec_list) >= 1

        # Simulate decision
        sim_res = await client.post(f"/api/decisions/{dec_id}/simulate?seed=42")
        assert sim_res.status_code == 200
        sim_data = sim_res.json()
        assert "world_model" in sim_data
        assert "specialist_outputs" in sim_data
        assert "scenarios" in sim_data
        assert "adversarial_review" in sim_data
        assert "simulation_runs" in sim_data
        assert "sensitivity_analysis" in sim_data
        assert "verification" in sim_data
        assert "report" in sim_data
        assert "trajectories" in sim_data

        # Get world model endpoint
        wm_res = await client.get(f"/api/decisions/{dec_id}/world")
        assert wm_res.status_code == 200

        # Get trajectory endpoint
        tr_res = await client.get(f"/api/decisions/{dec_id}/trajectory")
        assert tr_res.status_code == 200
        assert len(tr_res.json()) >= 5
