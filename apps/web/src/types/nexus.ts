export interface Decision {
  id: string;
  title: string;
  description: string;
  objective?: string;
  context: string;
  constraints: string[];
  budget?: number;
  timeline_months?: number;
  status: string;
  created_at?: string;
  updated_at?: string;
}

export interface Actor {
  name: string;
  role: string;
  incentive: string;
}

export interface Resource {
  name: string;
  type: string;
  amount?: string;
  constraint?: string;
}

export interface Variable {
  name: string;
  display_name: string;
  base_val: number;
  min_val: number;
  max_val: number;
  unit: string;
  is_stochastic: boolean;
  description: string;
}

export interface Dependency {
  source: string;
  target: string;
  relation: string;
}

export interface Assumption {
  id: string;
  text: string;
  confidence: number;
  source: string;
}

export interface Uncertainty {
  id: string;
  text: string;
  impact: string;
}

export interface WorldModel {
  decision: string;
  objective: string;
  actors: Actor[];
  resources: Resource[];
  constraints: string[];
  variables: Variable[];
  dependencies: Dependency[];
  assumptions: Assumption[];
  uncertainties: Uncertainty[];
  facts: string[];
  unknowns: string[];
  external_factors: string[];
}

export interface SelectedAgent {
  agent: string;
  reason: string;
}

export interface SpecialistFinding {
  finding: string;
  confidence: number;
  impact: string;
}

export interface SpecialistConsequence {
  type: "immediate" | "second_order" | "downstream" | string;
  description: string;
  severity: "low" | "medium" | "high" | "critical" | string;
}

export interface SpecialistFailureMode {
  mode: string;
  trigger: string;
  mitigation: string;
}

export interface SpecialistOutput {
  domain: string;
  selection_reason: string;
  findings: SpecialistFinding[];
  consequences: SpecialistConsequence[];
  assumptions: string[];
  uncertainties: string[];
  failure_modes: SpecialistFailureMode[];
  evidence: string[];
  confidence_score: number;
}

export interface Scenario {
  scenario_type: "optimistic" | "expected" | "adverse" | string;
  title: string;
  narrative: string;
  assumptions: string[];
  triggers: string[];
  expected_effects: string[];
  dependencies: string[];
  risks: string[];
  uncertainties: string[];
  confidence: number;
  heuristic_score: number;
  supporting_reasoning: string;
}

export interface AdversarialChallenge {
  target_assumption_or_consensus: string;
  challenge: string;
  severity: "low" | "medium" | "high" | "critical" | string;
  evidence_or_counterexample: string;
  recommended_revision: string;
}

export interface AdversarialReview {
  challenges: AdversarialChallenge[];
  missing_factors: string[];
  counterarguments: string[];
  severity: string;
  recommended_revisions: string[];
}

export interface SimulationMilestone {
  month: number;
  migration_progress_pct: number;
  cumulative_cost_usd: number;
  productivity_index: number;
  security_incident_risk_pct: number;
  user_satisfaction_score: number;
}

export interface SimulationOutcomeDistribution {
  metric_name: string;
  unit: string;
  mean: number;
  median: number;
  p10: number;
  p90: number;
  min: number;
  max: number;
  std_dev: number;
}

export interface SimulationRun {
  scenario: string;
  seed: number;
  iterations: number;
  inputs: Record<string, any>;
  outcomes: Record<string, SimulationOutcomeDistribution>;
  timeline_milestones: SimulationMilestone[];
  risk_score: number;
  methodology_notes: string;
}

export interface SensitivityItem {
  variable_name: string;
  variable_display_name: string;
  unit: string;
  baseline_value: number;
  low_value: number;
  high_value: number;
  low_outcome_change: number;
  high_outcome_change: number;
  influence_score: number;
  rank: number;
  explanation: string;
}

export interface SensitivityAnalysis {
  results: SensitivityItem[];
  most_influential_variable: string;
  methodology: string;
}

export interface VerificationIssue {
  category: string;
  description: string;
  severity: string;
  source_agent: string;
}

export interface VerificationContradiction {
  agent_a: string;
  agent_b: string;
  conflict_detail: string;
}

export interface VerificationStatus {
  verified: boolean;
  confidence: number;
  issues: VerificationIssue[];
  unsupported_claims: string[];
  contradictions: VerificationContradiction[];
  revision_recommended: boolean;
  revision_action?: string;
}

export interface TrajectoryEntry {
  id: string;
  agent_name: string;
  agent_type: string;
  inputs: Record<string, any>;
  outputs: Record<string, any>;
  reasoning_summary: string;
  evidence_references: string[];
  execution_time_ms: number;
  status: string;
  retry_count: number;
  error_message?: string;
  created_at: string;
}

export interface DecisionReport {
  decision_id: string;
  title: string;
  executive_summary: string;
  world_model_summary: Record<string, any>;
  specialist_analyses: SpecialistOutput[];
  scenarios: Scenario[];
  adversarial_review: AdversarialReview;
  simulation_summary: Record<string, any>;
  sensitivity_ranking: SensitivityItem[];
  verification_status: VerificationStatus;
  uncertainties_and_blindspots: string[];
  synthesis_recommendation: string;
  human_review_notice: string;
  evidence_trail: string[];
}

export interface FullSimulationResponse {
  decision: Decision;
  world_model: WorldModel;
  selected_agents: SelectedAgent[];
  specialist_outputs: SpecialistOutput[];
  scenarios: Scenario[];
  adversarial_review: AdversarialReview;
  simulation_runs: SimulationRun[];
  sensitivity_analysis: SensitivityAnalysis;
  verification: VerificationStatus;
  report: DecisionReport;
  trajectories: TrajectoryEntry[];
}

export interface EvaluationMetricComparison {
  metric_name: string;
  nexus_score: number;
  baseline_score: number;
  delta_percentage: number;
  description: string;
}

export interface EvaluationCaseResult {
  case_id: string;
  case_title: string;
  category: string;
  nexus_coverage: number;
  baseline_coverage: number;
  nexus_failure_detection: number;
  baseline_failure_detection: number;
  nexus_grounding: number;
  baseline_grounding: number;
  nexus_unsupported_claims: number;
  baseline_unsupported_claims: number;
  nexus_processing_time_ms: number;
  baseline_processing_time_ms: number;
  qualitative_takeaway: string;
}

export interface FullEvaluationSummary {
  eval_id: string;
  timestamp: string;
  cases_evaluated: number;
  avg_scenario_coverage_nexus: number;
  avg_scenario_coverage_baseline: number;
  avg_failure_detection_nexus: number;
  avg_failure_detection_baseline: number;
  avg_evidence_grounding_nexus: number;
  avg_evidence_grounding_baseline: number;
  total_unsupported_claims_nexus: number;
  total_unsupported_claims_baseline: number;
  avg_processing_time_nexus_ms: number;
  avg_processing_time_baseline_ms: number;
  comparative_metrics: EvaluationMetricComparison[];
  case_results: EvaluationCaseResult[];
  summary_verdict: string;
}
