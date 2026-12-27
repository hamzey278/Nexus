from pydantic import BaseModel, Field, ConfigDict
from typing import List, Dict, Any, Optional
from datetime import datetime

# --- Base / Common ---
class DecisionCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255, description="Short title of the decision")
    description: str = Field(..., description="Decision statement or query")
    objective: Optional[str] = Field(None, description="Primary goal or desired outcome")
    context: str = Field(..., description="Organizational context and background details")
    constraints: List[str] = Field(default_factory=list, description="Explicit boundaries and limitations")
    budget: Optional[float] = Field(None, ge=0, description="Financial budget ceiling")
    timeline_months: Optional[int] = Field(None, ge=0, description="Target timeline in months")
    seed: Optional[int] = Field(42, description="Deterministic seed for simulation reproducibility")

class DecisionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    description: str
    objective: Optional[str]
    context: str
    constraints: List[str]
    budget: Optional[float]
    timeline_months: Optional[int]
    status: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

# --- World Builder ---
class ActorModel(BaseModel):
    name: str
    role: str
    incentive: str

class ResourceModel(BaseModel):
    name: str
    type: str
    amount: Optional[str] = None
    constraint: Optional[str] = None

class VariableModel(BaseModel):
    name: str
    display_name: str
    base_val: float
    min_val: float
    max_val: float
    unit: str
    is_stochastic: bool = True
    description: str

class DependencyModel(BaseModel):
    source: str
    target: str
    relation: str

class AssumptionModel(BaseModel):
    id: str
    text: str
    confidence: float
    source: str

class UncertaintyModel(BaseModel):
    id: str
    text: str
    impact: str

class WorldModelSchema(BaseModel):
    decision: str
    objective: str
    actors: List[ActorModel] = Field(default_factory=list)
    resources: List[ResourceModel] = Field(default_factory=list)
    constraints: List[str] = Field(default_factory=list)
    variables: List[VariableModel] = Field(default_factory=list)
    dependencies: List[DependencyModel] = Field(default_factory=list)
    assumptions: List[AssumptionModel] = Field(default_factory=list)
    uncertainties: List[UncertaintyModel] = Field(default_factory=list)
    facts: List[str] = Field(default_factory=list)
    unknowns: List[str] = Field(default_factory=list)
    external_factors: List[str] = Field(default_factory=list)

# --- Agent Selector ---
class SelectedAgent(BaseModel):
    agent: str  # operations, economic, human_behavior, security, risk, infrastructure
    reason: str

class AgentSelectorOutput(BaseModel):
    selected_agents: List[SelectedAgent]

# --- Specialist Agents ---
class SpecialistFinding(BaseModel):
    finding: str
    confidence: float
    impact: str

class SpecialistConsequence(BaseModel):
    type: str  # immediate, second_order, downstream
    description: str
    severity: str  # low, medium, high, critical

class SpecialistFailureMode(BaseModel):
    mode: str
    trigger: str
    mitigation: str

class SpecialistAgentOutput(BaseModel):
    domain: str
    selection_reason: str
    findings: List[SpecialistFinding]
    consequences: List[SpecialistConsequence]
    assumptions: List[str]
    uncertainties: List[str]
    failure_modes: List[SpecialistFailureMode]
    evidence: List[str]
    confidence_score: float

# --- Scenario Generator ---
class ScenarioSchema(BaseModel):
    scenario_type: str  # optimistic, expected, adverse
    title: str
    narrative: str
    assumptions: List[str]
    triggers: List[str]
    expected_effects: List[str]
    dependencies: List[str]
    risks: List[str]
    uncertainties: List[str]
    confidence: float
    heuristic_score: float
    supporting_reasoning: str

class ScenarioGeneratorOutput(BaseModel):
    scenarios: List[ScenarioSchema]

# --- Adversarial Agent ---
class AdversarialChallenge(BaseModel):
    target_assumption_or_consensus: str
    challenge: str
    severity: str  # low, medium, high, critical
    evidence_or_counterexample: str
    recommended_revision: str

class AdversarialAgentOutput(BaseModel):
    challenges: List[AdversarialChallenge]
    missing_factors: List[str]
    counterarguments: List[str]
    severity: str
    recommended_revisions: List[str]

# --- Simulation Engine ---
class SimulationMilestone(BaseModel):
    month: int
    migration_progress_pct: float
    cumulative_cost_usd: float
    productivity_index: float  # 100 = baseline
    security_incident_risk_pct: float
    user_satisfaction_score: float  # 0 to 10

class SimulationOutcomeDistribution(BaseModel):
    metric_name: str
    unit: str
    mean: float
    median: float
    p10: float
    p90: float
    min: float
    max: float
    std_dev: float

class SimulationRunSchema(BaseModel):
    scenario: str
    seed: int
    iterations: int
    inputs: Dict[str, Any]
    outcomes: Dict[str, SimulationOutcomeDistribution]
    timeline_milestones: List[SimulationMilestone]
    risk_score: float
    methodology_notes: str

# --- Sensitivity Analysis ---
class SensitivityItem(BaseModel):
    variable_name: str
    variable_display_name: str
    unit: str
    baseline_value: float
    low_value: float
    high_value: float
    low_outcome_change: float
    high_outcome_change: float
    influence_score: float  # 0.0 - 1.0
    rank: int
    explanation: str

class SensitivityAnalysisOutput(BaseModel):
    results: List[SensitivityItem]
    most_influential_variable: str
    methodology: str

# --- Verification Agent ---
class VerificationIssue(BaseModel):
    category: str  # unsupported_claim, contradiction, ungrounded_assumption, causal_fallacy
    description: str
    severity: str  # low, medium, high, critical
    source_agent: str

class VerificationContradiction(BaseModel):
    agent_a: str
    agent_b: str
    conflict_detail: str

class VerificationOutput(BaseModel):
    verified: bool
    confidence: float
    issues: List[VerificationIssue]
    unsupported_claims: List[str]
    contradictions: List[VerificationContradiction]
    revision_recommended: bool
    revision_action: Optional[str] = None

# --- Agent Trajectory ---
class AgentTrajectoryEntry(BaseModel):
    id: str
    agent_name: str
    agent_type: str
    inputs: Dict[str, Any]
    outputs: Dict[str, Any]
    reasoning_summary: str
    evidence_references: List[str]
    execution_time_ms: int
    status: str
    retry_count: int
    error_message: Optional[str] = None
    created_at: datetime

# --- Final Decision Report ---
class DecisionReportOutput(BaseModel):
    decision_id: str
    title: str
    executive_summary: str
    world_model_summary: Dict[str, Any]
    specialist_analyses: List[SpecialistAgentOutput]
    scenarios: List[ScenarioSchema]
    adversarial_review: AdversarialAgentOutput
    simulation_summary: Dict[str, Any]
    sensitivity_ranking: List[SensitivityItem]
    verification_status: VerificationOutput
    uncertainties_and_blindspots: List[str]
    synthesis_recommendation: str
    human_review_notice: str
    evidence_trail: List[str]

# --- Full Pipeline Response ---
class FullSimulationPipelineResponse(BaseModel):
    decision: DecisionResponse
    world_model: WorldModelSchema
    selected_agents: List[SelectedAgent]
    specialist_outputs: List[SpecialistAgentOutput]
    scenarios: List[ScenarioSchema]
    adversarial_review: AdversarialAgentOutput
    simulation_runs: List[SimulationRunSchema]
    sensitivity_analysis: SensitivityAnalysisOutput
    verification: VerificationOutput
    report: DecisionReportOutput
    trajectories: List[AgentTrajectoryEntry]
