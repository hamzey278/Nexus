"use client";

import { useEffect, useState } from "react";
import { useParams, useSearchParams } from "next/navigation";
import {
  Compass,
  Layers,
  Users,
  Shield,
  TrendingUp,
  AlertTriangle,
  FileText,
  Sliders,
  CheckCircle2,
  Clock,
  ArrowRight,
  ShieldAlert,
  Loader2,
  RefreshCw,
  GitPullRequest,
  CheckSquare,
  Activity,
  Cpu,
  Zap,
  BarChart3,
  ExternalLink
} from "lucide-react";
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  Legend,
  CartesianGrid,
  BarChart,
  Bar,
  Cell
} from "recharts";
import {
  FullSimulationResponse,
  Decision,
  WorldModel,
  SpecialistOutput,
  Scenario,
  SimulationRun,
  SensitivityAnalysis,
  VerificationStatus,
  TrajectoryEntry,
  DecisionReport
} from "@/types/nexus";
import { simulateDecision, fetchDecision } from "@/lib/api";
import { formatCurrency, formatPercent } from "@/lib/utils";

export default function AnalysisWorkspacePage() {
  const params = useParams();
  const searchParams = useSearchParams();
  const decisionId = params?.id as string;

  const [activeTab, setActiveTab] = useState<
    "future_map" | "world_model" | "specialists" | "sensitivity" | "adversarial" | "trajectory" | "report"
  >("future_map");

  const [data, setData] = useState<FullSimulationResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [seed, setSeed] = useState(() => {
    const requested = parseInt(searchParams.get("seed") ?? "", 10);
    return Number.isNaN(requested) ? 42 : requested;
  });
  const [isReSimulating, setIsReSimulating] = useState(false);

  // Human sign-off checklist state in final report
  const [signOffChecked, setSignOffChecked] = useState({
    assumptionsReviewed: false,
    adversarialChallengesNoted: false,
    humanAuthorityAcknowledged: false
  });
  const [signedOff, setSignedOff] = useState(false);

  const loadSimulation = async (targetSeed: number = 42) => {
    try {
      setIsReSimulating(true);
      setError(null);
      const res = await simulateDecision(decisionId, targetSeed);
      setData(res);
      // A new analysis needs a new human review
      setSignOffChecked({
        assumptionsReviewed: false,
        adversarialChallengesNoted: false,
        humanAuthorityAcknowledged: false
      });
      setSignedOff(false);
    } catch (err: any) {
      console.error(err);
      setError(err.message || "Failed to load decision simulation.");
    } finally {
      setLoading(false);
      setIsReSimulating(false);
    }
  };

  useEffect(() => {
    if (decisionId) {
      loadSimulation(seed);
    }
  }, [decisionId]);

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[60vh] space-y-4">
        <Loader2 className="h-10 w-10 text-blue-500 animate-spin" />
        <div className="text-center space-y-1">
          <h3 className="text-lg font-bold text-white">Running NEXUS Multi-Agent Simulation</h3>
          <p className="text-xs text-slate-400">
            Synthesizing world model, specialist domain analyses, adversarial challenges, and Monte Carlo iterations...
          </p>
        </div>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="max-w-xl mx-auto my-12 bg-red-500/10 border border-red-500/20 rounded-xl p-6 text-center space-y-4">
        <ShieldAlert className="h-10 w-10 text-red-400 mx-auto" />
        <h3 className="text-lg font-bold text-white">Simulation Error</h3>
        <p className="text-xs text-red-300">{error || "Could not retrieve simulation data."}</p>
        <button
          onClick={() => loadSimulation(seed)}
          className="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-xs font-semibold text-white rounded-lg transition-colors"
        >
          Retry Simulation
        </button>
      </div>
    );
  }

  const { decision, world_model, specialist_outputs, scenarios, adversarial_review, simulation_runs, sensitivity_analysis, verification, report, trajectories } = data;

  // Format milestone data for Recharts
  const milestonesFor = (scenario: string) =>
    simulation_runs.find((r) => r.scenario === scenario)?.timeline_milestones ?? [];
  const chartSeries = [
    { key: "Optimistic", milestones: milestonesFor("optimistic") },
    { key: "Expected", milestones: milestonesFor("expected") },
    { key: "Adverse", milestones: milestonesFor("adverse") }
  ];
  const chartMonths = Array.from(
    new Set(chartSeries.flatMap((s) => s.milestones.map((m) => m.month)))
  ).sort((a, b) => a - b);
  const milestoneChartData = [0, ...chartMonths].map((month) => {
    const point: Record<string, string | number | undefined> = { month: `M${month}` };
    chartSeries.forEach(({ key, milestones }) => {
      const milestone = milestones.find((m) => m.month === month);
      point[`${key}_Cost`] = month === 0 ? 0 : milestone && milestone.cumulative_cost_usd / 1000;
      point[`${key}_Prod`] = month === 0 ? 100 : milestone?.productivity_index;
    });
    return point;
  });

  // Sensitivity Bar chart data
  const sensitivityChartData = sensitivity_analysis.results.map((item) => ({
    name: item.variable_display_name,
    influence: item.influence_score * 100,
    low_change: item.low_outcome_change,
    high_change: item.high_outcome_change
  }));

  return (
    <div className="space-y-6 pb-16">
      {/* Workspace Header */}
      <div className="bg-slate-900/80 border border-slate-800 rounded-xl p-6 space-y-4">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
          <div className="space-y-1 max-w-3xl">
            <div className="flex items-center gap-2">
              <span className="px-2.5 py-0.5 rounded text-[11px] font-semibold bg-blue-500/10 text-blue-400 border border-blue-500/20">
                Decision Intelligence Analysis
              </span>
              <span className="text-xs text-slate-400">ID: {decision.id}</span>
            </div>
            <h1 className="text-2xl font-bold text-white tracking-tight">{decision.title}</h1>
            <p className="text-xs text-slate-300 leading-relaxed">{decision.description}</p>
          </div>

          <div className="flex items-center gap-3 self-start lg:self-center">
            <div className="flex items-center gap-2 bg-slate-950 border border-slate-800 rounded-lg px-3 py-1.5 text-xs text-slate-300">
              <Sliders className="h-3.5 w-3.5 text-purple-400" />
              <span>Seed:</span>
              <input
                type="number"
                value={seed}
                onChange={(e) => setSeed(Number(e.target.value))}
                className="w-14 bg-slate-900 border border-slate-700 rounded px-1.5 py-0.5 text-center text-xs text-white focus:outline-none"
              />
            </div>
            <button
              onClick={() => loadSimulation(seed)}
              disabled={isReSimulating}
              className="px-3.5 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-lg text-xs font-semibold flex items-center gap-1.5 shadow-sm transition-colors disabled:opacity-50"
            >
              <RefreshCw className={`h-3.5 w-3.5 ${isReSimulating ? "animate-spin" : ""}`} />
              Re-Simulate
            </button>
          </div>
        </div>

        {/* Workspace Tab Navigation */}
        <div className="flex items-center space-x-1 border-t border-slate-800 pt-4 overflow-x-auto">
          {[
            { id: "future_map", label: "Future Map (3 Scenarios)", icon: TrendingUp },
            { id: "world_model", label: "World Model", icon: Layers },
            { id: "specialists", label: `Specialists (${specialist_outputs.length})`, icon: Users },
            { id: "sensitivity", label: "Sensitivity Matrix", icon: BarChart3 },
            { id: "adversarial", label: "Red-Team Review", icon: AlertTriangle },
            { id: "trajectory", label: "Agent Trace", icon: Activity },
            { id: "report", label: "Executive Report", icon: FileText }
          ].map((tab) => {
            const Icon = tab.icon;
            const isActive = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id as any)}
                className={`px-3.5 py-2 rounded-lg text-xs font-medium flex items-center gap-2 whitespace-nowrap transition-all ${
                  isActive
                    ? "bg-blue-600 text-white shadow-sm font-semibold"
                    : "text-slate-400 hover:text-slate-200 hover:bg-slate-800/60"
                }`}
              >
                <Icon className="h-3.5 w-3.5" />
                {tab.label}
              </button>
            );
          })}
        </div>
      </div>

      {/* TAB 1: FUTURE MAP (3 SCENARIOS) */}
      {activeTab === "future_map" && (
        <div className="space-y-6">
          {/* 3 Scenario Cards Side-by-Side */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
            {scenarios.map((sc, idx) => {
              const isOpt = sc.scenario_type === "optimistic";
              const isAdv = sc.scenario_type === "adverse";
              const simRun = simulation_runs.find((r) => r.scenario === sc.scenario_type);

              return (
                <div
                  key={idx}
                  className={`rounded-xl border p-5 space-y-4 flex flex-col justify-between ${
                    isOpt
                      ? "bg-emerald-950/20 border-emerald-500/30"
                      : isAdv
                      ? "bg-rose-950/20 border-rose-500/30"
                      : "bg-blue-950/20 border-blue-500/30"
                  }`}
                >
                  <div className="space-y-3">
                    <div className="flex items-center justify-between">
                      <span
                        className={`px-2.5 py-0.5 rounded text-[10px] font-bold uppercase tracking-wider ${
                          isOpt
                            ? "bg-emerald-500/20 text-emerald-400 border border-emerald-500/30"
                            : isAdv
                            ? "bg-rose-500/20 text-rose-400 border border-rose-500/30"
                            : "bg-blue-500/20 text-blue-400 border border-blue-500/30"
                        }`}
                      >
                        {sc.scenario_type} Scenario
                      </span>
                      <span className="text-xs text-slate-400 font-mono">
                        Heuristic Score: {sc.heuristic_score}%
                      </span>
                    </div>

                    <h3 className="text-base font-bold text-white">{sc.title}</h3>
                    <p className="text-xs text-slate-300 leading-relaxed">{sc.narrative}</p>

                    {/* Key Triggers */}
                    <div className="space-y-1 pt-1">
                      <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider block">
                        Triggers & Conditions:
                      </span>
                      <ul className="text-xs text-slate-300 list-disc list-inside space-y-0.5">
                        {sc.triggers.map((trig, tIdx) => (
                          <li key={tIdx} className="leading-snug">{trig}</li>
                        ))}
                      </ul>
                    </div>
                  </div>

                  {/* Quantitative Simulation Summary */}
                  {simRun && (
                    <div className="bg-slate-950/60 border border-slate-800 rounded-lg p-3 space-y-2 mt-4 text-xs">
                      <div className="flex items-center justify-between text-slate-400">
                        <span>Simulated Mean Cost:</span>
                        <span className="font-semibold text-white">
                          {formatCurrency(simRun.outcomes.cumulative_cost_usd?.mean)}
                        </span>
                      </div>
                      <div className="flex items-center justify-between text-slate-400">
                        <span>User Adoption (Mean):</span>
                        <span className="font-semibold text-white">
                          {formatPercent(simRun.outcomes.user_adoption_pct?.mean)}
                        </span>
                      </div>
                      <div className="flex items-center justify-between text-slate-400">
                        <span>Composite Risk Score:</span>
                        <span
                          className={`font-bold ${
                            simRun.risk_score > 50 ? "text-rose-400" : "text-emerald-400"
                          }`}
                        >
                          {simRun.risk_score} / 100
                        </span>
                      </div>
                    </div>
                  )}
                </div>
              );
            })}
          </div>

          {/* Recharts Milestone Curves */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Cumulative Cost Projection */}
            <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 space-y-3">
              <div className="flex items-center justify-between">
                <h4 className="text-sm font-bold text-white flex items-center gap-2">
                  <TrendingUp className="h-4 w-4 text-cyan-400" />
                  Simulated Cumulative Cost Over Time ($k)
                </h4>
                <span className="text-[10px] text-slate-400">Monte Carlo 500 Runs</span>
              </div>
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={milestoneChartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                    <XAxis dataKey="month" stroke="#94a3b8" />
                    <YAxis stroke="#94a3b8" />
                    <Tooltip contentStyle={{ backgroundColor: "#0f172a", borderColor: "#334155", fontSize: "12px" }} />
                    <Legend wrapperStyle={{ fontSize: "12px" }} />
                    <Line type="monotone" dataKey="Optimistic_Cost" stroke="#10b981" strokeWidth={2} name="Optimistic ($k)" />
                    <Line type="monotone" dataKey="Expected_Cost" stroke="#3b82f6" strokeWidth={2} name="Expected ($k)" />
                    <Line type="monotone" dataKey="Adverse_Cost" stroke="#f43f5e" strokeWidth={2} name="Adverse ($k)" />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Productivity Index Projection */}
            <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 space-y-3">
              <div className="flex items-center justify-between">
                <h4 className="text-sm font-bold text-white flex items-center gap-2">
                  <Activity className="h-4 w-4 text-emerald-400" />
                  Productivity Index (100 = Baseline)
                </h4>
                <span className="text-[10px] text-slate-400">Change Curve Modeling</span>
              </div>
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={milestoneChartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                    <XAxis dataKey="month" stroke="#94a3b8" />
                    <YAxis stroke="#94a3b8" />
                    <Tooltip contentStyle={{ backgroundColor: "#0f172a", borderColor: "#334155", fontSize: "12px" }} />
                    <Legend wrapperStyle={{ fontSize: "12px" }} />
                    <Line type="monotone" dataKey="Optimistic_Prod" stroke="#10b981" strokeWidth={2} name="Optimistic (Pts)" />
                    <Line type="monotone" dataKey="Expected_Prod" stroke="#3b82f6" strokeWidth={2} name="Expected (Pts)" />
                    <Line type="monotone" dataKey="Adverse_Prod" stroke="#f43f5e" strokeWidth={2} name="Adverse (Pts)" />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* TAB 2: WORLD MODEL */}
      {activeTab === "world_model" && (
        <div className="space-y-6">
          {/* Facts vs Assumptions vs Unknowns */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
            <div className="bg-slate-900/50 border border-emerald-900/40 rounded-xl p-5 space-y-3">
              <div className="flex items-center gap-2 text-emerald-400 font-bold text-xs uppercase tracking-wider">
                <CheckCircle2 className="h-4 w-4" />
                Grounded Facts ({world_model.facts.length})
              </div>
              <ul className="space-y-2 text-xs text-slate-300">
                {world_model.facts.map((fact, idx) => (
                  <li key={idx} className="bg-slate-950 p-2.5 rounded-lg border border-slate-800/80">
                    {fact}
                  </li>
                ))}
              </ul>
            </div>

            <div className="bg-slate-900/50 border border-amber-900/40 rounded-xl p-5 space-y-3">
              <div className="flex items-center gap-2 text-amber-400 font-bold text-xs uppercase tracking-wider">
                <AlertTriangle className="h-4 w-4" />
                Explicit Assumptions ({world_model.assumptions.length})
              </div>
              <ul className="space-y-2 text-xs text-slate-300">
                {world_model.assumptions.map((assump) => (
                  <li key={assump.id} className="bg-slate-950 p-2.5 rounded-lg border border-slate-800/80 space-y-1">
                    <div className="flex items-center justify-between text-[10px] text-amber-400">
                      <span>{assump.id}</span>
                      <span>Confidence: {Math.round(assump.confidence * 100)}%</span>
                    </div>
                    <p>{assump.text}</p>
                  </li>
                ))}
              </ul>
            </div>

            <div className="bg-slate-900/50 border border-purple-900/40 rounded-xl p-5 space-y-3">
              <div className="flex items-center gap-2 text-purple-400 font-bold text-xs uppercase tracking-wider">
                <ShieldAlert className="h-4 w-4" />
                Identified Unknowns ({world_model.unknowns.length + world_model.uncertainties.length})
              </div>
              <ul className="space-y-2 text-xs text-slate-300">
                {world_model.unknowns.map((unknown, idx) => (
                  <li key={`unknown-${idx}`} className="bg-slate-950 p-2.5 rounded-lg border border-slate-800/80">
                    {unknown}
                  </li>
                ))}
                {world_model.uncertainties.map((unc) => (
                  <li key={unc.id} className="bg-slate-950 p-2.5 rounded-lg border border-slate-800/80 space-y-1">
                    <div className="text-[10px] text-purple-400 font-semibold">{unc.id}</div>
                    <p>{unc.text}</p>
                    <span className="text-[10px] text-slate-400 block">{unc.impact}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>

          {/* Variables Table */}
          <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 space-y-4">
            <h3 className="text-sm font-bold text-white flex items-center gap-2">
              <Sliders className="h-4 w-4 text-blue-400" />
              Dynamic Simulation Variables & Parameter Bounds
            </h3>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs text-slate-300">
                <thead className="bg-slate-950 text-slate-400 uppercase text-[10px] font-semibold border-b border-slate-800">
                  <tr>
                    <th className="py-2.5 px-3">Variable Name</th>
                    <th className="py-2.5 px-3">Base Value</th>
                    <th className="py-2.5 px-3">Min / Max Range</th>
                    <th className="py-2.5 px-3">Unit</th>
                    <th className="py-2.5 px-3">Type</th>
                    <th className="py-2.5 px-3">Description</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800">
                  {world_model.variables.map((v, idx) => (
                    <tr key={idx} className="hover:bg-slate-800/40 transition-colors">
                      <td className="py-2.5 px-3 font-semibold text-white">{v.display_name}</td>
                      <td className="py-2.5 px-3 text-cyan-400 font-mono">{v.base_val}</td>
                      <td className="py-2.5 px-3 font-mono text-slate-400">
                        [{v.min_val} - {v.max_val}]
                      </td>
                      <td className="py-2.5 px-3 text-slate-400">{v.unit}</td>
                      <td className="py-2.5 px-3">
                        <span className="px-1.5 py-0.5 rounded text-[10px] bg-blue-500/10 text-blue-400 border border-blue-500/20">
                          {v.is_stochastic ? "Stochastic (Gaussian)" : "Deterministic"}
                        </span>
                      </td>
                      <td className="py-2.5 px-3 text-slate-400">{v.description}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* TAB 3: SPECIALISTS */}
      {activeTab === "specialists" && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
            {specialist_outputs.map((spec, idx) => (
              <div key={idx} className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 space-y-4">
                <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                  <div className="space-y-0.5">
                    <span className="text-[10px] font-semibold text-blue-400 uppercase tracking-wider">
                      Specialist Domain
                    </span>
                    <h3 className="text-base font-bold text-white capitalize">
                      {spec.domain.replace("_", " ")}
                    </h3>
                  </div>
                  <div className="text-right">
                    <span className="text-[10px] text-slate-400 block">Domain Confidence</span>
                    <span className="text-sm font-bold text-emerald-400">
                      {Math.round(spec.confidence_score * 100)}%
                    </span>
                  </div>
                </div>

                <p className="text-xs text-slate-400 italic">
                  Selection Rationale: {spec.selection_reason}
                </p>

                {/* Findings */}
                <div className="space-y-2">
                  <span className="text-xs font-semibold text-slate-300 uppercase tracking-wider block">
                    Core Findings:
                  </span>
                  <ul className="space-y-1.5 text-xs text-slate-300">
                    {spec.findings.map((f, fIdx) => (
                      <li key={fIdx} className="bg-slate-950 p-2.5 rounded-lg border border-slate-800">
                        <div className="font-medium text-white">{f.finding}</div>
                        <div className="text-[11px] text-cyan-400 mt-0.5">{f.impact}</div>
                      </li>
                    ))}
                  </ul>
                </div>

                {/* Failure Modes */}
                {spec.failure_modes.length > 0 && (
                  <div className="space-y-2 pt-2 border-t border-slate-800">
                    <span className="text-xs font-semibold text-rose-400 uppercase tracking-wider flex items-center gap-1.5">
                      <AlertTriangle className="h-3.5 w-3.5" />
                      Critical Failure Mode & Mitigation:
                    </span>
                    {spec.failure_modes.map((fm, fmIdx) => (
                      <div key={fmIdx} className="bg-rose-950/20 border border-rose-500/20 p-2.5 rounded-lg space-y-1 text-xs">
                        <div className="font-bold text-rose-300">{fm.mode}</div>
                        <p className="text-slate-300">
                          <strong className="text-rose-400">Trigger:</strong> {fm.trigger}
                        </p>
                        <p className="text-slate-300">
                          <strong className="text-emerald-400">Mitigation:</strong> {fm.mitigation}
                        </p>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* TAB 4: SENSITIVITY MATRIX */}
      {activeTab === "sensitivity" && (
        <div className="space-y-6">
          <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-slate-800 pb-3">
              <div>
                <h3 className="text-base font-bold text-white flex items-center gap-2">
                  <BarChart3 className="h-5 w-5 text-purple-400" />
                  Parameter Sensitivity & Outcome Elasticity Ranking
                </h3>
                <p className="text-xs text-slate-400">
                  Calculated from One-at-a-Time (OAT) parameter perturbation across Monte Carlo simulation iterations.
                </p>
              </div>
              <span className="px-3 py-1 rounded bg-purple-500/10 text-purple-400 border border-purple-500/20 text-xs font-semibold self-start sm:self-auto">
                Top Driver: {sensitivity_analysis.most_influential_variable}
              </span>
            </div>

            {/* Tornado Chart */}
            <div className="h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={sensitivityChartData} layout="vertical">
                  <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                  <XAxis type="number" domain={[0, 100]} stroke="#94a3b8" />
                  <YAxis type="category" dataKey="name" stroke="#94a3b8" width={180} tick={{ fontSize: 11 }} />
                  <Tooltip contentStyle={{ backgroundColor: "#0f172a", borderColor: "#334155", fontSize: "12px" }} />
                  <Bar dataKey="influence" name="Normalized Influence Score (%)" fill="#8b5cf6" radius={[0, 4, 4, 0]}>
                    {sensitivityChartData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={index === 0 ? "#a855f7" : "#6366f1"} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Detailed Sensitivity Table */}
          <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 space-y-3">
            <h4 className="text-xs font-bold uppercase tracking-wider text-slate-400">
              Variable Perturbation Impact Table
            </h4>
            <div className="space-y-3">
              {sensitivity_analysis.results.map((item) => (
                <div key={item.rank} className="bg-slate-950 border border-slate-800 rounded-lg p-4 space-y-2">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <span className="h-5 w-5 rounded bg-purple-500/20 text-purple-300 text-xs font-bold flex items-center justify-center">
                        {item.rank}
                      </span>
                      <h4 className="text-sm font-bold text-white">{item.variable_display_name}</h4>
                    </div>
                    <span className="text-xs font-bold text-purple-400">
                      Influence Score: {(item.influence_score * 100).toFixed(0)}%
                    </span>
                  </div>
                  <p className="text-xs text-slate-300">{item.explanation}</p>
                  <div className="flex items-center gap-4 text-[11px] text-slate-400 font-mono">
                    <span>Baseline: {item.baseline_value} {item.unit}</span>
                    <span>Low Bound: {item.low_value} {item.unit} ({item.low_outcome_change > 0 ? "+" : ""}{item.low_outcome_change}%)</span>
                    <span>High Bound: {item.high_value} {item.unit} ({item.high_outcome_change > 0 ? "+" : ""}{item.high_outcome_change}%)</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* TAB 5: ADVERSARIAL RED TEAM */}
      {activeTab === "adversarial" && (
        <div className="space-y-6">
          <div className="bg-slate-900/60 border border-rose-900/40 rounded-xl p-6 space-y-4">
            <div className="flex items-center gap-2 text-rose-400 font-bold text-sm uppercase tracking-wider">
              <AlertTriangle className="h-5 w-5" />
              Adversarial Red-Team Stress-Test Room
            </div>
            <p className="text-xs text-slate-300">
              The adversarial agent systematically probes blindspots, challenges consensus overconfidence, and surfaces unaddressed causal dependencies.
            </p>

            <div className="space-y-4 pt-2">
              {adversarial_review.challenges.map((ch, idx) => (
                <div key={idx} className="bg-slate-950 border border-slate-800 rounded-lg p-4 space-y-3">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-bold text-amber-400">
                      Target: {ch.target_assumption_or_consensus}
                    </span>
                    <span
                      className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase ${
                        ch.severity === "critical"
                          ? "bg-rose-500/20 text-rose-400 border border-rose-500/30"
                          : "bg-amber-500/20 text-amber-400 border border-amber-500/30"
                      }`}
                    >
                      {ch.severity} Severity
                    </span>
                  </div>

                  <p className="text-xs text-white leading-relaxed">
                    <strong className="text-rose-400">Challenge: </strong>
                    {ch.challenge}
                  </p>

                  <div className="bg-slate-900/80 rounded p-2.5 text-[11px] text-slate-300 space-y-1">
                    <div>
                      <strong className="text-cyan-400">Counter-Evidence: </strong>
                      {ch.evidence_or_counterexample}
                    </div>
                    <div>
                      <strong className="text-emerald-400">Recommended Action: </strong>
                      {ch.recommended_revision}
                    </div>
                  </div>
                </div>
              ))}
            </div>

            {adversarial_review.missing_factors.length > 0 && (
              <div className="pt-4 border-t border-slate-800 space-y-2">
                <span className="text-xs font-bold uppercase tracking-wider text-slate-400">
                  Critical Missing Factors Surfaced by Red Team:
                </span>
                <ul className="text-xs text-slate-300 space-y-1.5 list-disc list-inside">
                  {adversarial_review.missing_factors.map((mf, mfIdx) => (
                    <li key={mfIdx}>{mf}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        </div>
      )}

      {/* TAB 6: AGENT TRAJECTORY */}
      {activeTab === "trajectory" && (
        <div className="space-y-6">
          <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 space-y-4">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <div>
                <h3 className="text-base font-bold text-white flex items-center gap-2">
                  <Activity className="h-5 w-5 text-cyan-400" />
                  Agent Execution Trajectory & Audit Trail
                </h3>
                <p className="text-xs text-slate-400">
                  Full step-by-step audit record. API keys and sensitive tokens are strictly scrubbed.
                </p>
              </div>
              <span className="text-xs text-slate-400">{trajectories.length} steps recorded</span>
            </div>

            <div className="space-y-3">
              {trajectories.map((entry, idx) => (
                <div key={entry.id} className="bg-slate-950 border border-slate-800 rounded-lg p-4 space-y-2.5">
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-1">
                    <div className="flex items-center gap-2">
                      <span className="text-xs font-mono font-semibold text-blue-400">
                        #{idx + 1}
                      </span>
                      <h4 className="text-sm font-bold text-white">{entry.agent_name}</h4>
                      <span className="px-1.5 py-0.5 rounded text-[10px] bg-slate-800 text-slate-400 font-mono">
                        {entry.agent_type}
                      </span>
                    </div>
                    <div className="flex items-center gap-3 text-xs text-slate-400 font-mono">
                      <span>{entry.execution_time_ms} ms</span>
                      <span className="text-emerald-400 font-semibold">{entry.status}</span>
                    </div>
                  </div>

                  <p className="text-xs text-slate-300 bg-slate-900/60 p-2.5 rounded border border-slate-800/80">
                    <strong className="text-slate-400">Reasoning Summary: </strong>
                    {entry.reasoning_summary}
                  </p>

                  {entry.evidence_references && entry.evidence_references.length > 0 && (
                    <div className="text-[11px] text-slate-400 flex items-center gap-2">
                      <span>Evidence:</span>
                      <span className="text-slate-300">{entry.evidence_references.join(" • ")}</span>
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* TAB 7: EXECUTIVE REPORT */}
      {activeTab === "report" && (
        <div className="space-y-6">
          <div className="bg-slate-900/80 border border-slate-800 rounded-xl p-6 space-y-6">
            <div className="border-b border-slate-800 pb-4 space-y-2">
              <div className="flex items-center gap-2">
                <span className="px-2.5 py-0.5 rounded text-[10px] font-bold uppercase bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                  {verification.verified ? "Verified" : "Unverified"} Executive Intelligence Report
                </span>
                <span className="text-xs text-slate-400">Verification Confidence: {Math.round(verification.confidence * 100)}%</span>
              </div>
              <h2 className="text-xl font-bold text-white">{report.title}</h2>
            </div>

            {/* Executive Summary */}
            <div className="space-y-2">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-400">
                Executive Synthesis & Probabilistic Outcome
              </h3>
              <p className="text-sm text-slate-200 leading-relaxed bg-slate-950 p-4 rounded-lg border border-slate-800">
                {report.executive_summary}
              </p>
            </div>

            {/* Recommendations */}
            <div className="space-y-2">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-400">
                Strategic Recommendations
              </h3>
              <div className="bg-slate-950 p-4 rounded-lg border border-slate-800 text-xs text-slate-200 whitespace-pre-line leading-relaxed">
                {report.synthesis_recommendation}
              </div>
            </div>

            {/* Uncertainty & Governance Notice */}
            <div className="bg-blue-950/30 border border-blue-500/30 rounded-lg p-4 space-y-2">
              <div className="flex items-center gap-2 text-xs font-bold text-blue-400 uppercase tracking-wider">
                <Shield className="h-4 w-4" />
                Human Review & Boundary Notice
              </div>
              <p className="text-xs text-slate-300 leading-relaxed">
                {report.human_review_notice}
              </p>
            </div>

            {/* Human Sign-Off Checklist */}
            <div className="bg-slate-950 border border-slate-800 rounded-xl p-5 space-y-4">
              <h3 className="text-sm font-bold text-white flex items-center gap-2">
                <CheckSquare className="h-4 w-4 text-emerald-400" />
                Executive Sign-Off & Human Authority Confirmation
              </h3>
              <div className="space-y-2.5 text-xs text-slate-300">
                <label className="flex items-center gap-3 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={signOffChecked.assumptionsReviewed}
                    onChange={(e) =>
                      setSignOffChecked({ ...signOffChecked, assumptionsReviewed: e.target.checked })
                    }
                    className="h-4 w-4 rounded border-slate-700 bg-slate-900 text-blue-600 focus:ring-0"
                  />
                  <span>I have reviewed the explicit assumptions and uncertainty bounds in the World Model.</span>
                </label>

                <label className="flex items-center gap-3 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={signOffChecked.adversarialChallengesNoted}
                    onChange={(e) =>
                      setSignOffChecked({
                        ...signOffChecked,
                        adversarialChallengesNoted: e.target.checked
                      })
                    }
                    className="h-4 w-4 rounded border-slate-700 bg-slate-900 text-blue-600 focus:ring-0"
                  />
                  <span>I have evaluated the red-team failure modes regarding user inertia and permission mapping.</span>
                </label>

                <label className="flex items-center gap-3 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={signOffChecked.humanAuthorityAcknowledged}
                    onChange={(e) =>
                      setSignOffChecked({
                        ...signOffChecked,
                        humanAuthorityAcknowledged: e.target.checked
                      })
                    }
                    className="h-4 w-4 rounded border-slate-700 bg-slate-900 text-blue-600 focus:ring-0"
                  />
                  <span>I acknowledge that final strategic and operational responsibility remains with human leadership.</span>
                </label>
              </div>

              <div className="pt-2">
                <button
                  onClick={() => setSignedOff(true)}
                  disabled={
                    signedOff ||
                    !signOffChecked.assumptionsReviewed ||
                    !signOffChecked.adversarialChallengesNoted ||
                    !signOffChecked.humanAuthorityAcknowledged
                  }
                  className="px-5 py-2.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 disabled:opacity-40 text-white font-semibold text-xs transition-colors flex items-center gap-2"
                >
                  <CheckCircle2 className="h-4 w-4" />
                  {signedOff ? "Analysis Signed Off (this session)" : "Sign Off Decision Analysis"}
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
