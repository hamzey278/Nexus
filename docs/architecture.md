# NEXUS Architecture & System Design

```mermaid
flowchart TD
    subgraph ClientLayer ["Frontend Client (Next.js 14 / Tailwind / Recharts)"]
        UI_Land["Landing Page"]
        UI_Dash["Dashboard"]
        UI_Build["Decision Builder"]
        UI_Work["Analysis Workspace (7 Tabs)"]
        UI_Eval["Benchmark Lab"]
    end

    subgraph APILayer ["FastAPI Application Gateway"]
        R_Dec["/api/decisions Router"]
        R_Sim["/api/decisions/{id}/simulate"]
        R_Eval["/api/evaluation Router"]
    end

    subgraph AgentOrchestrator ["NEXUS Multi-Agent Pipeline"]
        A_WB["Agent 1: World Builder"]
        A_AS["Agent 2: Agent Selector"]
        A_Spec["Agent 3: Specialist Agents (6 Domains)"]
        A_SG["Agent 4: Scenario Generator (3 Paths)"]
        A_Adv["Agent 5: Adversarial Red-Team"]
        A_Sim["Engine 6: Monte Carlo & Event Simulation"]
        A_Ver["Agent 7: Verification & Contradiction Audit"]
        A_Sens["Engine 8: OAT Sensitivity Analyzer"]
        A_Rep["Agent 9: Executive Report Generator"]
        A_Traj["Trajectory & Audit Store"]
    end

    subgraph PersistenceLayer ["Data & Storage Layer"]
        DB[(PostgreSQL / SQLite Engine)]
        Filesystem[(Benchmark Cases & Evaluation JSON)]
    end

    UI_Build --> R_Dec
    R_Dec --> A_WB
    A_WB --> A_AS
    A_AS --> A_Spec
    A_Spec --> A_SG
    A_SG --> A_Adv
    A_Adv --> A_Sim
    A_Sim --> A_Ver
    A_Ver -- Contradiction detected (Max 2 retries) --> A_WB
    A_Ver --> A_Sens
    A_Sens --> A_Rep
    A_Rep --> A_Traj
    A_Traj --> DB
    A_Rep --> UI_Work
    R_Eval --> Filesystem
```

---

## Architectural Principles

1. **Clean Separation of Concerns**: Route handlers contain zero business logic. All orchestration is encapsulated in domain agents and pipelines.
2. **Explicit Mathematical Simulation**: LLM text generation is never conflated with mathematical simulation. Monte Carlo engines perform explicit numerical perturbations with bounded Gaussian and Triangular sampling.
3. **Reproducibility Through Determinism**: Simulation runs and perturbation analyses accept explicit seed values, ensuring identical outputs run-to-run.
4. **Secret Scrubbing & Trajectory Integrity**: Trajectory stores systematically scrub `api_key`, `token`, `password`, and Bearer tokens before logging or persisting.
5. **Human-in-the-Loop Boundaries**: The platform is architected strictly as a decision-support system, preventing autonomous consequential execution.
