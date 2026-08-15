import uuid
from typing import Any

from sqlalchemy import Boolean, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDMixin


class VerificationResult(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "verification_results"

    travel_request_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("travel_requests.id"),
        nullable=False,
        index=True,
    )

    passed: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
    )

    checks: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
    )

    feedback: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )