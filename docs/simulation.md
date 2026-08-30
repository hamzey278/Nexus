# NEXUS Simulation Methodology & Mathematical Foundation

## 1. Simulation Philosophy
NEXUS strictly rejects "LLM text-pretend simulation". Instead, it implements a formal Monte Carlo parameter perturbation engine coupled with discrete-event milestone state transitions.

```mermaid
flowchart LR
    V[Variables & Bounds] --> Dist[Bounded Gaussian & Triangular Sampling]
    Dist --> Transfer[Non-Linear Transfer Functions]
    Transfer --> Distr[Statistical Distribution: Mean, Median, P10, P90, StdDev]
    Transfer --> Milestones[Milestone Events: M1, M3, M6, M12]
    Distr --> Sens[OAT Parameter Elasticity Ranking]
```

---

## 2. Statistical Distributions & Transfer Functions

### Parameter Sampling
For each variable $v_i \in V$, the engine samples values across $N$ iterations ($N=500$ default) using:
- **Gaussian Perturbation**:
  $$x_i \sim \mathcal{N}\left(\mu_{\text{scenario}}, \sigma_{\text{scenario}}^2\right)$$
  truncated within $[v_{\min}, v_{\max}]$.
- **Triangular Sampling**:
  $$x_{\text{cost}} \sim \text{Triangular}\left(a=0.9, b=1.1, c=1.0\right)$$

### Outcome Formulas
1. **Cumulative Financial Impact**:
   $$\text{Cost}_{\text{sim}} = \text{Budget}_{\text{base}} \times M_{\text{cost}} \times \text{Noise} + \left(100 - \text{Adoption}\right) \times \kappa_{\text{overhead}}$$
2. **Productivity Index**:
   $$\text{Productivity} = 100.0 - \text{Dip}_{\text{sampled}}$$
3. **Composite Risk Score (0 - 100)**:
   $$\text{RiskScore} = \min\left(100, \frac{\text{CostRisk} + \text{SecurityRisk} + \text{ProductivityLoss}}{3} \times 2.0\right)$$

---

## 3. Sensitivity Analysis (One-at-a-Time Elasticity)

Sensitivity is computed by perturbing each variable to its extreme boundaries ($v_{\text{low}}, v_{\text{high}}$) while holding other parameters at baseline:

$$\Delta \text{Outcome}_i = \frac{\text{Outcome}(v_{\text{high}}) - \text{Outcome}(v_{\text{low}})}{\text{Outcome}_{\text{baseline}}}$$

$$\text{Influence Score}_i = \frac{|\Delta \text{Outcome}_i|}{\max_k |\Delta \text{Outcome}_k|}$$

Scores are normalized between $[0.0, 1.0]$ to generate the Tornado ranking.

---

## 4. Reproducibility & Determinism
When an integer `seed` is provided (e.g. `seed=42`), the pseudorandom generator guarantees identical numerical outputs, distributions, and milestone trajectories run-to-run.
