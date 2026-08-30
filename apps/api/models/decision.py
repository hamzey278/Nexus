import uuid
from datetime import datetime, timezone
from sqlalchemy import (
    Column, String, Text, Float, Integer, Boolean, DateTime, ForeignKey, JSON
)
from sqlalchemy.orm import relationship
from apps.api.core.database import Base

def generate_uuid() -> str:
    return str(uuid.uuid4())

def utc_now() -> datetime:
    return datetime.now(timezone.utc)

class Decision(Base):
    __tablename__ = "decisions"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    objective = Column(Text, nullable=True)
    context = Column(Text, nullable=False)
    constraints = Column(JSON, default=list)  # List[str]
    budget = Column(Float, nullable=True)
    timeline_months = Column(Integer, nullable=True)
    status = Column(String(50), default="pending")  # pending, analyzing, completed, failed
    created_at = Column(DateTime(timezone=True), default=utc_now)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)

    # Relationships
    world_model = relationship("WorldModel", back_populates="decision", uselist=False, cascade="all, delete-orphan")
    agent_runs = relationship("AgentRun", back_populates="decision", cascade="all, delete-orphan", order_by="AgentRun.created_at")
    specialist_outputs = relationship("SpecialistOutput", back_populates="decision", cascade="all, delete-orphan")
    scenarios = relationship("Scenario", back_populates="decision", cascade="all, delete-orphan")
    simulation_runs = relationship("SimulationRun", back_populates="decision", cascade="all, delete-orphan")
    sensitivity_results = relationship("SensitivityResult", back_populates="decision", cascade="all, delete-orphan")
    verification_results = relationship("VerificationResult", back_populates="decision", cascade="all, delete-orphan")

class WorldModel(Base):
    __tablename__ = "world_models"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    decision_id = Column(String(36), ForeignKey("decisions.id"), nullable=False, unique=True)
    structured_decision = Column(Text, nullable=False)
    objective = Column(Text, nullable=False)
    actors = Column(JSON, default=list)          # List[Dict[name, role, incentive]]
    resources = Column(JSON, default=list)       # List[Dict[name, type, amount, constraint]]
    constraints = Column(JSON, default=list)     # List[str]
    variables = Column(JSON, default=list)       # List[Dict[name, base_val, min_val, max_val, unit, is_stochastic]]
    dependencies = Column(JSON, default=list)    # List[Dict[source, target, relation]]
    assumptions = Column(JSON, default=list)     # List[Dict[id, text, confidence, source]]
    uncertainties = Column(JSON, default=list)   # List[Dict[id, text, impact]]
    facts = Column(JSON, default=list)           # List[str]
    unknowns = Column(JSON, default=list)        # List[str]
    external_factors = Column(JSON, default=list)# List[str]
    created_at = Column(DateTime(timezone=True), default=utc_now)

    decision = relationship("Decision", back_populates="world_model")

class AgentRun(Base):
    __tablename__ = "agent_runs"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    decision_id = Column(String(36), ForeignKey("decisions.id"), nullable=False)
    agent_name = Column(String(100), nullable=False)
    agent_type = Column(String(50), nullable=False)  # world_builder, selector, specialist, scenario, adversarial, simulation, verification, reporter
    inputs = Column(JSON, default=dict)
    outputs = Column(JSON, default=dict)
    reasoning_summary = Column(Text, nullable=True)
    evidence_references = Column(JSON, default=list)
    execution_time_ms = Column(Integer, default=0)
    status = Column(String(50), default="success")   # success, retried, failed
    retry_count = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now)

    decision = relationship("Decision", back_populates="agent_runs")

class SpecialistOutput(Base):
    __tablename__ = "specialist_outputs"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    decision_id = Column(String(36), ForeignKey("decisions.id"), nullable=False)
    specialist_domain = Column(String(100), nullable=False)  # operations, economic, human_behavior, security, risk, infrastructure
    selection_reason = Column(Text, nullable=False)
    findings = Column(JSON, default=list)       # List[Dict[finding, confidence, impact]]
    consequences = Column(JSON, default=list)   # List[Dict[type, description, severity]]
    assumptions = Column(JSON, default=list)    # List[str]
    uncertainties = Column(JSON, default=list)  # List[str]
    failure_modes = Column(JSON, default=list)  # List[Dict[mode, trigger, mitigation]]
    evidence = Column(JSON, default=list)       # List[str]
    confidence_score = Column(Float, default=0.0)
    created_at = Column(DateTime(timezone=True), default=utc_now)

    decision = relationship("Decision", back_populates="specialist_outputs")

class Scenario(Base):
    __tablename__ = "scenarios"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    decision_id = Column(String(36), ForeignKey("decisions.id"), nullable=False)
    scenario_type = Column(String(50), nullable=False)  # optimistic, expected, adverse
    title = Column(String(255), nullable=False)
    narrative = Column(Text, nullable=False)
    assumptions = Column(JSON, default=list)
    triggers = Column(JSON, default=list)
    expected_effects = Column(JSON, default=list)
    dependencies = Column(JSON, default=list)
    risks = Column(JSON, default=list)
    uncertainties = Column(JSON, default=list)
    confidence = Column(Float, default=0.0)
    heuristic_score = Column(Float, default=0.0)  # Heuristic scenario likelihood score
    supporting_reasoning = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now)

    decision = relationship("Decision", back_populates="scenarios")

class SimulationRun(Base):
    __tablename__ = "simulation_runs"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    decision_id = Column(String(36), ForeignKey("decisions.id"), nullable=False)
    scenario_type = Column(String(50), nullable=False)
    seed = Column(Integer, nullable=False, default=42)
    iterations = Column(Integer, nullable=False, default=500)
    inputs_snapshot = Column(JSON, default=dict)
    outcomes = Column(JSON, default=dict)       # Mean, median, p10, p90, min, max for each metric
    distribution_data = Column(JSON, default=list) # Histogram / PDF sample points
    timeline_milestones = Column(JSON, default=list) # Month 1, Month 3, Month 6, Month 12 milestone projections
    risk_score = Column(Float, default=0.0)
    methodology_notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now)

    decision = relationship("Decision", back_populates="simulation_runs")

class SensitivityResult(Base):
    __tablename__ = "sensitivity_results"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    decision_id = Column(String(36), ForeignKey("decisions.id"), nullable=False)
    variable_name = Column(String(100), nullable=False)
    variable_display_name = Column(String(255), nullable=False)
    unit = Column(String(50), nullable=True)
    baseline_value = Column(Float, nullable=False)
    low_value = Column(Float, nullable=False)
    high_value = Column(Float, nullable=False)
    low_outcome_change = Column(Float, nullable=False)   # Percentage or unit delta
    high_outcome_change = Column(Float, nullable=False)
    influence_score = Column(Float, nullable=False)     # 0.0 - 1.0 normalized impact
    rank = Column(Integer, nullable=False)
    explanation = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now)

    decision = relationship("Decision", back_populates="sensitivity_results")

class VerificationResult(Base):
    __tablename__ = "verification_results"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    decision_id = Column(String(36), ForeignKey("decisions.id"), nullable=False)
    iteration = Column(Integer, default=1)
    verified = Column(Boolean, default=True)
    confidence_score = Column(Float, default=1.0)
    issues_detected = Column(JSON, default=list)        # List[Dict[category, description, severity, source_agent]]
    unsupported_claims = Column(JSON, default=list)     # List[str]
    contradictions = Column(JSON, default=list)         # List[Dict[agent_a, agent_b, conflict_detail]]
    revision_recommended = Column(Boolean, default=False)
    revision_action_taken = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now)

    decision = relationship("Decision", back_populates="verification_results")

class EvaluationCase(Base):
    __tablename__ = "evaluation_cases"

    id = Column(String(100), primary_key=True)
    title = Column(String(255), nullable=False)
    category = Column(String(100), nullable=False)
    decision_prompt = Column(Text, nullable=False)
    context_text = Column(Text, nullable=False)
    ground_truth_variables = Column(JSON, default=list)
    hidden_complications = Column(JSON, default=list)
    expected_risks = Column(JSON, default=list)
    misleading_assumptions = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), default=utc_now)

class EvaluationResult(Base):
    __tablename__ = "evaluation_results"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    case_id = Column(String(100), ForeignKey("evaluation_cases.id"), nullable=False)
    evaluator_run_id = Column(String(100), nullable=False)
    system_type = Column(String(50), nullable=False)  # nexus vs baseline
    scenario_coverage_score = Column(Float, default=0.0)      # 0 - 100
    failure_detection_score = Column(Float, default=0.0)      # 0 - 100
    evidence_grounding_score = Column(Float, default=0.0)     # 0 - 100
    unsupported_claims_count = Column(Integer, default=0)
    calibration_score = Column(Float, default=0.0)            # 0 - 100
    reviewer_actionability_score = Column(Float, default=0.0) # 0 - 100
    processing_time_ms = Column(Integer, default=0)
    token_usage_estimated = Column(Integer, default=0)
    qualitative_notes = Column(Text, nullable=True)
    output_summary = Column(JSON, default=dict)
    created_at = Column(DateTime(timezone=True), default=utc_now)
