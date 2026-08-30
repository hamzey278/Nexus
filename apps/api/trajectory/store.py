import uuid
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
from apps.api.schemas.decision import AgentTrajectoryEntry
from apps.api.agents.base import AgentExecutionContext
from apps.api.models.decision import AgentRun
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

class TrajectoryStore:
    def __init__(self):
        self._in_memory_log: Dict[str, List[AgentTrajectoryEntry]] = {}

    def sanitize_data(self, data: Any) -> Any:
        """Strips potential API keys, bearer tokens, or secrets from logged payloads."""
        if isinstance(data, dict):
            sanitized = {}
            for k, v in data.items():
                if any(secret_key in k.lower() for secret_key in ["api_key", "secret", "token", "password", "auth"]):
                    sanitized[k] = "[REDACTED_SECRET]"
                else:
                    sanitized[k] = self.sanitize_data(v)
            return sanitized
        elif isinstance(data, list):
            return [self.sanitize_data(item) for item in data]
        elif isinstance(data, str) and ("sk-" in data or "Bearer " in data):
            return "[REDACTED_SECRET]"
        return data

    def record_execution(self, ctx: AgentExecutionContext) -> AgentTrajectoryEntry:
        entry = AgentTrajectoryEntry(
            id=str(uuid.uuid4()),
            agent_name=ctx.agent_name,
            agent_type=ctx.agent_type,
            inputs=self.sanitize_data(ctx.inputs),
            outputs=self.sanitize_data(ctx.outputs),
            reasoning_summary=ctx.reasoning_summary or "Execution completed successfully.",
            evidence_references=ctx.evidence_references or [],
            execution_time_ms=ctx.execution_time_ms,
            status=ctx.status,
            retry_count=ctx.retry_count,
            error_message=ctx.error_message,
            created_at=datetime.now(timezone.utc)
        )

        if ctx.decision_id not in self._in_memory_log:
            self._in_memory_log[ctx.decision_id] = []
        self._in_memory_log[ctx.decision_id].append(entry)
        return entry

    async def persist_to_db(self, db: AsyncSession, decision_id: str, entry: AgentTrajectoryEntry):
        db_record = AgentRun(
            id=entry.id,
            decision_id=decision_id,
            agent_name=entry.agent_name,
            agent_type=entry.agent_type,
            inputs=entry.inputs,
            outputs=entry.outputs,
            reasoning_summary=entry.reasoning_summary,
            evidence_references=entry.evidence_references,
            execution_time_ms=entry.execution_time_ms,
            status=entry.status,
            retry_count=entry.retry_count,
            error_message=entry.error_message,
            created_at=entry.created_at
        )
        db.add(db_record)
        await db.commit()

    def get_trajectories_for_decision(self, decision_id: str) -> List[AgentTrajectoryEntry]:
        return self._in_memory_log.get(decision_id, [])

trajectory_store = TrajectoryStore()
