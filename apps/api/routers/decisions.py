from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from typing import List, Optional
import uuid

from apps.api.core.database import get_db
from apps.api.models.decision import (
    Decision, WorldModel, SpecialistOutput, Scenario, SimulationRun,
    SensitivityResult, VerificationResult, AgentRun
)
from apps.api.schemas.decision import (
    DecisionCreate, DecisionResponse, FullSimulationPipelineResponse,
    WorldModelSchema, AgentSelectorOutput, SpecialistAgentOutput,
    ScenarioSchema, SensitivityAnalysisOutput, VerificationOutput,
    DecisionReportOutput, AgentTrajectoryEntry, SimulationRunSchema,
    SensitivityItem, VerificationIssue, VerificationContradiction
)
from apps.api.orchestration.pipeline import orchestrator

router = APIRouter(prefix="/decisions", tags=["Decisions"])

@router.post("", response_model=DecisionResponse)
async def create_decision(payload: DecisionCreate, db: AsyncSession = Depends(get_db)):
    decision_id = str(uuid.uuid4())
    record = Decision(
        id=decision_id,
        title=payload.title,
        description=payload.description,
        objective=payload.objective,
        context=payload.context,
        constraints=payload.constraints,
        budget=payload.budget,
        timeline_months=payload.timeline_months,
        status="pending"
    )
    db.add(record)
    await db.commit()
    await db.refresh(record)
    return record

@router.get("", response_model=List[DecisionResponse])
async def list_decisions(
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    query = select(Decision).order_by(desc(Decision.created_at)).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()

@router.get("/{decision_id}", response_model=DecisionResponse)
async def get_decision(decision_id: str, db: AsyncSession = Depends(get_db)):
    query = select(Decision).where(Decision.id == decision_id)
    result = await db.execute(query)
    record = result.scalar_one_or_none()
    if not record and decision_id == "dec_flagship_sharepoint":
        record = Decision(
            id="dec_flagship_sharepoint",
            title="Migrate Enterprise from Google Drive to SharePoint",
            description="Should our organization migrate 2,500 employees from Google Drive/Workspace to Microsoft SharePoint & OneDrive to consolidate under our existing M365 E5 enterprise agreement?",
            objective="Consolidate enterprise document storage and reduce duplicate licensing costs while preserving team collaboration velocity.",
            context="We currently spend $420,000/year on Google Workspace licenses while already paying for Microsoft 365 E5 licenses for Office apps and Teams. Moving storage to SharePoint could save $420k in direct licensing. However, our marketing and engineering teams rely heavily on Google Docs collaborative real-time editing and have created over 1,200 custom Google Apps Scripts for workflow automation. Our hard deadline is the Google renewal date in 6 months.",
            constraints=["Must maintain HIPAA & SOC2 compliance throughout data transfer", "No unscheduled downtime during standard business operating hours", "Final cutover must occur before Google contract renewal in 6 months"],
            budget=150000.0,
            timeline_months=6,
            status="pending"
        )
        db.add(record)
        await db.commit()
        await db.refresh(record)
    elif not record:
        raise HTTPException(status_code=404, detail="Decision not found")
    return record

@router.post("/{decision_id}/simulate", response_model=FullSimulationPipelineResponse)
async def simulate_decision(
    decision_id: str,
    seed: int = Query(42, description="Deterministic seed"),
    db: AsyncSession = Depends(get_db)
):
    query = select(Decision).where(Decision.id == decision_id)
    result = await db.execute(query)
    record = result.scalar_one_or_none()
    if not record and decision_id == "dec_flagship_sharepoint":
        record = Decision(
            id="dec_flagship_sharepoint",
            title="Migrate Enterprise from Google Drive to SharePoint",
            description="Should our organization migrate 2,500 employees from Google Drive/Workspace to Microsoft SharePoint & OneDrive to consolidate under our existing M365 E5 enterprise agreement?",
            objective="Consolidate enterprise document storage and reduce duplicate licensing costs while preserving team collaboration velocity.",
            context="We currently spend $420,000/year on Google Workspace licenses while already paying for Microsoft 365 E5 licenses for Office apps and Teams. Moving storage to SharePoint could save $420k in direct licensing. However, our marketing and engineering teams rely heavily on Google Docs collaborative real-time editing and have created over 1,200 custom Google Apps Scripts for workflow automation. Our hard deadline is the Google renewal date in 6 months.",
            constraints=["Must maintain HIPAA & SOC2 compliance throughout data transfer", "No unscheduled downtime during standard business operating hours", "Final cutover must occur before Google contract renewal in 6 months"],
            budget=150000.0,
            timeline_months=6,
            status="pending"
        )
        db.add(record)
        await db.commit()
        await db.refresh(record)
    elif not record:
        raise HTTPException(status_code=404, detail="Decision not found")

    response = await orchestrator.run_pipeline(decision_record=record, db=db, seed=seed)
    return response

@router.get("/{decision_id}/world", response_model=WorldModelSchema)
async def get_world_model(decision_id: str, db: AsyncSession = Depends(get_db)):
    query = select(WorldModel).where(WorldModel.decision_id == decision_id)
    result = await db.execute(query)
    record = result.scalar_one_or_none()
    if not record:
        raise HTTPException(status_code=404, detail="World model not found for this decision")
    
    return WorldModelSchema(
        decision=record.structured_decision,
        objective=record.objective,
        actors=record.actors,
        resources=record.resources,
        constraints=record.constraints,
        variables=record.variables,
        dependencies=record.dependencies,
        assumptions=record.assumptions,
        uncertainties=record.uncertainties,
        facts=record.facts,
        unknowns=record.unknowns,
        external_factors=record.external_factors
    )

@router.get("/{decision_id}/agents", response_model=List[SpecialistAgentOutput])
async def get_specialist_agents(decision_id: str, db: AsyncSession = Depends(get_db)):
    query = select(SpecialistOutput).where(SpecialistOutput.decision_id == decision_id)
    result = await db.execute(query)
    records = result.scalars().all()
    if not records:
        raise HTTPException(status_code=404, detail="Specialist outputs not found")
    
    return [
        SpecialistAgentOutput(
            domain=r.specialist_domain,
            selection_reason=r.selection_reason,
            findings=r.findings,
            consequences=r.consequences,
            assumptions=r.assumptions,
            uncertainties=r.uncertainties,
            failure_modes=r.failure_modes,
            evidence=r.evidence,
            confidence_score=r.confidence_score
        ) for r in records
    ]

@router.get("/{decision_id}/scenarios", response_model=List[ScenarioSchema])
async def get_scenarios(decision_id: str, db: AsyncSession = Depends(get_db)):
    query = select(Scenario).where(Scenario.decision_id == decision_id)
    result = await db.execute(query)
    records = result.scalars().all()
    if not records:
        raise HTTPException(status_code=404, detail="Scenarios not found")
    
    return [
        ScenarioSchema(
            scenario_type=r.scenario_type,
            title=r.title,
            narrative=r.narrative,
            assumptions=r.assumptions,
            triggers=r.triggers,
            expected_effects=r.expected_effects,
            dependencies=r.dependencies,
            risks=r.risks,
            uncertainties=r.uncertainties,
            confidence=r.confidence,
            heuristic_score=r.heuristic_score,
            supporting_reasoning=r.supporting_reasoning or ""
        ) for r in records
    ]

@router.get("/{decision_id}/sensitivity", response_model=SensitivityAnalysisOutput)
async def get_sensitivity(decision_id: str, db: AsyncSession = Depends(get_db)):
    query = select(SensitivityResult).where(SensitivityResult.decision_id == decision_id).order_by(SensitivityResult.rank)
    result = await db.execute(query)
    records = result.scalars().all()
    if not records:
        raise HTTPException(status_code=404, detail="Sensitivity results not found")
    
    items = [
        SensitivityItem(
            variable_name=r.variable_name,
            variable_display_name=r.variable_display_name,
            unit=r.unit or "",
            baseline_value=r.baseline_value,
            low_value=r.low_value,
            high_value=r.high_value,
            low_outcome_change=r.low_outcome_change,
            high_outcome_change=r.high_outcome_change,
            influence_score=r.influence_score,
            rank=r.rank,
            explanation=r.explanation or ""
        ) for r in records
    ]
    return SensitivityAnalysisOutput(
        results=items,
        most_influential_variable=items[0].variable_display_name if items else "None",
        methodology="Deterministic One-at-a-Time (OAT) parameter perturbation."
    )

@router.get("/{decision_id}/verification", response_model=VerificationOutput)
async def get_verification(decision_id: str, db: AsyncSession = Depends(get_db)):
    query = select(VerificationResult).where(VerificationResult.decision_id == decision_id).order_by(desc(VerificationResult.iteration))
    result = await db.execute(query)
    record = result.scalars().first()
    if not record:
        raise HTTPException(status_code=404, detail="Verification results not found")
    
    return VerificationOutput(
        verified=record.verified,
        confidence=record.confidence_score,
        issues=[VerificationIssue(**i) for i in record.issues_detected],
        unsupported_claims=record.unsupported_claims,
        contradictions=[VerificationContradiction(**c) for c in record.contradictions],
        revision_recommended=record.revision_recommended,
        revision_action=record.revision_action_taken
    )

@router.get("/{decision_id}/trajectory", response_model=List[AgentTrajectoryEntry])
async def get_trajectory(decision_id: str, db: AsyncSession = Depends(get_db)):
    query = select(AgentRun).where(AgentRun.decision_id == decision_id).order_by(AgentRun.created_at)
    result = await db.execute(query)
    records = result.scalars().all()
    if not records:
        raise HTTPException(status_code=404, detail="Trajectory not found")

    return [
        AgentTrajectoryEntry(
            id=r.id,
            agent_name=r.agent_name,
            agent_type=r.agent_type,
            inputs=r.inputs,
            outputs=r.outputs,
            reasoning_summary=r.reasoning_summary or "",
            evidence_references=r.evidence_references or [],
            execution_time_ms=r.execution_time_ms,
            status=r.status,
            retry_count=r.retry_count,
            error_message=r.error_message,
            created_at=r.created_at
        ) for r in records
    ]

@router.get("/{decision_id}/report", response_model=DecisionReportOutput)
async def get_report(decision_id: str, db: AsyncSession = Depends(get_db)):
    dec = (await db.execute(select(Decision.id).where(Decision.id == decision_id))).scalar_one_or_none()
    if not dec:
        raise HTTPException(status_code=404, detail="Decision not found")

    # The report agent's run holds the full report exactly as it was generated
    query = (
        select(AgentRun)
        .where(AgentRun.decision_id == decision_id, AgentRun.agent_type == "report_generator")
        .order_by(desc(AgentRun.created_at))
    )
    run = (await db.execute(query)).scalars().first()
    if not run:
        raise HTTPException(status_code=400, detail="Decision analysis has not been simulated yet. Run /simulate first.")

    return DecisionReportOutput.model_validate(run.outputs)
