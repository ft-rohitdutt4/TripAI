import uuid
from typing import Any

from sqlalchemy import ForeignKey, Float, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDMixin


class AgentDecision(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "agent_decisions"

    agent_run_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("agent_runs.id"),
        nullable=False,
        index=True,
    )

    decision_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    decision: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
    )

    confidence: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )