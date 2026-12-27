"use client";

import { useEffect, useState } from "react";
import {
  FlaskConical,
  TrendingUp,
  ShieldCheck,
  AlertTriangle,
  Clock,
  Sparkles,
  ArrowRight,
  CheckCircle2,
  RefreshCw,
  Loader2,
  Scale,
  FileCheck
} from "lucide-react";
import { FullEvaluationSummary } from "@/types/nexus";
import { fetchEvaluationResults, runEvaluationSuite } from "@/lib/api";

export default function EvaluationLabPage() {
  const [summary, setSummary] = useState<FullEvaluationSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [runningEval, setRunningEval] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadResults = async () => {
    try {
      setLoading(true);
      setError(null);
      const res = await fetchEvaluationResults();
      setSummary(res);
    } catch (err: any) {
      console.error(err);
      setError(err.message || "Failed to load evaluation results.");
    } finally {
      setLoading(false);
    }
  };

  const handleRunEvaluation = async () => {
    try {
      setRunningEval(true);
      setError(null);
      const res = await runEvaluationSuite();
      setSummary(res);
    } catch (err: any) {
      console.error(err);
      setError(err.message || "Failed to run benchmark suite.");
    } finally {
      setRunningEval(false);
    }
  };

  useEffect(() => {
    loadResults();
  }, []);

  return (
    <div className="space-y-8 pb-16">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-800 pb-6">
        <div>
          <div className="flex items-center gap-2">
            <span className="px-2.5 py-0.5 rounded text-[10px] font-bold uppercase bg-purple-500/10 text-purple-400 border border-purple-500/20">
              Empirical AI Benchmarking
            </span>
            <span className="text-xs text-slate-400">12 Complex Synthetic Cases</span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-bold text-white tracking-tight flex items-center gap-2.5 mt-1">
            <FlaskConical className="h-7 w-7 text-purple-400" />
            NEXUS vs. Single-Prompt Baseline Lab
          </h1>
          <p className="text-sm text-slate-400 mt-1">
            Head-to-head empirical comparison of Multi-Agent Orchestration against standard Single-Prompt LLM consultation.
          </p>
        </div>

        <button
          onClick={handleRunEvaluation}
          disabled={runningEval}
          className="px-5 py-2.5 rounded-lg bg-purple-600 hover:bg-purple-500 text-white font-semibold text-xs flex items-center gap-2 shadow-lg shadow-purple-600/20 transition-colors self-start sm:self-auto disabled:opacity-50"
        >
          {runningEval ? (
            <>
              <Loader2 className="h-4 w-4 animate-spin" />
              Benchmarking 12 Cases...
            </>
          ) : (
            <>
              <RefreshCw className="h-4 w-4" />
              Re-run Benchmark Suite
            </>
          )}
        </button>
      </div>

      {loading ? (
        <div className="flex flex-col items-center justify-center py-20 space-y-3">
          <Loader2 className="h-8 w-8 text-purple-400 animate-spin" />
          <p className="text-xs text-slate-400">Loading benchmark evaluation results...</p>
        </div>
      ) : error || !summary ? (
        <div className="bg-red-500/10 border border-red-500/20 text-red-300 p-6 rounded-xl text-center space-y-3">
          <AlertTriangle className="h-8 w-8 text-red-400 mx-auto" />
          <p className="text-xs">{error || "Could not retrieve evaluation results."}</p>
          <button
            onClick={loadResults}
            className="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-xs text-white rounded-lg"
          >
            Retry Loading
          </button>
        </div>
      ) : (
        <div className="space-y-8">
          {/* Executive Verdict Banner */}
          <div className="bg-gradient-to-r from-purple-950/40 via-slate-900/60 to-blue-950/40 border border-purple-800/40 rounded-xl p-6 space-y-2">
            <div className="flex items-center gap-2 text-xs font-bold text-purple-400 uppercase tracking-wider">
              <Scale className="h-4 w-4" />
              Executive Benchmark Summary
            </div>
            <p className="text-sm text-slate-200 leading-relaxed">
              {summary.summary_verdict}
            </p>
          </div>

          {/* 4 Metric Delta Cards */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {summary.comparative_metrics.map((m, idx) => {
              // Count metrics (e.g. unsupported claims) are not percentages
              const unit = m.metric_name.includes("(%)") ? "%" : "";
              return (
              <div key={idx} className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 space-y-2">
                <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider block">
                  {m.metric_name}
                </span>

                <div className="flex items-baseline justify-between pt-1">
                  <div className="space-y-0.5">
                    <div className="text-xs text-slate-500">NEXUS vs Baseline</div>
                    <div className="text-xl font-extrabold text-white">
                      {m.nexus_score}{unit} <span className="text-xs font-normal text-slate-400">vs {m.baseline_score}{unit}</span>
                    </div>
                  </div>

                  <span
                    className={`px-2 py-0.5 rounded text-xs font-bold ${
                      m.delta_percentage > 0
                        ? "bg-emerald-500/10 text-emerald-400 border border-emerald-500/20"
                        : "bg-cyan-500/10 text-cyan-400 border border-cyan-500/20"
                    }`}
                  >
                    {m.delta_percentage > 0 ? "+" : ""}{m.delta_percentage}%
                  </span>
                </div>

                <p className="text-[11px] text-slate-400 pt-1 leading-snug">{m.description}</p>
              </div>
              );
            })}
          </div>

          {/* Case by Case Breakdown Table */}
          <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-6 space-y-4">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <div>
                <h3 className="text-base font-bold text-white flex items-center gap-2">
                  <FileCheck className="h-5 w-5 text-blue-400" />
                  Benchmark Case Results Breakdown (12 Evaluated Decisions)
                </h3>
                <p className="text-xs text-slate-400">
                  Direct comparison across domain categories, failure mode discovery, and evidence grounding.
                </p>
              </div>
              <span className="text-xs font-mono text-slate-400">Run: {summary.eval_id}</span>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs text-slate-300">
                <thead className="bg-slate-950 text-slate-400 uppercase text-[10px] font-semibold border-b border-slate-800">
                  <tr>
                    <th className="py-3 px-3">Benchmark Decision Case</th>
                    <th className="py-3 px-3">Category</th>
                    <th className="py-3 px-3">Scenario Cov (NEXUS vs Base)</th>
                    <th className="py-3 px-3">Failure Detection (NEXUS vs Base)</th>
                    <th className="py-3 px-3">Grounding Score</th>
                    <th className="py-3 px-3">Key Qualitative Takeaway</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800">
                  {summary.case_results.map((r, idx) => (
                    <tr key={idx} className="hover:bg-slate-800/40 transition-colors">
                      <td className="py-3 px-3 font-semibold text-white max-w-xs">
                        <div>{r.case_title}</div>
                        <span className="text-[10px] text-slate-500 font-mono">{r.case_id}</span>
                      </td>
                      <td className="py-3 px-3 text-slate-400">{r.category}</td>
                      <td className="py-3 px-3 font-mono">
                        <span className="text-emerald-400 font-bold">{r.nexus_coverage}%</span>{" "}
                        <span className="text-slate-500">/ {r.baseline_coverage}%</span>
                      </td>
                      <td className="py-3 px-3 font-mono">
                        <span className="text-purple-400 font-bold">{r.nexus_failure_detection}%</span>{" "}
                        <span className="text-slate-500">/ {r.baseline_failure_detection}%</span>
                      </td>
                      <td className="py-3 px-3 font-mono text-cyan-400 font-bold">
                        {r.nexus_grounding}%
                      </td>
                      <td className="py-3 px-3 text-slate-300 max-w-sm leading-snug">
                        {r.qualitative_takeaway}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
