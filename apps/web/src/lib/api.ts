import {
  Decision,
  FullSimulationResponse,
  WorldModel,
  SpecialistOutput,
  Scenario,
  SensitivityAnalysis,
  VerificationStatus,
  TrajectoryEntry,
  DecisionReport,
  FullEvaluationSummary
} from "@/types/nexus";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000/api";

export async function fetchDecisions(): Promise<Decision[]> {
  const res = await fetch(`${API_BASE}/decisions`, { cache: "no-store" });
  if (!res.ok) throw new Error("Failed to fetch decisions");
  return res.json();
}

export async function fetchDecision(id: string): Promise<Decision> {
  const res = await fetch(`${API_BASE}/decisions/${id}`, { cache: "no-store" });
  if (!res.ok) throw new Error(`Failed to fetch decision ${id}`);
  return res.json();
}

export async function createDecision(payload: {
  title: string;
  description: string;
  objective?: string;
  context: string;
  constraints: string[];
  budget?: number;
  timeline_months?: number;
  seed?: number;
}): Promise<Decision> {
  const res = await fetch(`${API_BASE}/decisions`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  if (!res.ok) throw new Error("Failed to create decision");
  return res.json();
}

export async function simulateDecision(id: string, seed: number = 42): Promise<FullSimulationResponse> {
  const res = await fetch(`${API_BASE}/decisions/${id}/simulate?seed=${seed}`, {
    method: "POST",
    cache: "no-store"
  });
  if (!res.ok) throw new Error("Failed to run decision simulation pipeline");
  return res.json();
}

export async function fetchWorldModel(id: string): Promise<WorldModel> {
  const res = await fetch(`${API_BASE}/decisions/${id}/world`, { cache: "no-store" });
  if (!res.ok) throw new Error("Failed to fetch world model");
  return res.json();
}

export async function fetchSpecialists(id: string): Promise<SpecialistOutput[]> {
  const res = await fetch(`${API_BASE}/decisions/${id}/agents`, { cache: "no-store" });
  if (!res.ok) throw new Error("Failed to fetch specialists");
  return res.json();
}

export async function fetchScenarios(id: string): Promise<Scenario[]> {
  const res = await fetch(`${API_BASE}/decisions/${id}/scenarios`, { cache: "no-store" });
  if (!res.ok) throw new Error("Failed to fetch scenarios");
  return res.json();
}

export async function fetchSensitivity(id: string): Promise<SensitivityAnalysis> {
  const res = await fetch(`${API_BASE}/decisions/${id}/sensitivity`, { cache: "no-store" });
  if (!res.ok) throw new Error("Failed to fetch sensitivity");
  return res.json();
}

export async function fetchVerification(id: string): Promise<VerificationStatus> {
  const res = await fetch(`${API_BASE}/decisions/${id}/verification`, { cache: "no-store" });
  if (!res.ok) throw new Error("Failed to fetch verification status");
  return res.json();
}

export async function fetchTrajectory(id: string): Promise<TrajectoryEntry[]> {
  const res = await fetch(`${API_BASE}/decisions/${id}/trajectory`, { cache: "no-store" });
  if (!res.ok) throw new Error("Failed to fetch trajectory");
  return res.json();
}

export async function fetchReport(id: string): Promise<DecisionReport> {
  const res = await fetch(`${API_BASE}/decisions/${id}/report`, { cache: "no-store" });
  if (!res.ok) throw new Error("Failed to fetch decision report");
  return res.json();
}

export async function fetchEvaluationResults(): Promise<FullEvaluationSummary> {
  const res = await fetch(`${API_BASE}/evaluation/results`, { cache: "no-store" });
  if (!res.ok) throw new Error("Failed to fetch evaluation results");
  return res.json();
}

export async function runEvaluationSuite(): Promise<FullEvaluationSummary> {
  const res = await fetch(`${API_BASE}/evaluation/run`, {
    method: "POST",
    cache: "no-store"
  });
  if (!res.ok) throw new Error("Failed to run evaluation suite");
  return res.json();
}
