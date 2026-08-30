import time
import json
import logging
from typing import Any, Dict, List, Optional, Type, TypeVar
from pydantic import BaseModel
from apps.api.core.config import settings

logger = logging.getLogger("nexus.agent")

T = TypeVar("T", bound=BaseModel)

class AgentExecutionContext(BaseModel):
    agent_name: str
    agent_type: str
    decision_id: str
    start_time_ms: int = 0
    end_time_ms: int = 0
    execution_time_ms: int = 0
    status: str = "pending"
    retry_count: int = 0
    reasoning_summary: str = ""
    evidence_references: List[str] = []
    inputs: Dict[str, Any] = {}
    outputs: Dict[str, Any] = {}
    error_message: Optional[str] = None

class BaseAgent:
    def __init__(self, name: str, agent_type: str):
        self.name = name
        self.agent_type = agent_type

    def create_context(self, decision_id: str, inputs: Dict[str, Any]) -> AgentExecutionContext:
        return AgentExecutionContext(
            agent_name=self.name,
            agent_type=self.agent_type,
            decision_id=decision_id,
            start_time_ms=int(time.time() * 1000),
            inputs=inputs
        )

    def finish_context(self, ctx: AgentExecutionContext, outputs: Dict[str, Any], reasoning: str, evidence: List[str], status: str = "success", error: Optional[str] = None):
        ctx.end_time_ms = int(time.time() * 1000)
        ctx.execution_time_ms = ctx.end_time_ms - ctx.start_time_ms
        ctx.outputs = outputs
        ctx.reasoning_summary = reasoning
        ctx.evidence_references = evidence
        ctx.status = status
        ctx.error_message = error
        return ctx

    async def call_llm_or_fallback(
        self,
        prompt: str,
        system_prompt: str,
        response_model: Type[T],
        fallback_fn,
        *args,
        **kwargs
    ) -> tuple[T, str, List[str]]:
        """
        Executes LLM call with strict JSON/Pydantic validation.
        If no API key is configured or LLM fails, cleanly executes domain-grounded deterministic engine.
        """
        # If API keys are present, attempt LLM call
        if settings.OPENAI_API_KEY or settings.GEMINI_API_KEY or settings.ANTHROPIC_API_KEY:
            try:
                # Attempt structured provider call
                result, reasoning, evidence = await self._invoke_external_llm(prompt, system_prompt, response_model)
                return result, reasoning, evidence
            except Exception as e:
                logger.warning(f"External LLM invocation failed for {self.name}: {e}. Falling back to deterministic rule engine.")
        
        # Deterministic domain rule engine
        return fallback_fn(*args, **kwargs)

    async def _invoke_external_llm(self, prompt: str, system_prompt: str, response_model: Type[T]) -> tuple[T, str, List[str]]:
        if settings.OPENAI_API_KEY:
            import httpx
            headers = {
                "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": "gpt-4o-mini",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                "response_format": {"type": "json_object"},
                "temperature": 0.2
            }
            async with httpx.AsyncClient(timeout=30.0) as client:
                res = await client.post("https://api.openai.com/v1/chat/completions", headers=headers, json=payload)
                res.raise_for_status()
                data = res.json()
                content = data["choices"][0]["message"]["content"]
                parsed_json = json.loads(content)
                parsed_model = response_model.model_validate(parsed_json)
                reasoning = f"Structured LLM inference completed via OpenAI with response format validation."
                evidence = ["User prompt context", "System domain specifications"]
                return parsed_model, reasoning, evidence
        
        raise RuntimeError("No active external LLM provider configured.")
