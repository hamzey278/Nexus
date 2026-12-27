"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  LayoutDashboard,
  PlusCircle,
  Clock,
  ArrowRight,
  TrendingUp,
  AlertTriangle,
  CheckCircle2,
  FileText,
  Layers,
  Sparkles,
  Compass
} from "lucide-react";
import { Decision } from "@/types/nexus";
import { fetchDecisions } from "@/lib/api";
import { formatCurrency } from "@/lib/utils";

export default function DashboardPage() {
  const [decisions, setDecisions] = useState<Decision[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const router = useRouter();

  useEffect(() => {
    async function loadData() {
      try {
        setLoading(true);
        const data = await fetchDecisions();
        setDecisions(data);
      } catch (err: any) {
        console.error(err);
        setError("Could not reach the NEXUS API. Showing the sample decision only.");
        // Fallback default list if API is starting up
        setDecisions([
          {
            id: "dec_flagship_sharepoint",
            title: "Migrate Enterprise from Google Drive to SharePoint",
            description: "Should our organization migrate 2,500 employees from Google Drive to Microsoft SharePoint to consolidate under existing M365 E5 licensing?",
            objective: "Consolidate enterprise document storage and reduce duplicate licensing costs.",
            context: "We currently spend $420k/year on Google licenses. We already pay for M365 E5.",
            constraints: ["HIPAA & SOC2 compliant", "Zero unscheduled daytime downtime"],
            budget: 150000,
            timeline_months: 6,
            status: "pending",
            created_at: new Date().toISOString()
          }
        ]);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  return (
    <div className="space-y-8">
      {/* Top Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-800 pb-6">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold text-white tracking-tight flex items-center gap-2.5">
            <LayoutDashboard className="h-7 w-7 text-blue-500" />
            Decision Intelligence Dashboard
          </h1>
          <p className="text-sm text-slate-400 mt-1">
            Track, inspect, and evaluate multi-scenario agentic decision simulations.
          </p>
        </div>
        <Link
          href="/builder"
          className="px-4 py-2.5 rounded-lg bg-blue-600 hover:bg-blue-500 text-white text-sm font-semibold shadow-md shadow-blue-600/20 flex items-center gap-2 self-start sm:self-auto transition-colors"
        >
          <PlusCircle className="h-4 w-4" />
          New Decision Simulation
        </Link>
      </div>

      {error && (
        <div className="bg-amber-500/10 border border-amber-500/20 text-amber-300 p-4 rounded-lg text-xs flex items-center gap-2">
          <AlertTriangle className="h-4 w-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* Metrics Overview Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 space-y-2">
          <div className="flex items-center justify-between text-slate-400">
            <span className="text-xs font-medium uppercase tracking-wider">Simulations Evaluated</span>
            <Layers className="h-4 w-4 text-blue-400" />
          </div>
          <div className="text-2xl font-bold text-white">{decisions.length}</div>
          <p className="text-xs text-slate-500">Across enterprise & operational domains</p>
        </div>

        <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 space-y-2">
          <div className="flex items-center justify-between text-slate-400">
            <span className="text-xs font-medium uppercase tracking-wider">Scenarios per Decision</span>
            <TrendingUp className="h-4 w-4 text-cyan-400" />
          </div>
          <div className="text-2xl font-bold text-white">3 Paths</div>
          <p className="text-xs text-slate-500">Optimistic, Expected, Adverse</p>
        </div>

        <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 space-y-2">
          <div className="flex items-center justify-between text-slate-400">
            <span className="text-xs font-medium uppercase tracking-wider">Specialist Domains</span>
            <Sparkles className="h-4 w-4 text-amber-400" />
          </div>
          <div className="text-2xl font-bold text-white">6 Agents</div>
          <p className="text-xs text-slate-500">Ops, Econ, Human, Sec, Risk, Infra</p>
        </div>

        <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-5 space-y-2">
          <div className="flex items-center justify-between text-slate-400">
            <span className="text-xs font-medium uppercase tracking-wider">Verification Loop</span>
            <CheckCircle2 className="h-4 w-4 text-emerald-400" />
          </div>
          <div className="text-2xl font-bold text-emerald-400">Active</div>
          <p className="text-xs text-slate-500">Max 2 automated retry audits</p>
        </div>
      </div>

      {/* Flagship Highlight Card */}
      <div className="bg-gradient-to-r from-blue-950/40 via-slate-900/60 to-slate-900/40 border border-blue-900/50 rounded-xl p-6 relative overflow-hidden">
        <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
          <div className="space-y-2 max-w-2xl">
            <div className="flex items-center gap-2">
              <span className="px-2 py-0.5 rounded text-[11px] font-semibold bg-blue-500/20 text-blue-300 border border-blue-500/30">
                Flagship Case Ready
              </span>
              <span className="text-xs text-slate-400">Primary MVP Benchmark</span>
            </div>
            <h3 className="text-xl font-bold text-white">
              Migrate Enterprise from Google Drive to SharePoint
            </h3>
            <p className="text-xs text-slate-300">
              Complete multi-agent world model, Monte Carlo simulation milestones, sensitivity tornado ranking, and adversarial challenges already simulated.
            </p>
          </div>
          <button
            onClick={() => router.push("/analysis/dec_flagship_sharepoint")}
            className="px-5 py-2.5 rounded-lg bg-blue-600 hover:bg-blue-500 text-white text-sm font-medium flex items-center gap-2 shadow-lg shadow-blue-600/20 transition-colors whitespace-nowrap"
          >
            Open Decision Workspace
            <ArrowRight className="h-4 w-4" />
          </button>
        </div>
      </div>

      {/* Decision List */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-bold text-white flex items-center gap-2">
            <FileText className="h-4 w-4 text-slate-400" />
            Decision Simulations
          </h2>
          <span className="text-xs text-slate-400">{decisions.length} total</span>
        </div>

        <div className="grid grid-cols-1 gap-3">
          {decisions.map((dec) => (
            <div
              key={dec.id}
              onClick={() => router.push(`/analysis/${dec.id}`)}
              className="bg-slate-900/50 hover:bg-slate-900 border border-slate-800 hover:border-slate-700 rounded-xl p-5 transition-all cursor-pointer group flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4"
            >
              <div className="space-y-1.5 max-w-2xl">
                <div className="flex items-center gap-2.5">
                  <h3 className="text-base font-semibold text-white group-hover:text-blue-400 transition-colors">
                    {dec.title}
                  </h3>
                  <span
                    className={`px-2 py-0.5 rounded text-[10px] font-semibold border ${
                      dec.status === "completed"
                        ? "bg-emerald-500/10 text-emerald-400 border-emerald-500/20"
                        : "bg-amber-500/10 text-amber-400 border-amber-500/20"
                    }`}
                  >
                    {dec.status}
                  </span>
                </div>
                <p className="text-xs text-slate-300 line-clamp-2">{dec.description}</p>
                <div className="flex items-center gap-4 text-[11px] text-slate-400 pt-1">
                  {dec.budget != null && <span>Budget: {formatCurrency(dec.budget)}</span>}
                  {dec.timeline_months != null && <span>Timeline: {dec.timeline_months} mo</span>}
                  {dec.constraints && dec.constraints.length > 0 && (
                    <span>{dec.constraints.length} constraints</span>
                  )}
                </div>
              </div>

              <div className="flex items-center gap-3 self-end sm:self-center">
                <span className="text-xs font-medium text-blue-400 group-hover:translate-x-1 transition-transform flex items-center gap-1">
                  Inspect Analysis
                  <ArrowRight className="h-3.5 w-3.5" />
                </span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
