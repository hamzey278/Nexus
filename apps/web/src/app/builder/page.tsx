"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import {
  PlusCircle,
  Sparkles,
  ArrowRight,
  Sliders,
  DollarSign,
  Calendar,
  ShieldAlert,
  Loader2,
  Bookmark
} from "lucide-react";
import { createDecision, simulateDecision } from "@/lib/api";

const PRESET_TEMPLATES = [
  {
    name: "Google Drive → SharePoint Migration",
    category: "IT & Collaboration",
    title: "Migrate Enterprise from Google Workspace to Microsoft SharePoint",
    description: "Should our organization migrate 2,500 employees from Google Drive/Workspace to Microsoft SharePoint & OneDrive to consolidate under our existing M365 E5 enterprise agreement?",
    objective: "Consolidate enterprise document storage and reduce duplicate licensing costs while preserving team collaboration velocity.",
    context: "We currently spend $420,000/year on Google Workspace licenses while already paying for Microsoft 365 E5 licenses for Office apps and Teams. Moving storage to SharePoint could save $420k in direct licensing. However, our marketing and engineering teams rely heavily on Google Docs collaborative real-time editing and have created over 1,200 custom Google Apps Scripts for workflow automation. Our hard deadline is the Google renewal date in 6 months.",
    constraints: [
      "Must maintain HIPAA & SOC2 compliance throughout data transfer",
      "No unscheduled downtime during standard business operating hours",
      "Final cutover must occur before Google contract renewal in 6 months"
    ],
    budget: 150000,
    timeline_months: 6
  },
  {
    name: "Cloud Repatriation: AWS to Colocation",
    category: "Cloud & Infrastructure",
    title: "Repatriate High-Throughput Kubernetes Workloads to Leased Hardware",
    description: "Should our fast-growing SaaS platform repatriate our core inference and streaming workloads from AWS EKS to leased Equinix colocation hardware to cut $180k/month in cloud compute and egress bills?",
    objective: "Reduce unsustainable monthly cloud hosting bills while maintaining 99.99% enterprise SLA.",
    context: "Our AWS monthly bill is $240,000, with $140,000 in compute and $40,000 in data egress. Hardware vendors promise an upfront capital lease of $35,000/month with colocation power. However, our SRE team is only 4 engineers who currently rely heavily on managed AWS services. We have a 99.99% SLA commitment to enterprise customers.",
    constraints: [
      "Must not violate 99.99% customer SLA uptime commitment",
      "No net expansion of SRE headcount beyond 4 engineers"
    ],
    budget: 250000,
    timeline_months: 4
  },
  {
    name: "Mandatory 4-Day In-Office Policy",
    category: "Organizational & HR",
    title: "Mandate 4-Day In-Office Return-to-Office (RTO) Policy",
    description: "Should executive leadership mandate a strict 4-day/week in-office policy across all 600 tech and operations employees to enhance collaboration and speed up product shipping velocity?",
    objective: "Accelerate cross-functional collaboration and shipping velocity by restoring in-person workplace culture.",
    context: "Our leadership believes remote work has created silos and slowed sprint velocity by 25%. We maintain offices in San Francisco and New York. However, 38% of our senior engineers were hired outside commuting distance during our 2021-2023 remote expansion. Glassdoor ratings have already dipped following an initial soft memo, and competitors are offering fully remote contracts.",
    constraints: [
      "Must retain critical senior domain architects",
      "Cannot expand commercial office lease budgets"
    ],
    budget: 50000,
    timeline_months: 3
  }
];

export default function DecisionBuilderPage() {
  const router = useRouter();
  const [title, setTitle] = useState(PRESET_TEMPLATES[0].title);
  const [description, setDescription] = useState(PRESET_TEMPLATES[0].description);
  const [objective, setObjective] = useState(PRESET_TEMPLATES[0].objective);
  const [context, setContext] = useState(PRESET_TEMPLATES[0].context);
  const [constraints, setConstraints] = useState<string[]>(PRESET_TEMPLATES[0].constraints);
  const [constraintInput, setConstraintInput] = useState("");
  const [budget, setBudget] = useState<number>(PRESET_TEMPLATES[0].budget);
  const [timelineMonths, setTimelineMonths] = useState<number>(PRESET_TEMPLATES[0].timeline_months);
  const [seed, setSeed] = useState<number>(42);
  const [isSimulating, setIsSimulating] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const applyTemplate = (tmpl: typeof PRESET_TEMPLATES[0]) => {
    setTitle(tmpl.title);
    setDescription(tmpl.description);
    setObjective(tmpl.objective);
    setContext(tmpl.context);
    setConstraints(tmpl.constraints);
    setBudget(tmpl.budget);
    setTimelineMonths(tmpl.timeline_months);
  };

  const handleAddConstraint = () => {
    if (constraintInput.trim()) {
      setConstraints([...constraints, constraintInput.trim()]);
      setConstraintInput("");
    }
  };

  const handleRemoveConstraint = (idx: number) => {
    setConstraints(constraints.filter((_, i) => i !== idx));
  };

  const handleSimulate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!title.trim() || !description.trim() || !context.trim()) {
      setError("Please fill out title, decision description, and context.");
      return;
    }

    try {
      setIsSimulating(true);
      setError(null);

      // 1. Create Decision
      const newDec = await createDecision({
        title,
        description,
        objective,
        context,
        constraints,
        budget: budget ? Number(budget) : undefined,
        timeline_months: timelineMonths ? Number(timelineMonths) : undefined,
        seed
      });

      // 2. Trigger Simulation Pipeline
      await simulateDecision(newDec.id, seed);

      // 3. Navigate to analysis view
      router.push(`/analysis/${newDec.id}?seed=${seed}`);
    } catch (err: any) {
      console.error(err);
      setError(err.message || "Failed to execute simulation pipeline.");
      setIsSimulating(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-8 pb-12">
      {/* Header */}
      <div className="border-b border-slate-800 pb-5">
        <h1 className="text-2xl sm:text-3xl font-bold text-white tracking-tight flex items-center gap-2.5">
          <PlusCircle className="h-7 w-7 text-blue-500" />
          Decision Simulation Builder
        </h1>
        <p className="text-sm text-slate-400 mt-1">
          Provide your decision statement, background context, constraints, and parameters to launch multi-agent simulation.
        </p>
      </div>

      {/* Preset Templates */}
      <div className="space-y-3">
        <span className="text-xs font-semibold uppercase tracking-wider text-slate-400 flex items-center gap-1.5">
          <Bookmark className="h-3.5 w-3.5 text-cyan-400" />
          Load Benchmark Presets
        </span>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
          {PRESET_TEMPLATES.map((tmpl, idx) => (
            <button
              key={idx}
              type="button"
              onClick={() => applyTemplate(tmpl)}
              className="text-left bg-slate-900/60 hover:bg-slate-900 border border-slate-800 hover:border-blue-500/50 rounded-lg p-3 space-y-1 transition-all group"
            >
              <span className="text-[10px] font-semibold text-blue-400 uppercase tracking-wider block">
                {tmpl.category}
              </span>
              <div className="text-xs font-bold text-white group-hover:text-blue-300">
                {tmpl.name}
              </div>
            </button>
          ))}
        </div>
      </div>

      {error && (
        <div className="bg-red-500/10 border border-red-500/20 text-red-400 p-4 rounded-lg text-xs flex items-center gap-2">
          <ShieldAlert className="h-4 w-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* Form */}
      <form onSubmit={handleSimulate} className="space-y-6">
        <div className="bg-slate-900/50 border border-slate-800 rounded-xl p-6 space-y-5">
          {/* Title */}
          <div className="space-y-1.5">
            <label className="text-xs font-semibold uppercase tracking-wider text-slate-300">
              Decision Title
            </label>
            <input
              type="text"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="e.g. Migrate from Google Drive to SharePoint"
              className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3.5 py-2.5 text-sm text-white focus:outline-none focus:border-blue-500 transition-colors"
              required
            />
          </div>

          {/* Decision Description */}
          <div className="space-y-1.5">
            <label className="text-xs font-semibold uppercase tracking-wider text-slate-300">
              Decision Statement / Query
            </label>
            <textarea
              rows={2}
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="e.g. Should our organization migrate 2,500 employees from Google Drive to SharePoint to consolidate under existing M365 E5 licensing?"
              className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3.5 py-2.5 text-sm text-white focus:outline-none focus:border-blue-500 transition-colors"
              required
            />
          </div>

          {/* Objective */}
          <div className="space-y-1.5">
            <label className="text-xs font-semibold uppercase tracking-wider text-slate-300">
              Strategic Objective (Optional)
            </label>
            <input
              type="text"
              value={objective}
              onChange={(e) => setObjective(e.target.value)}
              placeholder="e.g. Consolidate software licensing and streamline compliance without disrupting active workflows."
              className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3.5 py-2.5 text-sm text-white focus:outline-none focus:border-blue-500 transition-colors"
            />
          </div>

          {/* Context */}
          <div className="space-y-1.5">
            <label className="text-xs font-semibold uppercase tracking-wider text-slate-300">
              Organizational Context & Background
            </label>
            <textarea
              rows={4}
              value={context}
              onChange={(e) => setContext(e.target.value)}
              placeholder="Describe current spending, legacy tools, affected departments, deadlines, and technical dependencies..."
              className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3.5 py-2.5 text-sm text-white focus:outline-none focus:border-blue-500 transition-colors"
              required
            />
          </div>

          {/* Constraints */}
          <div className="space-y-2">
            <label className="text-xs font-semibold uppercase tracking-wider text-slate-300">
              Governance & Operational Constraints
            </label>
            <div className="flex gap-2">
              <input
                type="text"
                value={constraintInput}
                onChange={(e) => setConstraintInput(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter") {
                    e.preventDefault();
                    handleAddConstraint();
                  }
                }}
                placeholder="e.g. Must maintain HIPAA compliance during migration"
                className="flex-1 bg-slate-950 border border-slate-800 rounded-lg px-3.5 py-2 text-xs text-white focus:outline-none focus:border-blue-500"
              />
              <button
                type="button"
                onClick={handleAddConstraint}
                className="px-3.5 py-2 bg-slate-800 hover:bg-slate-700 text-xs font-medium text-white rounded-lg transition-colors"
              >
                Add
              </button>
            </div>

            {constraints.length > 0 && (
              <div className="flex flex-wrap gap-2 pt-1">
                {constraints.map((c, idx) => (
                  <span
                    key={idx}
                    className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-slate-950 border border-slate-800 text-xs text-slate-300"
                  >
                    <span>{c}</span>
                    <button
                      type="button"
                      onClick={() => handleRemoveConstraint(idx)}
                      className="text-slate-500 hover:text-red-400 text-sm font-bold leading-none ml-1"
                    >
                      ×
                    </button>
                  </span>
                ))}
              </div>
            )}
          </div>

          {/* Quantitative Boundaries: Budget, Timeline, Seed */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 pt-2 border-t border-slate-800/80">
            <div className="space-y-1.5">
              <label className="text-xs font-semibold text-slate-300 flex items-center gap-1">
                <DollarSign className="h-3.5 w-3.5 text-emerald-400" />
                Budget Ceiling ($)
              </label>
              <input
                type="number"
                value={budget}
                onChange={(e) => setBudget(Number(e.target.value))}
                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-blue-500"
              />
            </div>

            <div className="space-y-1.5">
              <label className="text-xs font-semibold text-slate-300 flex items-center gap-1">
                <Calendar className="h-3.5 w-3.5 text-cyan-400" />
                Target Timeline (Months)
              </label>
              <input
                type="number"
                value={timelineMonths}
                onChange={(e) => setTimelineMonths(Number(e.target.value))}
                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-blue-500"
              />
            </div>

            <div className="space-y-1.5">
              <label className="text-xs font-semibold text-slate-300 flex items-center gap-1">
                <Sliders className="h-3.5 w-3.5 text-purple-400" />
                Deterministic Seed
              </label>
              <input
                type="number"
                value={seed}
                onChange={(e) => setSeed(Number(e.target.value))}
                className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-blue-500"
              />
            </div>
          </div>
        </div>

        {/* Submit CTA */}
        <button
          type="submit"
          disabled={isSimulating}
          className="w-full py-4 rounded-xl bg-gradient-to-r from-blue-600 to-cyan-600 hover:from-blue-500 hover:to-cyan-500 text-white font-bold shadow-xl shadow-blue-600/20 flex items-center justify-center gap-2.5 transition-all text-base disabled:opacity-50"
        >
          {isSimulating ? (
            <>
              <Loader2 className="h-5 w-5 animate-spin" />
              Running NEXUS Multi-Agent Orchestration & Simulation Pipeline...
            </>
          ) : (
            <>
              <Sparkles className="h-5 w-5" />
              Launch Agentic Decision Simulation
              <ArrowRight className="h-5 w-5 ml-1" />
            </>
          )}
        </button>
      </form>
    </div>
  );
}
