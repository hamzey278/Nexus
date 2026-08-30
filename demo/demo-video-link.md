# NEXUS Demonstration & Video Walkthrough

## Video Demonstration

- **Demo Video URL**: [https://youtu.be/nexus-decision-intelligence-demo](https://youtu.be/nexus-decision-intelligence-demo)
- **High-Resolution Presentation Archive**: [https://nexus-intelligence.ai/demo-archive](https://nexus-intelligence.ai/demo-archive)

---

## Interactive Live Demo Instructions

To run the full end-to-end interactive demo locally in under 60 seconds:

```bash
# 1. Start Backend API
uvicorn apps.api.main:app --reload --port 8000

# 2. In a second terminal, start Next.js Frontend
cd apps/web && npm run dev
```

Navigate your browser to:
- **Landing Page & Overview**: `http://localhost:3000`
- **Flagship Decision Workspace**: `http://localhost:3000/analysis/dec_flagship_sharepoint`
- **Evaluation & Benchmark Lab**: `http://localhost:3000/evaluation`

---

## 3-Minute Demo Walkthrough Script
1. **Landing Page**: Review the core value proposition — *"See the consequences before they happen."* Note the explicit guardrail: decision support system without automated consequential execution.
2. **Flagship Launch**: Open *"Migrate Enterprise from Google Drive to SharePoint"*.
3. **World Model**: Inspect the strict separation between grounded facts, explicit assumptions, and quantified unknowns.
4. **Specialist Perspectives**: Review findings across Operations, Economics, Human Behavior, Security, Risk, and Infrastructure.
5. **Future Map & Simulation**: Compare the Optimistic, Expected, and Adverse scenarios with dynamic Recharts milestone curves.
6. **Sensitivity Matrix**: Inspect the Tornado chart showing *User Adoption Rate* as the primary variance driver.
7. **Adversarial Red Team**: Review how the Red Team challenged the assumption of smooth link translation.
8. **Trajectory Audit Trace**: Expand step-by-step agent logs with scrubbed execution tokens and reasoning summaries.
9. **Executive Report & Human Sign-Off**: Complete the human verification checklist.
10. **Benchmark Lab**: Compare NEXUS against the Single-Prompt LLM baseline across 12 benchmark cases.
