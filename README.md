# NEXUS: Agentic Decision-Intelligence Platform

> **"See the consequences before they happen."**

NEXUS is an agentic decision-intelligence platform that enables organizational leaders to explore potential consequences of complex decisions through structured world modeling, multi-domain specialist analysis, competing scenario generation, adversarial red-teaming, deterministic Monte Carlo simulation, and automated verification loops.

---

## 1. Who Has the Problem?
Managers, executives, tech leads, and operational planners who must make high-stakes organizational decisions (e.g. migrating enterprise software, cloud repatriation, return-to-office mandates, architecture overhauls) under uncertainty with competing stakeholder interests.

## 2. What is the Bottleneck?
Human decision-makers struggle with cognitive bias, linear forecasting, and blind spots around second-order consequences. Standard LLM consultations merely produce superficial, polite bullet points that fabricate certainty, overlook critical domain failure modes, and lack quantitative simulation math.

## 3. Why is NEXUS Valuable?
NEXUS transforms unstructured decision dilemmas into rigorous, testable world models. It quantifies uncertainty, surfaces hidden failure modes before execution, calculates parameter sensitivity elasticity, and provides an audited evidence trail while keeping humans firmly in control of the final decision.

## 4. How Do Agents Solve It?
NEXUS orchestrates a 10-step multi-agent pipeline:
1. **World Builder**: Strictly separates stated `FACTS` from `ASSUMPTIONS` and `UNKNOWNS`.
2. **Agent Selector**: Dynamically selects relevant specialist domains (Operations, Economics, Human Behavior, Security, Risk, Infrastructure).
3. **Specialists**: Perform deep domain analysis and formulate failure modes with concrete mitigations.
4. **Scenario Generator**: Synthesizes 3 distinct future pathways (Optimistic, Expected, Adverse).
5. **Adversarial Red Team**: Actively challenges consensus, assumptions, and causal leaps.
6. **Simulation Engine**: Runs deterministic Monte Carlo parameter perturbation ($N=500$) with milestone progressions.
7. **Verification Agent**: Audits factual grounding and cross-agent contradictions with an automated 2-attempt loopback.
8. **Sensitivity Analysis**: Calculates One-at-a-Time (OAT) parameter elasticity and Tornado rankings.
9. **Executive Report**: Formulates probabilistic findings and uncertainty caveats.
10. **Human Review & Sign-Off**: Mandatory executive sign-off gate.

## 5. What Existed in the Baseline?
A single-prompt general LLM decision consultant that directly outputs qualitative pros, cons, and recommendations without world modeling, red-teaming, explicit mathematical simulation, or contradiction checking.

## 6. What Changed During Development?
- Replaced LLM text-based pseudo-simulation with an explicit mathematical Monte Carlo & discrete-event simulation engine with deterministic random seed control.
- Added a dedicated Adversarial Red Team agent to break specialist consensus bias.
- Implemented an automated verification loop with contradiction matrix audits.
- Built a zero-dependency offline deterministic mode so judges can evaluate the system out-of-the-box without external API keys.

## 7. What Are the Measured Results?
Tested across 12 synthetic benchmark cases:
- **Scenario Coverage**: **+81.3%** increase over baseline (54.2% vs. 29.9%).
- **Failure Mode Detection**: **+310.2%** increase over baseline (72.2% vs. 17.6%).
- **Evidence Grounding**: **+95.6%** increase over baseline (88.0% vs. 45.0%).
- **Unsupported Claims**: **0** in NEXUS vs. **36** in baseline (**100% reduction**).

## 8. What is the Main Failure Mode?
When initial user context is excessively sparse or omits critical organizational constraints, agents must infer wider assumption bounds. NEXUS mitigates this by classifying missing facts as `UNKNOWNS` and highlighting them in the Executive Report.

## 9. What Did We Learn?
1. Mathematical simulations must remain mathematical, not linguistic.
2. Adversarial red-teaming is essential to overcome multi-agent consensus bias.
3. Explicit separation of facts, assumptions, and unknowns eliminates hallucinated confidence.

## 10. How Can Another Person Reproduce It?

```bash
# 1. Clone repo
git clone https://github.com/hamzey278/SOFQ.git nexus
cd nexus

# 2. Run with Docker Compose
docker-compose up --build

# 3. Or run locally:
# Backend
pip install -r apps/api/requirements.txt
pytest -v apps/api/tests/
uvicorn apps.api.main:app --port 8000 --reload

# Frontend (in another terminal)
cd apps/web
npm install
npm run build
npm run dev
```

Navigate to `http://localhost:3000` to launch the interactive decision workspace.
To re-run the 12-case benchmark suite:
```bash
PYTHONPATH=. python3 evaluation/runner.py
```

---

## Repository Layout

```
NEXUS/
├── README.md                      # Comprehensive manual & reproduction guide
├── LICENSE                        # MIT License
├── docker-compose.yml             # Full-stack containerization (API + Web)
├── .env.example                   # Environment variable template
├── demo/
│   └── demo-video-link.md         # Demo links and presentation walkthrough script
├── apps/
│   ├── api/                       # FastAPI Backend (Agents, Simulation, Sensitivity, DB)
│   │   ├── main.py
│   │   ├── agents/                # 8 Specialized Agent contracts
│   │   ├── simulation/            # Monte Carlo & discrete-event simulation engine
│   │   ├── sensitivity/           # OAT parameter elasticity analyzer
│   │   ├── baseline/              # Single-prompt comparison baseline
│   │   └── tests/                 # 100% passing Pytest suite
│   └── web/                       # Next.js 14 Frontend (App Router, Tailwind, Recharts)
│       └── src/app/               # Landing, Dashboard, Builder, Workspace, Benchmark Lab
├── evaluation/
│   ├── cases/                     # 12 Rich synthetic benchmark cases
│   ├── runner.py                  # Benchmark execution runner
│   ├── metrics.py                 # Multi-metric evaluation calculator
│   └── results/                   # JSON and Markdown evaluation reports
└── docs/
    ├── architecture.md            # Deep architecture documentation
    ├── agents.md                  # Agent contracts & prompt specifications
    ├── simulation.md              # Mathematical simulation equations
    ├── evaluation.md              # Empirical findings & benchmark metrics
    ├── reproducibility.md         # Clean-room reproduction manual
    ├── security.md                # Threat model & secret scrubbing
    ├── changelog.md               # Improvement log & experiment notes
    ├── demo-script.md             # 3-minute presentation script
    ├── limitations.md             # System boundaries & governance rules
    └── trajectories/              # Exported agent audit logs
```
