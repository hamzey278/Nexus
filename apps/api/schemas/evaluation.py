from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime

class EvaluationCaseSchema(BaseModel):
    id: str
    title: str
    category: str
    decision_prompt: str
    context_text: str
    ground_truth_variables: List[str] = Field(default_factory=list)
    hidden_complications: List[str] = Field(default_factory=list)
    expected_risks: List[str] = Field(default_factory=list)
    misleading_assumptions: List[str] = Field(default_factory=list)

class MetricComparison(BaseModel):
    metric_name: str
    nexus_score: float
    baseline_score: float
    delta_percentage: float
    description: str

class EvaluationCaseResult(BaseModel):
    case_id: str
    case_title: str
    category: str
    nexus_coverage: float
    baseline_coverage: float
    nexus_failure_detection: float
    baseline_failure_detection: float
    nexus_grounding: float
    baseline_grounding: float
    nexus_unsupported_claims: int
    baseline_unsupported_claims: int
    nexus_processing_time_ms: int
    baseline_processing_time_ms: int
    qualitative_takeaway: str

class FullEvaluationSummary(BaseModel):
    eval_id: str
    timestamp: datetime
    cases_evaluated: int
    avg_scenario_coverage_nexus: float
    avg_scenario_coverage_baseline: float
    avg_failure_detection_nexus: float
    avg_failure_detection_baseline: float
    avg_evidence_grounding_nexus: float
    avg_evidence_grounding_baseline: float
    total_unsupported_claims_nexus: int
    total_unsupported_claims_baseline: int
    avg_processing_time_nexus_ms: int
    avg_processing_time_baseline_ms: int
    comparative_metrics: List[MetricComparison]
    case_results: List[EvaluationCaseResult]
    summary_verdict: str
