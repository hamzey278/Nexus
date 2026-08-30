"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  Compass,
  ArrowRight,
  ShieldCheck,
  Cpu,
  Layers,
  GitBranch,
  Search,
  Scale,
  CheckCircle2,
  AlertTriangle,
  Play
} from "lucide-react";

export default function LandingPage() {
  const router = useRouter();

  const handleLaunchSample = () => {
    router.push("/analysis/dec_flagship_sharepoint");
  };

  return (
    <div className="space-y-20 pb-12">
      {/* Hero Section */}
      <section className="text-center space-y-6 pt-8 max-w-4xl mx-auto">
        <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-blue-500/10 border border-blue-500/20 text-blue-400 text-xs font-semibold uppercase tracking-wider">
          <Scale className="h-3.5 w-3.5" />
          Agentic Decision Intelligence
        </div>

        <h1 className="text-4xl sm:text-6xl font-extrabold tracking-tight text-white leading-tight">
          See the consequences{" "}
          <span className="text-transparent bg-clip-text bg-gradient-to-r from-blue-400 via-cyan-400 to-indigo-400">
            before they happen.
          </span>
        </h1>

        <p className="text-lg sm:text-xl text-slate-300 max-w-2xl mx-auto font-normal leading-relaxed">
          NEXUS transforms complex organizational decisions into structured world models, runs specialist domain analysis, generates competing future scenarios, red-teams consensus, and simulates outcomes with deterministic reproducibility.
        </p>

        <div className="flex flex-col sm:flex-row items-center justify-center gap-4 pt-4">
          <Link
            href="/builder"
            className="w-full sm:w-auto px-8 py-3.5 rounded-lg bg-blue-600 hover:bg-blue-500 text-white font-semibold shadow-lg shadow-blue-600/25 flex items-center justify-center gap-2 transition-all hover:gap-3"
          >
            Simulate a Decision
            <ArrowRight className="h-4 w-4" />
          </Link>
          <button
            onClick={handleLaunchSample}
            className="w-full sm:w-auto px-8 py-3.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-slate-200 font-semibold border border-slate-700/80 flex items-center justify-center gap-2 transition-colors"
          >
            <Play className="h-4 w-4 text-cyan-400 fill-cyan-400" />
            Launch Flagship Demo (Drive → SharePoint)
          </button>
        </div>

        {/* Guardrail Disclaimer */}
        <div className="pt-4 flex items-center justify-center gap-2 text-xs text-slate-400">
          <ShieldCheck className="h-4 w-4 text-emerald-400" />
          <span>Decision support system • No automated consequential execution • Human review required</span>
        </div>
      </section>

      {/* Flagship Decision Banner */}
      <section className="bg-gradient-to-b from-slate-900 to-slate-950 border border-slate-800 rounded-2xl p-6 sm:p-8 relative overflow-hidden shadow-2xl">
        <div className="absolute top-0 right-0 w-96 h-96 bg-blue-500/5 rounded-full blur-3xl -z-10" />
        <div className="flex flex-col lg:flex-row items-start lg:items-center justify-between gap-6">
          <div className="space-y-3 max-w-2xl">
            <div className="flex items-center gap-2">
              <span className="px-2.5 py-0.5 rounded text-xs font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                Primary MVP Scenario
              </span>
              <span className="text-xs text-slate-400">Enterprise IT Modernization</span>
            </div>
            <h2 className="text-2xl font-bold text-white">
              "Should our organization migrate from Google Drive to SharePoint?"
            </h2>
            <p className="text-sm text-slate-300">
              Evaluate 2,500 employees, $420k in direct license savings vs. permission mapping risks, 1,200 Google Apps Scripts, and user muscle-memory change friction.
            </p>
          </div>
          <button
            onClick={handleLaunchSample}
            className="px-6 py-3 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white font-medium flex items-center gap-2 shadow-lg shadow-cyan-600/20 transition-colors whitespace-nowrap"
          >
            Explore Full Simulation
            <ArrowRight className="h-4 w-4" />
          </button>
        </div>
      </section>

      {/* Core 3 Questions: What, How, Why Trust */}
      <section className="grid grid-cols-1 md:grid-cols-3 gap-8">
        <div className="bg-slate-900/60 border border-slate-800/80 rounded-xl p-6 space-y-4 hover:border-slate-700 transition-colors">
          <div className="h-10 w-10 rounded-lg bg-blue-500/10 border border-blue-500/20 flex items-center justify-center text-blue-400">
            <Layers className="h-5 w-5" />
          </div>
          <h3 className="text-lg font-bold text-white">What is NEXUS?</h3>
          <p className="text-sm text-slate-300 leading-relaxed">
            NEXUS is an agentic decision-intelligence platform built for executives and managers evaluating complex strategic, operational, and technical choices. It replaces subjective guessing with structured multi-perspective modeling.
          </p>
        </div>

        <div className="bg-slate-900/60 border border-slate-800/80 rounded-xl p-6 space-y-4 hover:border-slate-700 transition-colors">
          <div className="h-10 w-10 rounded-lg bg-cyan-500/10 border border-cyan-500/20 flex items-center justify-center text-cyan-400">
            <GitBranch className="h-5 w-5" />
          </div>
          <h3 className="text-lg font-bold text-white">How does it work?</h3>
          <p className="text-sm text-slate-300 leading-relaxed">
            A 10-step multi-agent pipeline extracts a formal world model, selects domain specialists, synthesizes 3 competing future paths, deploys an adversarial red team, executes Monte Carlo simulations, and audits for contradictions.
          </p>
        </div>

        <div className="bg-slate-900/60 border border-slate-800/80 rounded-xl p-6 space-y-4 hover:border-slate-700 transition-colors">
          <div className="h-10 w-10 rounded-lg bg-emerald-500/10 border border-emerald-500/20 flex items-center justify-center text-emerald-400">
            <ShieldCheck className="h-5 w-5" />
          </div>
          <h3 className="text-lg font-bold text-white">Why should you trust it?</h3>
          <p className="text-sm text-slate-300 leading-relaxed">
            NEXUS does not claim certainty. It uses explicit mathematical simulation rules, seed-based reproducibility, clear heuristic labels, and transparent verification checks that catch unsupported claims and consensus bias.
          </p>
        </div>
      </section>

      {/* 10-Step Workflow Architecture */}
      <section className="space-y-8">
        <div className="text-center space-y-2">
          <h2 className="text-2xl sm:text-3xl font-bold text-white">The NEXUS Agentic Architecture</h2>
          <p className="text-sm text-slate-400 max-w-xl mx-auto">
            From raw organizational context to verified, red-teamed decision intelligence.
          </p>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-5 gap-3">
          {[
            { step: "01", name: "World Builder", desc: "Facts vs Assumptions" },
            { step: "02", name: "Agent Selector", desc: "Explainable Selection" },
            { step: "03", name: "Specialists", desc: "6 Domain Angles" },
            { step: "04", name: "Scenarios", desc: "Optimistic / Expected / Adverse" },
            { step: "05", name: "Adversarial", desc: "Red Team Consensus" },
            { step: "06", name: "Simulation", desc: "Deterministic Monte Carlo" },
            { step: "07", name: "Verification", desc: "Contradiction Audit Loop" },
            { step: "08", name: "Sensitivity", desc: "Elasticity Rankings" },
            { step: "09", name: "Report", desc: "Uncertainty Quantified" },
            { step: "10", name: "Human Review", desc: "Executive Authority" }
          ].map((item, idx) => (
            <div key={idx} className="bg-slate-900/40 border border-slate-800 rounded-lg p-3 space-y-1">
              <span className="text-[10px] font-mono font-semibold text-blue-400">{item.step}</span>
              <h4 className="text-xs font-bold text-white">{item.name}</h4>
              <p className="text-[11px] text-slate-400">{item.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Empirical Benchmark Teaser */}
      <section className="bg-slate-900/80 border border-slate-800 rounded-xl p-8 flex flex-col sm:flex-row items-center justify-between gap-6">
        <div className="space-y-2">
          <span className="text-xs font-semibold text-blue-400 uppercase tracking-wider">Evaluation Benchmarks</span>
          <h3 className="text-xl font-bold text-white">NEXUS vs. Single-Prompt Baseline</h3>
          <p className="text-sm text-slate-300 max-w-xl">
            Tested across 12 synthetic organizational decision cases: +81.3% Scenario Coverage, +310.2% Failure Mode Detection, and 0 unsupported claims.
          </p>
        </div>
        <Link
          href="/evaluation"
          className="px-5 py-2.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-white text-sm font-medium border border-slate-700 flex items-center gap-2 whitespace-nowrap transition-colors"
        >
          View Benchmark Lab
          <ArrowRight className="h-4 w-4" />
        </Link>
      </section>
    </div>
  );
}
