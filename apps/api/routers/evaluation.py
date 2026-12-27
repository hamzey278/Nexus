from fastapi import APIRouter, HTTPException
import json
import os

from apps.api.schemas.evaluation import FullEvaluationSummary
from evaluation.runner import evaluation_runner

router = APIRouter(prefix="/evaluation", tags=["Evaluation & Benchmarks"])

@router.post("/run", response_model=FullEvaluationSummary)
async def run_evaluation_suite():
    """Executes the full evaluation suite across all 12 benchmark cases for both NEXUS and Baseline."""
    summary = await evaluation_runner.run_evaluation()
    return summary

@router.get("/results", response_model=FullEvaluationSummary)
async def get_evaluation_results():
    """Retrieves the latest benchmark results comparing NEXUS against Single-Prompt Baseline."""
    results_path = os.path.join(evaluation_runner.results_dir, "evaluation_run_latest.json")
    if not os.path.exists(results_path):
        # Auto-run if not yet generated
        summary = await evaluation_runner.run_evaluation()
        return summary

    with open(results_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return FullEvaluationSummary(**data)
