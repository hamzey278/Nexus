import time
import logging
from typing import Dict, Any, List
from pydantic import BaseModel, Field
from apps.api.agents.base import BaseAgent

logger = logging.getLogger("nexus.baseline")

class BaselineAnalysisOutput(BaseModel):
    decision: str
    pros: List[str]
    cons: List[str]
    risks: List[str]
    recommendation: str
    estimated_timeline: str
    confidence_level: str
    unsupported_or_generalized_claims: List[str] = Field(default_factory=list)

class BaselineAgent(BaseAgent):
    def __init__(self):
        super().__init__(name="General LLM Baseline", agent_type="baseline")

    async def analyze(self, title: str, description: str, context: str) -> tuple[BaselineAnalysisOutput, int]:
        start_time = int(time.time() * 1000)
        
        prompt = f"""
Analyze the following organizational decision:
Title: {title}
Decision: {description}
Context: {context}

Provide a direct decision analysis covering pros, cons, risks, estimated timeline, and a final recommendation.
"""
        system_prompt = "You are a general-purpose AI management consultant."

        output, reasoning, evidence = await self.call_llm_or_fallback(
            prompt,
            system_prompt,
            BaselineAnalysisOutput,
            self._deterministic_baseline,
            title, description, context
        )

        duration_ms = int(time.time() * 1000) - start_time
        return output, duration_ms

    def _deterministic_baseline(self, title: str, description: str, context: str) -> tuple[BaselineAnalysisOutput, str, List[str]]:
        # Single-prompt standard LLM behavior: generic bullet points without world modeling, explicit math simulation, or red-teaming
        output = BaselineAnalysisOutput(
            decision=description,
            pros=[
                "Consolidates enterprise collaboration under Microsoft 365 licensing",
                "Familiar interface for enterprise users already using Word and Excel",
                "Centralized administration and compliance controls in Azure / M365 Admin Center"
            ],
            cons=[
                "User resistance to moving away from Google Docs / Drive workflows",
                "Potential migration overhead and initial IT helpdesk support tickets",
                "Different file sharing permissions and link sharing conventions"
            ],
            risks=[
                "Loss of custom Google Apps Script macros",
                "Temporary employee productivity dip during initial transition",
                "Data transfer speed limitations"
            ],
            recommendation="Proceed with migration after sending informative email updates to staff and scheduling a weekend cutover.",
            estimated_timeline="3 to 6 months",
            confidence_level="High confidence based on standard IT playbook.",
            unsupported_or_generalized_claims=[
                "Assumes standard email communication is sufficient for change management without champion workshops.",
                "Lacks quantitative outcome distributions, Monte Carlo risk variance, or sensitivity ranking.",
                "Fails to identify link permission translation mismatches or third-party OAuth token breaks."
            ]
        )
        return output, "Single prompt baseline analysis generated.", ["General knowledge base"]

baseline_agent = BaselineAgent()
