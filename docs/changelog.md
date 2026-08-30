# NEXUS Improvement Log & Experiment Changelog

## Stage 1: World Model Separation
- **Hypothesis**: Standard LLM prompts mix stated user facts with unverified assumptions, causing downstream hallucinations.
- **Change**: Built strict schema separation in World Builder: `FACTS`, `ASSUMPTIONS`, `UNKNOWNS`.
- **Result**: Unsupported claims dropped from 36 in baseline to 0 in NEXUS.
- **Decision**: Retain strict three-way partitioning.

---

## Stage 2: Monte Carlo Simulation vs. LLM Text Generation
- **Hypothesis**: Using LLMs to "generate" simulation numbers produces inconsistent probability distributions.
- **Change**: Removed LLM number generation in simulation phase; replaced with explicit discrete-event Monte Carlo engine using Gaussian/Triangular perturbation and deterministic random seeds.
- **Result**: 100% reproducible distribution runs with exact milestone curves.
- **Lesson**: Mathematical simulations must remain mathematical, not linguistic.

---

## Stage 3: Adversarial Red-Teaming
- **Hypothesis**: Specialist agents exhibit consensus bias and underestimate change friction.
- **Change**: Introduced dedicated Adversarial Agent targeting assumptions and specialist consensus.
- **Result**: Failure mode detection rate increased by +310.2% compared to baseline.
- **Decision**: Keep adversarial review as a mandatory pre-simulation gate.

---

## Stage 4: Automated Verification Loop with Contradiction Detection
- **Hypothesis**: Autonomous agents may generate contradictory claims (e.g. Operations assuming instant cutover while Security requires manual audit).
- **Change**: Added Verification Agent with contradiction matrix and automated 2-attempt loopback.
- **Result**: Cross-domain discrepancies are identified and resolved before final executive report synthesis.
