import re
import uuid
from typing import Any
from datetime import datetime, timezone
from apps.api.schemas.decision import AgentTrajectoryEntry
from apps.api.agents.base import AgentExecutionContext
from apps.api.models.decision import AgentRun
from sqlalchemy.ext.asyncio import AsyncSession

REDACTED = "[REDACTED_SECRET]"

SECRET_KEY_PATTERN = re.compile(r"api_?key|secret|token|password|authorization|^auth$|auth_|_auth", re.IGNORECASE)

# Require a key-like body so ordinary prose ("risk-averse", "bearer of cost") is kept
SECRET_VALUE_PATTERN = re.compile(r"\bsk-[A-Za-z0-9_-]{16,}|\bBearer\s+[A-Za-z0-9._~+/=-]{16,}", re.IGNORECASE)

class TrajectoryStore:
    def sanitize_data(self, data: Any) -> Any:
        """Strips potential API keys, bearer tokens, or secrets from logged payloads."""
        if isinstance(data, dict):
            sanitized = {}
            for k, v in data.items():
                if SECRET_KEY_PATTERN.search(str(k)):
                    sanitized[k] = REDACTED
                else:
                    sanitized[k] = self.sanitize_data(v)
            return sanitized
        elif isinstance(data, list):
            return [self.sanitize_data(item) for item in data]
        elif isinstance(data, str):
            return SECRET_VALUE_PATTERN.sub(REDACTED, data)
        return data

    def record_execution(self, ctx: AgentExecutionContext) -> AgentTrajectoryEntry:
        return AgentTrajectoryEntry(
            id=str(uuid.uuid4()),
            agent_name=ctx.agent_name,
            agent_type=ctx.agent_type,
            inputs=self.sanitize_data(ctx.inputs),
            outputs=self.sanitize_data(ctx.outputs),
            reasoning_summary=self.sanitize_data(ctx.reasoning_summary) or "Execution completed successfully.",
            evidence_references=self.sanitize_data(ctx.evidence_references) or [],
            execution_time_ms=ctx.execution_time_ms,
            status=ctx.status,
            retry_count=ctx.retry_count,
            error_message=self.sanitize_data(ctx.error_message),
            created_at=datetime.now(timezone.utc)
        )

    async def persist_to_db(self, db: AsyncSession, decision_id: str, entry: AgentTrajectoryEntry):
        """Adds the entry to the session; the caller owns the transaction."""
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

trajectory_store = TrajectoryStore()
